import hashlib
import json
import unicodedata
from datetime import UTC, datetime
from uuid import uuid4

DONE = {"ready", "failed", "needs_asset", "needs_sources", "cancelled"}


def now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def uid() -> str:
    return str(uuid4())


def digest(obj: object) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def normalize(title: str) -> str:
    return unicodedata.normalize("NFC", " ".join(title.split()))


class Problem(Exception):
    def __init__(self, code: str, message: str, status: int = 422, **details: object) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.details = details

    def dto(self, trace: str) -> dict:
        return dict(
            code=self.code,
            message=self.message,
            retryable=self.status in (429, 503),
            trace_id=trace,
            details=self.details,
        )
