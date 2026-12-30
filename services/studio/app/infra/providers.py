from threading import Event
from typing import Protocol

from app.config import CLI_PROVIDERS
from app.domain.rules import Problem
from demo import read, resolve


class Provider(Protocol):
    metrics: dict

    def collect(self, title: str) -> tuple[dict, dict]: ...
    def write(self, title: str, research: dict) -> dict: ...


class Fixture:
    def __init__(self) -> None:
        self.metrics = {"provider": "fixture", "calls": 0}

    def collect(self, title: str) -> tuple[dict, dict]:
        case = resolve(title)
        return read(case / "research.json"), read(case / "evidence.json")

    def write(self, title: str, research: dict) -> dict:
        return read(resolve(title) / "story.json")


def provider(name: str, stop: Event | None = None) -> Provider:
    if name in CLI_PROVIDERS:
        from app.infra.cli_provider import CliProvider

        return CliProvider(name, stop or Event())
    if name == "fixture":
        return Fixture()
    if name == "gemini":
        from app.infra.gemini import Gemini

        return Gemini()
    raise Problem("provider_unconfigured", "Kiểm tra cấu hình nhà cung cấp.", 503)
