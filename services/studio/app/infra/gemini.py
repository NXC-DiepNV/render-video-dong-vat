"""Gemini REST generateContent. Only grounding metadata may supply source locations."""

import json
import os
import random
import re
import time
from datetime import UTC, datetime
from ipaddress import ip_address
from typing import Literal
from urllib.parse import urlsplit

import httpx
from app.config import MODELS, ROOT
from app.domain.rules import Problem, digest
from app.infra.writer import StoryWriter, parse_json, prompt
from demo import check_evidence
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from run import read, validate


class Fact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    claim: str = Field(min_length=3, max_length=600)
    level: Literal["observed", "supported", "hypothesis", "folk"]
    source_id: str = Field(pattern=r"^S[1-9]\d*$")


class Research(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["ok", "needs_sources", "needs_asset"]
    species: str
    answer: str
    facts: list[Fact] = Field(max_length=32)
    required_motions: list[str]
    brief: str


def valid_source(url: str) -> bool:
    try:
        u = urlsplit(url)
        host = u.hostname or ""
        if (
            u.scheme != "https"
            or u.username
            or u.password
            or "." not in host
            or host.endswith((".local", ".internal", ".localhost"))
            or re.search(r"[\s\\]|[?&](?:key|token|api_key)=", url, re.I)
        ):
            return False
        try:
            return ip_address(host).is_global
        except ValueError:
            return not host.replace(".", "").isdigit()
    except ValueError:
        return False


def sources(candidate: dict) -> dict:
    g = candidate.get("groundingMetadata", {})
    chunks = g.get("groundingChunks", [])
    result = {}
    for ref in g.get("groundingSupports", []):
        sentence = ref.get("segment", {}).get("text", "").strip()
        if len(sentence) < 10 or re.search(r"[{}\\<>]", sentence):
            continue
        for idx in ref.get("groundingChunkIndices", []):
            if type(idx) is not int or not 0 <= idx < len(chunks):
                continue
            web = chunks[idx].get("web", {})
            url = web.get("uri", "")
            if not valid_source(url) or len(url) > 4096:
                continue
            result[f"S{len(result) + 1}"] = dict(
                url=url, title=web.get("title") or urlsplit(url).hostname, summary=sentence[:600]
            )
            if len(result) == 48:
                return result
    return result


class Gemini(StoryWriter):
    def __init__(self, research_only: bool = False) -> None:
        self.key = os.getenv("GEMINI_API_KEY", "")
        if not self.key or not all(
            re.fullmatch(r"[a-zA-Z0-9_.-]+", m) for m in (MODELS[:1] if research_only else MODELS)
        ):
            raise Problem("provider_unconfigured", "Thiếu khóa hoặc model Gemini.", 503)
        self.until = time.monotonic() + int(os.getenv("AI_TIMEOUT_S", "180"))
        self.metrics = {
            "models": MODELS,
            "calls": 0,
            "tokens": 0,
            "prompt_hash": digest([prompt(p) for p in ("01-research", "02-writer", "03-repair")]),
        }
        self.required = set()
        self.brief = ""

    def call(
        self, model: str, instruction: str, data: dict, schema: dict | None = None, search: bool = False
    ) -> dict:
        gen = {"maxOutputTokens": 8192}
        body = {
            "systemInstruction": {"parts": [{"text": instruction}]},
            "contents": [{"role": "user", "parts": [{"text": json.dumps(data, ensure_ascii=False)}]}],
            "generationConfig": gen,
        }
        if search:
            body["tools"] = [{"googleSearch": {}}]
        else:
            gen["responseMimeType"] = "application/json"
            if schema:
                gen["responseJsonSchema"] = schema
        for retry in range(3):
            remaining = self.until - time.monotonic()
            if remaining <= 0 or self.metrics["calls"] >= int(os.getenv("AI_MAX_CALLS", "7")):
                raise Problem("ai_budget", "Đã hết thời gian hoặc số lượt AI cho tập.", 429)
            if self.metrics["tokens"] >= int(os.getenv("AI_MAX_TOKENS", "50000")):
                raise Problem("ai_budget", "Đã đạt giới hạn token của tập.", 429)
            self.metrics["calls"] += 1
            delay = 2**retry + random.random()
            try:
                res = httpx.post(
                    "https://generativelanguage.googleapis.com/v1beta/models/"
                    + model
                    + ":generateContent",
                    headers={"x-goog-api-key": self.key},
                    json=body,
                    timeout=min(60, remaining),
                )
            except httpx.TransportError:
                code = 504
            else:
                code = res.status_code
                if code == 200:
                    try:
                        if len(res.content) > 1500000:
                            raise ValueError
                        obj = res.json()
                        self.metrics["tokens"] += int(
                            obj.get("usageMetadata", {}).get("totalTokenCount", 0)
                        )
                        if self.metrics["tokens"] > int(os.getenv("AI_MAX_TOKENS", "50000")):
                            raise Problem("ai_budget", "Đã vượt giới hạn token của tập.", 429)
                        candidate = obj["candidates"][0]
                        if candidate.get("finishReason", "STOP") != "STOP":
                            raise ValueError
                        return candidate
                    except (TypeError, ValueError, IndexError, KeyError):
                        raise Problem("ai_response", "Gemini không trả kết quả đầy đủ.", 503) from None
                if code in (401, 403, 404):
                    raise Problem("provider_unconfigured", "Kiểm tra quyền API và model Gemini.", 503)
                if code != 429 and code < 500:
                    raise Problem(
                        "ai_request", "Model từ chối định dạng hoặc công cụ. Kiểm tra cấu hình."
                    )
                after = res.headers.get("Retry-After", "")
                if after.isdigit():
                    delay = max(delay, float(after))
            if retry == 2 or delay >= self.until - time.monotonic():
                raise Problem(
                    "ai_quota" if code == 429 else "ai_network",
                    "Hết hạn mức hoặc mất kết nối Gemini.",
                    429 if code == 429 else 503,
                    retry_after=round(delay),
                )
            time.sleep(delay)
        raise RuntimeError

    @staticmethod
    def parse(candidate: dict) -> dict:
        raw = "".join(
            p.get("text", "")
            for p in candidate.get("content", {}).get("parts", [])
            if not p.get("thought")
        )
        return parse_json(raw)

    def generate(self, instruction: str, data: dict, schema: dict | None = None) -> dict:
        return self.parse(self.call(MODELS[0 if schema else 1], instruction, data, schema))

    def collect(self, title: str) -> tuple[dict, dict]:
        first = self.call(
            MODELS[0],
            prompt("01-research")
            + "\nỞ lượt tra cứu hãy viết báo cáo ngắn dạng văn bản có căn cứ cho từng mệnh đề, không dùng JSON.",
            {"TITLE": title},
            search=True,
        )
        links = sources(first)
        if not links:
            raise Problem("needs_sources", "Không có đoạn hỗ trợ gắn với nguồn từ Google Search.")
        catalog = read(ROOT / "renderer/packs/catalog.json")
        rules = """Chỉ dùng SOURCE_ID được cung cấp. Trả needs_sources nếu tiền đề sai hoặc đáp án không có bằng chứng. Kiểm tra loài, giới tính, tuổi, sinh cảnh và hành vi với catalog. required_motions liệt kê mã bắt buộc để minh họa đáp án. Nếu thiếu ghi needs_asset và brief gồm hành vi, tư thế đầu và cuối, lời nháp. Không dùng URL."""
        data = dict(
            TITLE=title,
            SOURCES={k: {"title": v["title"], "text": v["summary"]} for k, v in links.items()},
            CATALOG=catalog,
        )
        response = self.call(
            MODELS[0], prompt("01-research") + rules, data, Research.model_json_schema()
        )
        try:
            report = Research.model_validate(self.parse(response))
            if report.status == "needs_sources" or not report.facts:
                raise ValueError
            facts = {}
            ev = {"origin": "live", "sources": []}
            used = {}
            for i, f in enumerate(report.facts, 1):
                key = f"F{i}"
                src = links[f.source_id]
                locator = (str(src["title"])[:90] + " · " + src["summary"])[:640]
                facts[key] = dict(claim=f.claim, level=f.level, url=src["url"], locator=locator)
                if f.source_id not in used:
                    used[f.source_id] = dict(
                        id=f.source_id,
                        url=src["url"],
                        locator=locator,
                        summary=src["summary"],
                        fact_ids=[],
                        accessed_at=datetime.now(UTC).isoformat(),
                    )
                used[f.source_id]["fact_ids"].append(key)
            ev["sources"] = list(used.values())
            research = dict(species=report.species, answer=report.answer, facts=facts)
            validate("research", research)
            check_evidence(research, ev, "live")
        except (KeyError, TypeError, ValueError, ValidationError):
            raise Problem("needs_sources", "Dữ kiện chưa liên kết được với nguồn xác thực.") from None
        self.required = set(report.required_motions)
        if report.status == "needs_asset":
            self.brief = report.brief or report.answer
        self.metrics["search_queries"] = first.get("groundingMetadata", {}).get("webSearchQueries", [])[
            :10
        ]
        return research, ev
