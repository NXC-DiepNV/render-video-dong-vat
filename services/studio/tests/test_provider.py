"""Synthetic responses only. No account or internet required."""

import json

import httpx
import pytest
from app.domain.rules import Problem
from app.infra import gemini as g
from run import ROOT, read


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> g.Gemini:
    monkeypatch.setattr(g, "MODELS", ["mock-research", "mock-writer"])
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-placeholder")
    monkeypatch.setattr(g.time, "sleep", lambda _: None)
    return g.Gemini()


def candidate(obj: dict) -> dict:
    return {"content": {"parts": [{"text": json.dumps(obj, ensure_ascii=False)}]}}


def test_grounded(client: g.Gemini, monkeypatch: pytest.MonkeyPatch) -> None:
    ex = ROOT / "examples/tilapia"
    t = "Cá con bơi về đâu khi gặp nguy hiểm?"
    research = read(ex / "research.json")
    story = read(ex / "story.json")
    metadata = {
        "groundingChunks": [
            {"web": {"uri": "https://example.org/verified", "title": "Synthetic fixture"}}
        ],
        "groundingSupports": [
            {"segment": {"text": f["claim"]}, "groundingChunkIndices": [0]}
            for f in research["facts"].values()
        ],
    }
    report = dict(
        status="ok",
        species=research["species"],
        answer=research["answer"],
        required_motions=["shelter"],
        brief="",
        facts=[
            dict(claim=f["claim"], source_id="S" + k[1:], level=f["level"])
            for k, f in research["facts"].items()
        ],
    )
    responses = iter(
        [
            {"groundingMetadata": metadata},
            candidate(report),
            candidate({}),
            candidate(story),
            candidate(
                dict(
                    answer_supported=True,
                    all_claims_supported=True,
                    motion_matches_subject=True,
                    narration_answers_title=True,
                    issues="",
                )
            ),
        ]
    )
    monkeypatch.setattr(client, "call", lambda *a, **kw: next(responses))
    research, evidence = client.collect(t)
    assert evidence["origin"] == "live"
    assert research["facts"]["F1"]["url"] == "https://example.org/verified"
    assert client.write(t, research) == story
    client.required = {"burrow"}
    with pytest.raises(Problem, match="động tác"):
        client.write(t, research)


@pytest.mark.parametrize("code,n", [(401, 1), (403, 1), (429, 3), (503, 3), (504, 3), (200, 1)])
def test_errors(client: g.Gemini, monkeypatch: pytest.MonkeyPatch, code: int, n: int) -> None:
    def mock(*args: object, **kwargs: object) -> httpx.Response:
        if code == 504:
            raise httpx.ReadTimeout("synthetic")
        return httpx.Response(code, json={"candidates": []})

    monkeypatch.setattr(httpx, "post", mock)
    with pytest.raises(Problem) as e:
        client.collect("Chim gì?")
    assert client.metrics["calls"] == n
    assert client.key not in str(e.value)


def test_no_sources(client: g.Gemini, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(client, "call", lambda *a, **kw: candidate({"url": "https://invented.example"}))
    with pytest.raises(Problem) as e:
        client.collect("Chim gì?")
    assert e.value.code == "needs_sources"
    assert not any(
        g.valid_source(url)
        for url in ("file:///a", "https://127.0.0.1/x", "https://a.local/x", "https://u:p@example.org")
    )


def test_repairs(client: g.Gemini, monkeypatch: pytest.MonkeyPatch) -> None:
    client.required = {"dig"}
    attempts = []

    def mock(*a: object, **kw: object) -> dict:
        attempts.append(a)
        return candidate({})

    monkeypatch.setattr(client, "call", mock)
    with pytest.raises(Problem):
        client.write("Cá?", read(ROOT / "examples/tilapia/research.json"))
    assert len(attempts) == 3
