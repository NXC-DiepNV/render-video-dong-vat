import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(
    os.getenv("STUDIO_INTEGRATION") != "1" or not os.getenv("MYSQL_DATABASE", "").endswith("_tests"),
    reason="Requires isolated MySQL after migration, dispatcher stopped",
)


def test_concurrent() -> None:
    from app.api.main import TITLES, app
    from app.infra.repository import claim, find, record, sessions
    from fastapi.testclient import TestClient

    client = TestClient(app, base_url="http://127.0.0.1:3100/api/v1")
    headers = {"Idempotency-Key": str(uuid4())}

    def create(i: int):
        return client.post("/runs", json={"title": TITLES[i]}, headers=headers)

    with ThreadPoolExecutor(2) as pool:
        a, b = pool.map(create, [0, 0])
    assert a.status_code == b.status_code == 202, (a.text, b.text)
    rid = a.json()["run_id"]
    assert b.json()["run_id"] == rid
    assert create(1).status_code == 409
    assert client.get("/runs/" + rid).json()["title"] == TITLES[0]
    assert client.get("/runs/" + rid + "/events").json()[0]["event_type"] == "queued"
    assert claim(rid, "ai", 1) and not claim(rid, "ai", 1)
    assert client.post("/runs/" + rid + "/cancel").json()["state"] == "cancelling"
    with sessions.begin() as db:
        record(db, find(db, rid, True), "cancelled", 4)
    assert client.post("/runs/" + rid + "/cancel").json()["state"] == "cancelled"
    for title in (" ", "x" * 201, "Cá thòi lòi?"):
        assert (
            client.post(
                "/runs", headers={"Idempotency-Key": str(uuid4())}, json={"title": title}
            ).status_code
            == 422
        )
    assert client.post("/runs", headers={"Origin": "https://example.org"}).status_code == 403
    assert client.get("/runs").status_code == 200
