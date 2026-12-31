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
        monkeypatch.setattr(
            runner, "command", lambda *a, search: ([sys.executable, "-I", "-c", code], payload)
        )
        assert runner.invoke(name, TITLE, time.monotonic() + 20, Event()) == (answer, 13)
        monkeypatch.setattr(
            runner,
            "command",
            lambda *a, search: ([sys.executable, "-I", "-c", "import time;time.sleep(10)"], payload),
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
        assert exc.value.details["tokens"] == 16
        assert exc.value.details["limit"] == 15
    assert cli.metrics["tokens"] == 16 and cli.metrics["calls"] == 1


def test_repair_reuses_only_verified_research(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_MAX_TOKENS", "250000")
    cli = c.CliProvider("codex_cli", Event())
    url = "https://example.org/study"
    cli.review_urls = {"F1": url}
    verdict = dict(
        answer_supported=True,
        all_claims_supported=True,
        motion_matches_subject=False,
        narration_answers_title=True,
        issues="motion",
    )

    def verify(message: str, deadline: float, stop: Event) -> tuple[str, int, dict]:
        assert "OUTPUT_SCHEMA=" not in message
        return json.dumps(dict(verdict, verified_fact_ids=["F1"])), 90000, {"S1": {"url": url}}

    monkeypatch.setattr(c, "invoke_source_review", verify)
    monkeypatch.setattr(
        c, "invoke", lambda *args: (json.dumps(dict(verdict, motion_matches_subject=True)), 1000)
    )
    data = dict(TITLE=TITLE, RESEARCH={"facts": {"F1": "test"}}, STORY={"draft": 1})
    assert not cli.review("check", data)["motion_matches_subject"]
    data["STORY"] = {"draft": 2}
    assert cli.review("check", data)["motion_matches_subject"]
    data["RESEARCH"]["facts"]["F1"] = "changed"
    assert not cli.review("check", data)["motion_matches_subject"]
    assert cli.metrics["tokens"] == 181000 and cli.metrics["calls"] == 3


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


def test_search_fragments() -> None:
    events = [
        dict(
            event="step_update",
            step_update=dict(step_type="agent_response", step_index=1, text_delta="ignored"),
        ),
        dict(
            event="step_update",
            step_update=dict(
                step_type="tool",
                state="DONE",
                tool_name="search_web",
                tool_info=dict(
                    output=[dict(url="https://example.org/study", snippet="Evidence from the study")]
                ),
            ),
        ),
        *[
            dict(
                event="step_update",
                step_update=dict(step_type="agent_response", step_index=3, text_delta=part),
            )
            for part in ['{"status":', '"ok"}']
        ],
        dict(event="result", result=dict(status="SUCCESS", usage=dict(total_tokens=12), response="")),
    ]
    raw = "\n".join(map(json.dumps, events)).encode()
    result, count, sources = runner._parse_response("antigravity_cli", raw, search=True)
    assert json.loads(result) == {"status": "ok"}
    assert count == 12
    assert sources["S1"]["summary"] == "Evidence from the study"


@pytest.mark.parametrize("raw", ["", "[{}]", "{}{}", "{", "<script>{}", r'{"x":"\u003cscript>"}'])
def test_invalid_search_response(raw: str) -> None:
    with pytest.raises(ValueError):
        c.CliProvider._parse_search_json(raw)


@pytest.mark.parametrize("mode", ["codex_search", "antigravity_search"])
@pytest.mark.parametrize(("pack", "motion"), [("gecko", "thrash"), ("snake", "shed_peel")])
def test_search_links_by_url(monkeypatch: pytest.MonkeyPatch, pack: str, motion: str, mode: str) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", mode)
    species = read(ROOT / "renderer/packs/catalog.json")[pack]["species"]
    url = "https://example.org/second"
    report = dict(
        status="ok",
        species=species,
        answer="Observed behavior.",
        brief="",
        required_motions=[motion],
        facts=[dict(claim="Observed behavior.", level="observed", source_id="S1")],
        sources=[dict(id="S1", title="Study", url=url, summary="Model summary")],
    )

    if mode == "codex_search":
        report["facts"][0]["excerpt"] = "Original evidence"

    def search(*args: object) -> tuple[str, int, dict]:
        return (
            "\ufeffResult:\n```json\n" + json.dumps(report) + "\n```",
            30,
            {
                "S1": dict(url="https://example.org/first", title="First", summary="Other evidence"),
                "S2": dict(url=url, title="Second", summary="Original evidence"),
            },
        )

    monkeypatch.setattr(c, "invoke_search", search)
    client = c.CliProvider("codex_cli", Event())
    research, evidence = client.collect("Test")
    assert client.required == {motion}
    assert research["facts"]["F1"]["url"] == url
    assert evidence["sources"][0]["summary"] == "Original evidence"
    check_evidence(research, evidence, "live")
    report["sources"][0]["url"] = "https://example.org/invented"
    with pytest.raises(Problem) as exc:
        client.collect("Test")
    assert exc.value.code == "needs_sources"


def test_search_schema(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "executable", lambda _: Path(sys.executable))
    args, data = runner.command("antigravity_cli", TITLE, search=True)
    assert TITLE not in " ".join(args)
    assert json.loads(data)["message"]["content"] == TITLE
    schema = json.loads(args[args.index("--json-schema") + 1])
    assert {"sources", "facts", "required_motions"} <= set(schema["required"])
    assert "--json-schema" not in runner.command("antigravity_cli", TITLE)[0]


def test_no_search_proof(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "antigravity_search")
    monkeypatch.setattr(c, "invoke_search", lambda *args: ("{}", 10, {}))
    with pytest.raises(Problem) as error:
        c.CliProvider("codex_cli", Event()).collect(TITLE)
    assert error.value.code == "needs_sources"


def test_answer_keeps_whole_sentences() -> None:
    assert c.CliProvider._trim_sentence("One. This is long.", 10) == "One."
    with pytest.raises(ValueError, match="answer_too_long"):
        c.CliProvider._trim_sentence("One long sentence.", 8)


@pytest.mark.parametrize("repaired", [True, False])
def test_motion_review_rechecks_draft(monkeypatch: pytest.MonkeyPatch, repaired: bool) -> None:
    monkeypatch.setenv("AI_MAX_REPAIRS", "1")
    story = read(EX / "story.json")
    issue = "Wrong scene transition"
    verdict = dict(
        answer_supported=True,
        all_claims_supported=True,
        motion_matches_subject=False,
        narration_answers_title=True,
        issues=issue,
    )
    replies = iter([selection(), story, verdict, story, dict(verdict, motion_matches_subject=repaired)])
    requests: list[str] = []

    def simulated(name: str, message: str, deadline: float, stop: Event) -> tuple[str, int]:
        requests.append(message)
        return json.dumps(next(replies)), 10

    monkeypatch.setattr(c, "invoke", simulated)
    cli = provider("codex_cli")
    research, _ = cli.collect(TITLE)
    if repaired:
        assert cli.write(TITLE, research) == story
    else:
        with pytest.raises(Problem) as exc:
            cli.write(TITLE, research)
        assert exc.value.code == "invalid_story"
        assert exc.value.details == {"reason": "motion_mismatch", "brief": issue}
    assert len(requests) == 5
    assert "motion_mismatch: " + issue in requests[3] and '"DRAFT"' in requests[3]


def test_missing_asset_before_generation(monkeypatch: pytest.MonkeyPatch) -> None:
    client = c.CliProvider("codex_cli", Event())
    client.required = {"missing_motion"}
    monkeypatch.setattr(c, "invoke", lambda *args: pytest.fail("unexpected CLI call"))
    with pytest.raises(Problem) as exc:
        client.write(TITLE, read(EX / "research.json"))
    assert exc.value.code == "needs_asset"
    assert exc.value.details["reason"] == "missing_asset"


@pytest.mark.parametrize("bad_motion", ["invented_motion", "regroup"])
def test_wrong_draft_motion_repaired(monkeypatch: pytest.MonkeyPatch, bad_motion: str) -> None:
    story = read(EX / "story.json")
    draft = read(EX / "story.json")
    for scene in draft["scenes"]:
        if scene["motion"] == "shelter":
            scene["motion"] = bad_motion
            scene["join"] = "scene"
    verdict = dict(
        answer_supported=True,
        all_claims_supported=True,
        motion_matches_subject=True,
        narration_answers_title=True,
        issues="",
    )
    replies = iter([selection(), draft, story, verdict])
    monkeypatch.setattr(c, "invoke", lambda *args: (json.dumps(next(replies)), 10))
    cli = provider("codex_cli")
    research, _ = cli.collect(TITLE)
    assert cli.write(TITLE, research) == story
    assert cli.metrics["calls"] == 4


def test_unverified_answer_still_blocked(monkeypatch: pytest.MonkeyPatch) -> None:
    verdict = dict(
        answer_supported=False,
        all_claims_supported=False,
        motion_matches_subject=False,
        narration_answers_title=True,
        issues="No evidence",
    )
    replies = iter([selection(), read(EX / "story.json"), verdict])
    monkeypatch.setattr(c, "invoke", lambda *args: (json.dumps(next(replies)), 10))
    cli = provider("codex_cli")
    research, _ = cli.collect(TITLE)
    with pytest.raises(Problem) as exc:
        cli.write(TITLE, research)
    assert exc.value.code == "needs_sources"
    assert cli.metrics["calls"] == 3


def codex_stream(*items: dict) -> bytes:
    events = [
        {"type": "thread.started", "thread_id": "test"},
        {
            "type": "item.completed",
            "item": {"type": "error", "severity": "warning", "message": "Metadata unavailable"},
        },
        {"type": "turn.started"},
        *[{"type": "item.completed", "item": item} for item in items],
        {
            "type": "turn.completed",
            "usage": {"input_tokens": 21, "cached_input_tokens": 2, "output_tokens": 3},
        },
    ]
    return "\n".join(map(json.dumps, events)).encode()


def codex_search_result(url: str) -> tuple[str, int, dict]:
    report = dict(
        status="ok",
        species="Eublepharis macularius",
        answer="Synthetic observation.",
        facts=[
            dict(
                claim="Synthetic observation.",
                level="observed",
                source_id="S3",
                excerpt="Synthetic observation in the study.",
            )
        ],
        required_motions=["thrash"],
        brief="",
        sources=[dict(id="S3", url=url, title="Study", summary="Synthetic observation in the study.")],
    )
    raw = codex_stream(
        dict(type="agent_message", phase="commentary", text="Searching"),
        dict(type="tool_call", tool="tool_search", url="https://example.org/not-a-source"),
        dict(id="item_0", type="tool_call", tool="exec"),
        dict(type="web_search", action=dict(type="search", query="https://example.org/not-a-source")),
        dict(type="web_search", action=dict(type="open_page", url=url)),
        dict(
            type="web_search",
            action=dict(
                type="find_in_page",
                url=url,
                pattern="study",
                snippet="Synthetic observation in the study.",
            ),
        ),
        dict(type="agent_message", phase="final_answer", text=json.dumps(report)),
    )
    return runner._parse_response("codex_cli", raw, search=True)


def test_budget_across_search_and_writing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_MAX_TOKENS", "250000")
    monkeypatch.setattr(c, "CLI_RESEARCH", "codex_search")
    raw, _, sources = codex_search_result("https://example.org/study")
    monkeypatch.setattr(c, "invoke_search", lambda *args: (raw, 240000, sources))
    monkeypatch.setattr(c, "invoke", lambda *args: ("{}", 10001))
    cli = c.CliProvider("codex_cli", Event())
    research, _ = cli.collect(TITLE)
    with pytest.raises(Problem) as exc:
        cli.write(TITLE, research)
    assert exc.value.code == "ai_budget"
    assert exc.value.details["token_usage"] == [["Nghiên cứu", 240000], ["Viết", 10001]]
    assert "250,001" in exc.value.message
    assert "240,000" in exc.value.details["brief"]


def test_codex_0180_search(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "codex_search")
    url = "https://example.org/study"
    parsed = codex_search_result(url)
    assert len(parsed[2]) == 1
    monkeypatch.setattr(c, "invoke_search", lambda *args: parsed)
    client = c.CliProvider("codex_cli", Event())
    research, evidence = client.collect("Offline")
    assert client.metrics["tokens"] == 24
    assert evidence["sources"][0]["id"] == "S3"
    assert research["facts"]["F1"]["url"] == url
    assert "Synthetic observation in the study." in research["facts"]["F1"]["locator"]
    check_evidence(research, evidence, "live")


@pytest.mark.parametrize(
    "item",
    [
        dict(type="error", severity="error", message="Private text"),
        dict(type="error", message="Private text"),
        dict(type="command_execution"),
        dict(type="other_search_tool"),
        dict(type="mcp_tool_call", tool="tool_search"),
    ],
)
def test_codex_rejects_bad_items(item: dict) -> None:
    with pytest.raises(Problem) as exc:
        runner._parse_response(
            "codex_cli", codex_stream(item, dict(type="agent_message", text="{}")), search=True
        )
    assert exc.value.code == "ai_response"
    assert "Private text" not in str(exc.value)


def test_codex_warning_needs_final_answer() -> None:
    raw = codex_stream(dict(type="agent_message", phase="commentary", text="Searching"))
    with pytest.raises(Problem) as exc:
        runner._parse_response("codex_cli", raw, search=True)
    assert exc.value.details["reason"] == "missing_answer"
    assert runner.response("codex_cli", codex_stream(dict(type="agent_message", text="{}"))) == (
        "{}",
        24,
    )


def test_codex_query_is_not_proof(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "codex_search")
    raw = codex_stream(
        dict(type="web_search", action=dict(type="search", query="https://example.org/study")),
        dict(type="agent_message", text='{"sources":[{"url":"https://example.org/study"}]}'),
    )
    parsed = runner._parse_response("codex_cli", raw, search=True)
    assert not parsed[2]
    monkeypatch.setattr(c, "invoke_search", lambda *args: parsed)
    with pytest.raises(Problem) as exc:
        c.CliProvider("codex_cli", Event()).collect("Offline")
    assert exc.value.code == "needs_sources"


def test_codex_tool_search_is_not_evidence() -> None:
    raw = codex_stream(
        dict(type="tool_call", tool="tool_search", output="https://example.org/ignored"),
        dict(type="agent_message", phase="final_answer", text="{}"),
    )
    assert runner._parse_response("codex_cli", raw, search=True) == ("{}", 24, {})
    with pytest.raises(Problem) as exc:
        runner.response("codex_cli", raw)
    assert exc.value.details == dict(reason="unexpected_item", item_type="tool_call", tool="tool_search")


@pytest.mark.parametrize(
    ("tool", "label"),
    [
        ("shell", "shell"),
        ("tool_search_extra", "tool_search_extra"),
        ("secret text\nhttps://example.org", "unknown"),
        (None, "unknown"),
    ],
)
def test_codex_tool_diagnostics(tool: str | None, label: str) -> None:
    raw = codex_stream(
        dict(type="tool_call", tool=tool, arguments="secret text", output="secret text"),
        dict(type="agent_message", text="{}"),
    )
    with pytest.raises(Problem) as exc:
        runner._parse_response("codex_cli", raw, search=True)
    assert exc.value.details == dict(reason="unexpected_item", item_type="tool_call", tool=label)
    assert "secret text" not in str(exc.value.dto("trace"))
    assert f"tool_call / {label}" in exc.value.message


def test_codex_exec_metadata_requires_web_evidence() -> None:
    raw = codex_stream(
        dict(id="item_0", type="tool_call", tool="exec"),
        dict(type="web_search", action=dict(type="search", query="https://example.org/query")),
        dict(type="agent_message", text='{"sources":[{"url":"https://example.org/invented"}]}'),
    )
    with pytest.raises(Problem) as exc:
        runner._parse_response("codex_cli", raw, search=True)
    assert exc.value.code == "needs_sources"
    assert exc.value.details["reason"] == "missing_web_url"
    with pytest.raises(Problem) as exc:
        runner.response("codex_cli", raw)
    assert exc.value.details["reason"] == "unexpected_item"


@pytest.mark.parametrize(
    "kind, extra",
    [
        ("tool_call", {"arguments": "not allowed"}),
        ("tool_call", {"output": "https://example.org/injected"}),
        ("tool_call", {"command": "not allowed"}),
        ("command_execution", {}),
        ("mcp_tool_call", {}),
    ],
)
def test_codex_exec_never_accepts_commands(kind: str, extra: dict) -> None:
    raw = codex_stream(
        dict(type="web_search", action=dict(type="open_page", url="https://example.org/study")),
        dict(type=kind, tool="exec", **extra),
        dict(type="agent_message", text="{}"),
    )
    with pytest.raises(Problem) as exc:
        runner._parse_response("codex_cli", raw, search=True)
    assert exc.value.details["reason"] == "unexpected_item"


@pytest.mark.parametrize("include_results", [False, True])
def test_codex_one_pdf_many_passages(monkeypatch: pytest.MonkeyPatch, include_results: bool) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "codex_search")
    url = "https://example.org/study.pdf#page=1"
    intro = "Abstract ... A preliminary introduction that ends mid"
    passages = [f"Experiment number {i} had a specific result." for i in range(1, 7)]
    report = dict(
        status="ok",
        species="Eublepharis macularius",
        answer="Observed behavior.",
        brief="",
        required_motions=["thrash"],
        facts=[
            dict(claim=f"Observation {i}.", level="observed", source_id="S1", excerpt=text)
            for i, text in enumerate(passages, 1)
        ],
        sources=[dict(id="S1", title="Study", url=url, summary=" ".join(passages))],
    )
    events = [
        dict(type="web_search", action=dict(type="open_page", url=url, title="untitled", snippet=intro))
    ]
    if include_results:
        events.extend(
            dict(
                type="web_search", action=dict(type="find_in_page", url=url, title="Study", snippet=text)
            )
            for text in reversed(passages)
        )
    raw = codex_stream(*events, dict(type="agent_message", text=json.dumps(report)))
    parsed = runner._parse_response("codex_cli", raw, search=True)
    monkeypatch.setattr(c, "invoke_search", lambda *args: parsed)
    client = c.CliProvider("codex_cli", Event())
    research, evidence = client.collect("Offline")
    if include_results:
        assert not client.review_urls
    else:
        assert client.review_urls == {f"F{i}": url for i in range(1, 7)}
        # Opening the shared PDF once does not vouch for all six claims.
        verdict = dict(
            answer_supported=True,
            all_claims_supported=True,
            motion_matches_subject=True,
            narration_answers_title=True,
            issues="Missing F1",
            verified_fact_ids=[f"F{i}" for i in range(2, 7)],
        )
        monkeypatch.setattr(
            c, "invoke_source_review", lambda *args: (json.dumps(verdict), 5, {"S1": {"url": url}})
        )
        with pytest.raises(Problem) as exc:
            client.review("Review", {"RESEARCH": research})
        assert exc.value.code == "needs_sources"
        assert exc.value.details["fact_ids"] == ["F1"]
        assert not exc.value.details["unopened_fact_ids"]
    check_evidence(research, evidence, "live")
    assert len(evidence["sources"]) == 6
    for i, src in enumerate(evidence["sources"], 1):
        key = f"F{i}"
        assert src["fact_ids"] == [key]
        assert src["summary"] == passages[i - 1]
        title = "Study" if include_results else "example.org"
        assert src["locator"] == research["facts"][key]["locator"] == title + " · " + passages[i - 1]


def test_codex_excerpt_cannot_cross_snippets() -> None:
    from app.infra.cli_research import match_excerpt

    assert not match_excerpt("two parts joined", "two parts\njoined")
    assert not match_excerpt("Fabricated... claim", "Fabricated... claim")
    assert (
        match_excerpt("synthetic    observation", "Synthetic observation here")
        == "Synthetic observation"
    )


@pytest.mark.parametrize("snippet", ["", "Abstract ... a different part of the document."])
@pytest.mark.parametrize(
    "opened,verified,ok",
    [
        ("open_page", ["F1"], True),
        ("find_in_page", ["F1"], True),
        ("search", ["F1"], False),
        ("other_url", ["F1"], False),
        ("open_page", [], False),
    ],
)
def test_codex_review_when_cli_hides_excerpts(
    monkeypatch: pytest.MonkeyPatch, snippet: str, opened: str, verified: list[str], ok: bool
) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "codex_search")
    url = "https://example.org/report"
    report = dict(
        status="ok",
        species="Eublepharis macularius",
        answer="Synthetic observation.",
        facts=[
            dict(
                claim="Synthetic observation.",
                level="observed",
                source_id="S3",
                excerpt="Evidence about the synthetic subject.",
            )
        ],
        required_motions=["thrash"],
        brief="",
        sources=[dict(id="S3", url=url, title="Study", summary="Unrelated abstract.")],
    )
    raw = codex_stream(
        dict(type="web_search", action=dict(type="open_page", url=url, snippet=snippet)),
        dict(type="agent_message", text=json.dumps(report)),
    )
    monkeypatch.setattr(
        c, "invoke_search", lambda *args: runner._parse_response("codex_cli", raw, search=True)
    )
    client = c.CliProvider("codex_cli", Event())
    research, _ = client.collect("Offline")
    assert client.review_urls == {"F1": url}
    assert "Unrelated" not in research["facts"]["F1"]["locator"]
    verdict = dict(
        answer_supported=True,
        all_claims_supported=True,
        motion_matches_subject=True,
        narration_answers_title=True,
        issues="",
        verified_fact_ids=verified,
    )
    action = (
        dict(type=opened, url=url)
        if opened != "other_url"
        else dict(type="open_page", url=url + "/other")
    )
    response = codex_stream(
        dict(type="web_search", action=action), dict(type="agent_message", text=json.dumps(verdict))
    )

    def review(message: str, deadline: float, stop: Event) -> tuple[str, int, dict]:
        assert url in message and "verified_fact_ids" in message
        return runner._parse_response("codex_cli", response, search=True, review=True)

    monkeypatch.setattr(c, "invoke_source_review", review)
    if ok:
        assert client.review("Review", {})["answer_supported"]
    else:
        with pytest.raises(Problem) as exc:
            client.review("Review", {})
        assert exc.value.code == "needs_sources"
        assert exc.value.details["fact_ids"] == ["F1"]
        assert exc.value.details["unopened_fact_ids"] == (
            ["F1"] if opened in ("search", "other_url") else []
        )
    assert client.metrics["calls"] == 2
    assert client.metrics["tokens"] == 48


def test_review_anchor_does_not_join_omissions() -> None:
    from app.infra.cli_research import review_excerpt

    assert review_excerpt("Abstract ... evidence in section two …") == "evidence in section two"
    assert not review_excerpt("first ... second")
    assert not review_excerpt("… https://example.org ... otherwise usable text")
    assert not review_excerpt("........................")


def test_codex_blocks_invalid_excerpt_before_writing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c, "CLI_RESEARCH", "codex_search")
    url = "https://example.org/article"
    result = dict(
        status="ok",
        species="Eublepharis macularius",
        answer="Synthetic answer.",
        facts=[dict(claim="Test claim", level="observed", source_id="S1", excerpt="... short ...")],
        required_motions=["thrash"],
        brief="",
        sources=[dict(id="S1", url=url, title="Study", summary="Report text.")],
    )
    monkeypatch.setattr(c, "invoke_search", lambda *args: (json.dumps(result), 1, {"S1": {"url": url}}))
    client = c.CliProvider("codex_cli", Event())
    with pytest.raises(Problem) as exc:
        client.collect("Offline")
    assert exc.value.code == "needs_sources"
    assert exc.value.details["reason"] == "invalid_excerpt"
    assert not client.review_urls
