"""Structured search output requested from Codex and Antigravity."""

import re
import unicodedata

from app.infra.gemini import Fact, Research
from app.infra.writer import Review
from pydantic import BaseModel, ConfigDict, Field


class SearchSource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^S[1-9]\d*$")
    url: str
    title: str
    summary: str


class SearchReport(Research):
    sources: list[SearchSource] = Field(max_length=32)


class CodexFact(Fact):
    excerpt: str = Field(min_length=12, max_length=300)


class CodexSearchReport(SearchReport):
    facts: list[CodexFact] = Field(max_length=32)


class SourceReview(Review):
    model_config = ConfigDict(extra="forbid")
    verified_fact_ids: list[str] = Field(max_length=32)


def clean_excerpt(excerpt: str) -> str:
    needle = " ".join(unicodedata.normalize("NFC", excerpt).split())
    if len(needle) < 12 or re.search(r"https?://|\.\.\.|…|[{}\\<>]", needle, re.I):
        return ""
    return needle


def review_excerpt(excerpt: str) -> str:
    """Select a single contiguous search anchor, never join omitted text."""
    if re.search(r"https?://|[{}\\<>]", excerpt, re.I):
        return ""
    parts = (clean_excerpt(part) for part in re.split(r"\.{3,}|…", excerpt))
    return max((part for part in parts if any(c.isalpha() for c in part)), key=len, default="")


def match_excerpt(excerpt: str, passages: str) -> str:
    """Return only text present in a single tool excerpt for this URL."""
    needle = clean_excerpt(excerpt)
    if not needle:
        return ""
    for passage in passages.splitlines():
        text = " ".join(unicodedata.normalize("NFC", passage).split())
        match = re.search(re.escape(needle), text, re.I)
        if match:
            return match.group()
    return ""
