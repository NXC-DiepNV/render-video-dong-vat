"""Synthetic CLI transcripts. No provider account, network or video rendering."""

import json
import os
import sys
import time
from pathlib import Path
from threading import Event

import pytest
from app.config import ROOT, evidence_origin
from app.domain.rules import Problem
from app.infra import cli_provider as c
from app.infra import cli_runner as runner
from app.infra.providers import provider
from demo import check_evidence
from run import read

EX = ROOT / "examples/tilapia"
TITLE = "Khi có nguy hiểm, cá rô phi con trốn đâu?"
NAMES = ["codex_cli", "antigravity_cli"]


def test_windows_cli_home(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("USERNAME", "shared")
    monkeypatch.setattr(os, "getlogin", lambda: "Sandbox")
    first = runner.windows_cli_home(ROOT, "")
    assert first.parent == ROOT / "runs" / "ai-cli"
    monkeypatch.setattr(os, "getlogin", lambda: "Desktop")
    second = runner.windows_cli_home(ROOT, None)
    assert second != first
    monkeypatch.setattr(os, "getlogin", lambda: "desktop")
    assert runner.windows_cli_home(ROOT, "") == second
    assert runner.windows_cli_home(ROOT, "runs/custom") == ROOT / "runs" / "custom"
    assert runner.windows_cli_home(ROOT, str(first)) == first


def selection() -> dict:
    research = read(EX / "research.json")
    return dict(
        status="ok",
        species=research["species"],
        answer=research["answer"],
        source_ids=[key for key, item in c.library().items() if item["species"] == research["species"]],
        required_motions=["shelter"],
        brief="",
    )


@pytest.fixture(autouse=True)
def settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "curated")
    monkeypatch.setattr(c, "MODELS", ["curated", "default"])
    monkeypatch.setenv("AI_MAX_CALLS", "7")
    monkeypatch.setenv("AI_MAX_REPAIRS", "2")


