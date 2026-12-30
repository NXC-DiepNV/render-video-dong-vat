"""Exercise the running application end-to-end with a new fixture run only."""

import hashlib
import json
import time
from uuid import uuid4

import httpx


def main() -> None:
    with httpx.Client(base_url="http://127.0.0.1:3100", timeout=60) as web:
        status = web.get("/api/v1/health").raise_for_status().json()
        if status["provider"] != "fixture" or status["status"] != "ok":
            raise SystemExit("Cần hệ thống fixture sẵn sàng.")
        headers = {"Origin": "http://127.0.0.1:3100", "Idempotency-Key": str(uuid4())}
        run = (
            web.post("/api/v1/runs", json={"title": status["titles"][0]}, headers=headers)
            .raise_for_status()
            .json()
        )
        path = "/api/v1/runs/" + run["run_id"]
        print(path, flush=True)
        end = time.monotonic() + 4500
        while time.monotonic() < end:
            run = web.get(path).raise_for_status().json()
            if run["state"] == "ready":
                break
            if run["state"] in {"failed", "needs_sources", "needs_asset", "cancelled"}:
                raise SystemExit(run.get("error", run["state"]))
            time.sleep(4)
        else:
            raise SystemExit("Quá thời gian kiểm")
        files = {a["kind"]: a for a in run["artifacts"]}
        report = web.get(files["report"]["url"]).raise_for_status().json()
        assert report["stage"] == "render" and len(report["outputs"]) == 2
        for name in ("clean", "subtitled"):
            file = files[name]
            hasher = hashlib.sha256()
            with web.stream("GET", file["url"]) as response:
                response.raise_for_status()
                for chunk in response.iter_bytes():
                    hasher.update(chunk)
            assert hasher.hexdigest() == file["sha256"]
        assert all(
            x["frames"] == 2640 and x["width"] == 1080 and x["height"] == 1920 for x in report["outputs"]
        )
        print(json.dumps(report))


if __name__ == "__main__":
    main()
