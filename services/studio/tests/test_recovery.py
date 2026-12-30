import os
import time
from datetime import timedelta
from pathlib import Path
from threading import Event, Timer

import pytest
from app.domain.rules import Problem, now, uid
from app.infra.process import execute


def test_cancel_process() -> None:
    marker = Path.cwd() / ("cancel-test-" + uid())
    stop = Event()
    Timer(0.4, stop.set).start()
    with pytest.raises(Problem, match="dừng"):
        execute(
            ["-c", "import time,sys,pathlib;time.sleep(5);pathlib.Path(sys.argv[1]).touch()", marker],
            stop,
            time.monotonic() + 10,
            lambda s: None,
        )
    assert not marker.exists()


@pytest.mark.skipif(
    os.getenv("STUDIO_INTEGRATION") != "1" or not os.getenv("MYSQL_DATABASE", "").endswith("_tests"),
    reason="isolated test DB only",
)
def test_recovery_and_edit(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.api.main import app
    from app.application.edit import revise
    from app.application.lease import Lease
    from app.application.plan import plan
    from app.application.runs import TITLES, submit
    from app.infra.repository import Version, claim, find, latest, record, sessions
    from app.workers.dispatch import celery, dispatch, recover
    from fastapi.testclient import TestClient

    client = TestClient(app, base_url="http://127.0.0.1:3100/api/v1")

    def down(*args: object, **kw: object) -> None:
        raise ConnectionError

    monkeypatch.setattr(celery, "send_task", down)
    rid = submit(uid(), {"title": TITLES[0]})["run_id"]
    for _ in range(50):
        if not dispatch():
            break
    # Let an isolated worker die immediately after its real MySQL claim.
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[3]
    proc = subprocess.run(
        [
            sys.executable,
            "-c",
            "import os,sys;from app.infra.repository import claim;assert claim(sys.argv[1],'ai',1);os._exit(91)",
            rid,
        ],
        cwd=root,
        env={
            **os.environ,
            "PYTHONPATH": os.pathsep.join(map(str, [root / "services/studio", root / "renderer", root])),
        },
    )
    assert proc.returncode == 91
    with sessions.begin() as db:
        r = find(db, rid, True)
        token = r.lease_token
        assert token
        r.lease_until = now() - timedelta(seconds=1)
    recover()
    assert not claim(rid, "ai", 1)
    with pytest.raises(Problem):
        Lease(rid, token, 1).progress("writing", 15)
    token = claim(rid, "ai", 2)
    assert token
    plan(Lease(rid, token, 2))
    with sessions.begin() as db:
        assert latest(db, rid, "render") == 1
        r = find(db, rid, True)
        v = db.get(Version, r.version_id)
        body = dict(base_version=1, lines=["Cá mẹ bơi tới."], seconds=6)
        revised = revise(v, "01", body)
        assert revised.timeline_json["total_frames"] == 2655
        assert revised.timeline_json["scenes"][1]["first"] == 180
        assert v.timeline_json["scenes"][1]["first"] == 165
        r.updated_at = now() - timedelta(seconds=600)
        from app.infra.repository import Delivery
        from sqlalchemy import select

        delivery = db.scalar(select(Delivery).filter_by(run_id=rid, stage="render"))
        delivery.sent_at = now() - timedelta(seconds=590)
    recover()
    with sessions.begin() as db:
        assert latest(db, rid, "render") == 1
        assert db.get(Delivery, delivery.id).sent_at is None
        record(db, find(db, rid, True), "failed", 25)
    retry = client.post(f"/runs/{rid}/retry", headers={"Idempotency-Key": uid()})
    assert retry.status_code == 202 and retry.json()["version"] == 1
    new = retry.json()["run_id"]
    assert new != rid
    assert client.post(f"/runs/{new}/cancel").json()["state"] == "cancelled"
    assert not claim(new, "render", 1)
    assert client.get(f"/runs/{rid}/artifacts/{uid()}").status_code == 404