@pytest.mark.parametrize("name", NAMES)
def test_script(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    story = read(EX / "story.json")
    replies = iter(
        [
            selection(),
            {},
            story,
            dict(
                answer_supported=True,
                all_claims_supported=True,
                motion_matches_subject=True,
                narration_answers_title=True,
                issues="",
            ),
        ]
    )

    def simulated(binary: str, message: str, deadline: float, stop: Event) -> tuple[str, int]:
        assert name == binary and TITLE in message
        assert "https://www.fao.org" not in message
        return json.dumps(next(replies)), 10

    monkeypatch.setattr(c, "invoke", simulated)
    cli = provider(name)
    research, evidence = cli.collect(TITLE)
    check_evidence(
        research, evidence, evidence_origin(dict(provider=name, models=["curated", "default"]))
    )
    assert research == read(EX / "research.json")
    assert cli.write(TITLE, research) == story
    assert cli.metrics["cli_calls"] == 4


@pytest.mark.parametrize("refs", [[], ["S1", "S7"], ["S999"]])
def test_bad_sources(refs: list, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c, "invoke", lambda *a: (json.dumps(dict(selection(), source_ids=refs)), 10))
    with pytest.raises(Problem) as exc:
        provider(NAMES[0]).collect(TITLE)
    assert exc.value.code == "needs_sources"


def test_mixed_research(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.infra import gemini

    monkeypatch.setattr(c, "CLI_RESEARCH", "gemini")
    monkeypatch.setattr(gemini, "MODELS", ["research", "default"])
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic")

    def collect(client: gemini.Gemini, title: str) -> tuple[dict, dict]:
        client.required = {"dig"}
        client.metrics.update(calls=2, search_queries=[title])
        return {}, {"origin": "live"}

    monkeypatch.setattr(gemini.Gemini, "collect", collect)
    cli = c.CliProvider(NAMES[0], Event())
    assert cli.collect(TITLE)[1]["origin"] == "live"
    assert cli.required == {"dig"} and cli.metrics["calls"] == 2
    monkeypatch.setenv("AI_MAX_CALLS", "2")
    with pytest.raises(Problem) as exc:
        cli.generate("", {})
    assert exc.value.code == "ai_budget"


@pytest.mark.parametrize("name", NAMES)
def test_process(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    import tempfile

    monkeypatch.setenv("GEMINI_API_KEY", "synthetic")
    monkeypatch.setenv("AI_CLI_MODEL", "writer")
    monkeypatch.setattr(runner, "executable", lambda _: Path(sys.executable))
    args, payload = runner.command(name, TITLE)
    assert TITLE not in " ".join(args)
    assert "--model" in args and "writer" in args
    if name == "codex_cli":
        assert args[-1] == "-" and "shell_tool" in args and "read-only" in args
        assert payload.decode().strip() == TITLE
    else:
        assert "--disable-slash-commands" in args
        assert json.loads(payload)["message"]["content"] == TITLE
    answer = '{"ok":true}'
    usage = dict(input_tokens=9, output_tokens=4)
    raw = (
        json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": answer}})
        + "\n"
        + json.dumps({"type": "turn.completed", "usage": usage})
        if name == "codex_cli"
        else json.dumps(
            {"event": "result", "result": {"response": answer, "status": "SUCCESS", "usage": usage}}
        )
    )
    code = (
        "import sys,os; assert 'GEMINI_API_KEY' not in os.environ and 'MYSQL_PASSWORD' not in os.environ;"
        "assert not os.path.exists('README.md');assert sys.stdin.buffer.read()=="
        + repr(payload)
        + ";print("
        + repr(raw)
        + ")"
    )
    with tempfile.TemporaryDirectory() as root:
        monkeypatch.setenv("AI_CLI_HOME", root)
        monkeypatch.setattr(runner, "command", lambda *a: ([sys.executable, "-I", "-c", code], payload))
        assert runner.invoke(name, TITLE, time.monotonic() + 20, Event()) == (answer, 13)
        monkeypatch.setattr(
            runner,
            "command",
            lambda *a: ([sys.executable, "-I", "-c", "import time;time.sleep(10)"], payload),
        )
        with pytest.raises(Problem) as exc:
            runner.invoke(name, TITLE, time.monotonic() + 0.1, Event())
        assert exc.value.code == "ai_budget"


def test_closed_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_CLI_BIN", "missing.cmd")
    assert not runner.configured_cli(NAMES[0])
    with pytest.raises(Problem):
        runner.response(NAMES[1], b'{"event":"tool_call"}')
    stop = Event()
    stop.set()
    with pytest.raises(Problem) as exc:
        provider(NAMES[0], stop).collect(TITLE)
    assert exc.value.code == "cancelled"


@pytest.mark.skipif(
    os.getenv("STUDIO_INTEGRATION") != "1" or not os.getenv("MYSQL_DATABASE", "").endswith("_tests"),
    reason="Isolated MySQL required",
)
@pytest.mark.parametrize("name", NAMES)
def test_cli_http_plan(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    from uuid import uuid4

    from app.api import main
    from app.application import plan, runs
    from app.application.edit import revise
    from app.application.lease import Lease
    from app.infra.repository import Version, claim, find, sessions
    from fastapi.testclient import TestClient

    for module in (main, runs, plan):
        monkeypatch.setattr(module, "PROVIDER", name)
        monkeypatch.setattr(module, "MODELS", ["curated", "default"])
    client = TestClient(main.app, base_url="http://127.0.0.1:3100/api/v1")

    def post():
        return client.post("/runs", headers={"Idempotency-Key": str(uuid4())}, json={"title": TITLE})

    monkeypatch.setattr(main, "health", lambda: {"configured": False})
    assert post().status_code == 503
    monkeypatch.setattr(main, "health", lambda: {"configured": True})
    response = post()
    assert response.status_code == 202, response.text
    rid = response.json()["run_id"]
    token = claim(rid, "ai", 1)
    assert token
    replies = iter(
        [
            selection(),
            read(EX / "story.json"),
            dict(
                answer_supported=True,
                all_claims_supported=True,
                motion_matches_subject=True,
                narration_answers_title=True,
                issues="",
            ),
        ]
    )
    monkeypatch.setattr(c, "invoke", lambda *a: (json.dumps(next(replies)), 10))
    plan.plan(Lease(rid, token, 1))
    data = client.get("/runs/" + rid).json()
    assert data["provider"] == name and data["evidence"]["origin"] == "curated"
    assert data["scene_count"] == 15
    with sessions() as db:
        version = db.get(Version, find(db, rid).version_id)
        new = revise(version, "01", dict(lines=version.story_json["scenes"][0]["lines"]))
        assert new.evidence_json["origin"] == "curated"


def test_limit_cli_usage(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_MAX_TOKENS", "15")
    monkeypatch.setattr(c, "invoke", lambda *a: ("{}", 16))
    cli = c.CliProvider("codex_cli", Event())
    for _ in range(2):
        with pytest.raises(Problem) as exc:
            cli.generate("test", {})
        assert exc.value.code == "ai_budget"
    assert cli.metrics["tokens"] == 16 and cli.metrics["calls"] == 1


@pytest.mark.parametrize("name", NAMES)
def test_protocol_errors(name: str) -> None:
    payload = (
        {
            "event": "result",
            "result": {"status": "ERROR", "response": "{}", "usage": {"total_tokens": 3}},
        }
        if name == "antigravity_cli"
        else {"type": "item.completed", "item": {"type": "command_execution"}}
    )
    with pytest.raises(Problem) as exc:
        runner.response(name, json.dumps(payload).encode())
    assert exc.value.code == "ai_response"
