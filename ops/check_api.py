"""Validate read-only responses against the project contract on an existing fixture installation."""

from pathlib import Path
from uuid import uuid4

import httpx
import yaml
from jsonschema import Draft202012Validator, FormatChecker


def main() -> None:
    doc = yaml.safe_load(
        (Path(__file__).resolve().parents[1] / "contracts/openapi.yaml").read_text("utf8")
    )
    with httpx.Client(base_url="http://127.0.0.1:3100/api/v1/", timeout=30) as client:

        def check(path: str, schema: str, status: int = 200) -> dict:
            res = client.get(path)
            assert res.status_code == status
            data = res.json()
            model = {"components": doc["components"], "$ref": "#/components/schemas/" + schema}
            validator = Draft202012Validator(model, format_checker=FormatChecker())
            for row in data if schema == "Event" else [data]:
                validator.validate(row)
            return data

        health = check("health", "Health")
        assert health["provider"] == "fixture"
        page = check("runs?limit=2", "RunList")
        if cursor := page.get("next_cursor"):
            second = check("runs?limit=2&cursor=" + cursor, "RunList")
            assert not {r["run_id"] for r in page["items"]} & {r["run_id"] for r in second["items"]}
        check("runs/" + str(uuid4()), "Error", 404)
        for r in page["items"]:
            path = "runs/" + r["run_id"]
            check(path, "Run")
            check(path + "/events", "Event")
            check(path + "/artifacts/" + str(uuid4()), "Error", 404)
        print("OpenAPI 1.1 read checks passed")


if __name__ == "__main__":
    main()
