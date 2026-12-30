"""Smoke-test cancellation with a running native painter and FFmpeg on a separate MySQL instance."""

import os
import threading
import time
import uuid
from pathlib import Path

import psutil

if (
    not os.getenv("MYSQL_DATABASE", "").endswith("_tests")
    or os.getenv("AI_PROVIDER", "fixture") != "fixture"
):
    raise SystemExit("Chỉ chạy với fixture và DB riêng có hậu tố _tests khi dispatcher đã dừng.")
import sys

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "services/studio"), str(root / "renderer"), str(root)]
os.environ["ARTIFACT_ROOT"] = str(Path("runs/test-media").resolve())


def main() -> None:
    from app.api.main import app
    from app.application.runs import TITLES
    from app.workers.jobs import execute_job
    from fastapi.testclient import TestClient

    client = TestClient(app, base_url="http://127.0.0.1:3100/api/v1")

    def key() -> dict[str, str]:
        return {"Idempotency-Key": str(uuid.uuid4())}

    rid = client.post("/runs", headers=key(), json={"title": TITLES[2]}).json()["run_id"]
    path = "/runs/" + rid
    print("isolated run", rid, flush=True)
    execute_job(rid, "ai", 1)
    assert client.get(path).json()["state"] == "planning"
    work = threading.Thread(target=execute_job, args=(rid, "render", 1))
    work.start()
    parent = psutil.Process()
    for _ in range(300):
        state = client.get(path).json()["state"]
        if not work.is_alive():
            raise RuntimeError(state)
        if state == "rendering":
            children = parent.children(recursive=True)
            if any(p.name() in ("ffmpeg", "ffmpeg.exe") for p in children) and any(
                p.name() in ("paint", "paint.exe") for p in children
            ):
                print("live children", [(p.pid, p.name()) for p in children], flush=True)
                break
        time.sleep(0.5)
    else:
        client.post(path + "/cancel")
        raise AssertionError("timed out")
    assert client.post(path + "/cancel").json()["state"] == "cancelling"
    work.join(timeout=40)
    assert not work.is_alive()
    r = client.get(path).json()
    print(r["state"], len(r["artifacts"]), [(p.pid, p.name()) for p in parent.children(recursive=True)])
    assert r["state"] == "cancelled" and all(a["kind"] == "proof" for a in r["artifacts"])
    assert not parent.children(recursive=True)
    child = client.post(path + "/retry", headers=key()).json()
    assert child["run_id"] != rid and child["version"] == 1
    assert client.post("/runs/" + child["run_id"] + "/cancel").json()["state"] == "cancelled"
    print("cancel and retry passed")


if __name__ == "__main__":
    main()
