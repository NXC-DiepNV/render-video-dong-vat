import re
from typing import Annotated
from uuid import UUID

from app.application.runs import TITLES, snapshot, submit
from app.config import BROKER, CLI_PROVIDERS, MODELS, ORIGIN, PROVIDER, ROOT
from app.domain.rules import DONE, Problem, normalize, uid
from app.infra.repository import Artifact, Event, Run, Version, find, record, sessions
from app.infra.storage import folder, safe_path
from fastapi import FastAPI, Header, Query, Request
from fastapi import Path as Param
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from redis import Redis, RedisError
from run import read
from sqlalchemy import select, text, tuple_
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

app = FastAPI(docs_url=None, redoc_url=None)
prefix = "/api/v1"
Key = Annotated[UUID, Header(alias="Idempotency-Key")]


class Title(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200, pattern=r"\S")


class Edit(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    base_version: int = Field(ge=1)
    lines: list[Annotated[str, Field(min_length=1, max_length=29)]] = Field(min_length=1, max_length=22)
    seconds: float | None = Field(None, ge=1, le=20)
    force_render: bool = False


def error(req: Request, p: Problem) -> JSONResponse:
    return JSONResponse(p.dto(req.state.trace), status_code=p.status)


@app.middleware("http")
async def guard(req: Request, call_next) -> object:
    req.state.trace = uid()
    if req.method not in ("GET", "HEAD"):
        if req.headers.get("origin", ORIGIN) != ORIGIN or req.headers.get("host") not in (
            ORIGIN.split("//")[-1],
            "api:8000",
            "127.0.0.1:8104",
        ):
            return error(req, Problem("origin", "Nguồn gửi không được phép.", 403))
        if int(req.headers.get("content-length") or 0) > 16384:
            return error(req, Problem("too_large", "Dữ liệu quá dài."))
        if await req.body() and req.headers.get("content-type", "").split(";")[0] != "application/json":
            return error(req, Problem("invalid_json", "Cần dữ liệu JSON.", 400))
    try:
        response = await call_next(req)
    except Exception:
        return error(req, Problem("internal", "Có lỗi nội bộ. Xem mã truy vết.", 500))
    response.headers["X-Trace-Id"] = req.state.trace
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.exception_handler(Problem)
async def problem(req: Request, exc: Problem) -> JSONResponse:
    return error(req, exc)


@app.exception_handler(RequestValidationError)
async def validation(req: Request, exc: RequestValidationError) -> JSONResponse:
    return error(
        req,
        Problem(
            "invalid_request",
            "Kiểm tra tiêu đề, số ký tự và dữ liệu đã nhập.",
            400 if any(e["type"] == "json_invalid" for e in exc.errors()) else 422,
        ),
    )


@app.exception_handler(HTTPException)
async def http_error(req: Request, exc: HTTPException) -> JSONResponse:
    return error(req, Problem("http_error", "Địa chỉ hoặc thao tác không hợp lệ.", exc.status_code))


@app.exception_handler(SQLAlchemyError)
async def unavailable(req: Request, exc: SQLAlchemyError) -> JSONResponse:
    return error(req, Problem("database", "Không thể truy cập MySQL.", 503))


@app.get(prefix + "/health")
def health() -> dict:
    dbok = queue = renderer = ai = False
    configured = PROVIDER == "fixture"
    try:
        with sessions() as db:
            dbok = db.scalar(text("select 1")) == 1
    except SQLAlchemyError:
        pass
    try:
        broker = Redis.from_url(BROKER, socket_connect_timeout=1, socket_timeout=1)
        queue = bool(broker.ping())
        renderer = broker.get("studio:render") == b"ok"
        worker = broker.get("studio:ai")
        ai = bool(worker)
        configured = PROVIDER == "fixture" or (
            PROVIDER in (*CLI_PROVIDERS, "gemini") and all(MODELS) and worker == PROVIDER.encode()
        )
    except RedisError:
        pass
    return dict(
        status="ok" if all((dbok, queue, renderer, ai, configured)) else "degraded",
        database=dbok,
        queue=queue,
        renderer=renderer,
        provider=PROVIDER,
        configured=configured,
        ai_worker=ai,
        models=MODELS,
        titles=TITLES if PROVIDER == "fixture" else [],
        catalog=read(ROOT / "renderer/packs/catalog.json"),
    )


@app.post(prefix + "/runs", status_code=202)
def create(body: Title, key: Key) -> dict:
    if PROVIDER in CLI_PROVIDERS and not health()["configured"]:
        raise Problem(
            "provider_unconfigured",
            "Kiểm tra worker AI, cài đặt CLI, đăng nhập và cấu hình nguồn trong Cấu hình AI.",
            503,
        )
    if PROVIDER == "gemini" and not health()["configured"]:
        raise Problem("provider_unconfigured", "Kiểm tra worker AI, khóa và model Gemini.", 503)
    return submit(str(key), dict(title=normalize(body.title)))


@app.get(prefix + "/runs")
def history(limit: int = Query(20, ge=1, le=100), cursor: str | None = None) -> dict:
    with sessions() as db:
        q = select(Run).order_by(Run.created_at.desc(), Run.id.desc())
        if cursor:
            last = find(db, cursor)
            q = q.where(tuple_(Run.created_at, Run.id) < tuple_(last.created_at, last.id))
        rows = db.scalars(q.limit(limit + 1)).all()
        data = {"items": [snapshot(db, r, False) for r in rows[:limit]]}
        if len(rows) > limit:
            data["next_cursor"] = rows[limit - 1].id
        return data


@app.get(prefix + "/runs/{run_id}")
def get_run(run_id: UUID) -> dict:
    with sessions() as db:
        return snapshot(db, find(db, str(run_id)))


@app.get(prefix + "/runs/{run_id}/events")
def events(run_id: UUID, after: int = Query(0, ge=0)) -> list[dict]:
    with sessions() as db:
        r = find(db, str(run_id))
        return [
            dict(id=e.id, event_type=e.event_type, payload=e.payload)
            for e in db.scalars(
                select(Event)
                .filter_by(run_id=r.id)
                .where(Event.id > after)
                .order_by(Event.id)
                .limit(100)
            )
        ]


@app.post(prefix + "/runs/{run_id}/cancel")
def cancel(run_id: UUID) -> dict:
    with sessions.begin() as db:
        r = find(db, str(run_id), True)
        if r.state not in DONE and not r.cancel_requested:
            r.cancel_requested = True
            record(db, r, "cancelling" if r.lease_token else "cancelled", r.progress)
        return snapshot(db, r)


@app.post(prefix + "/runs/{run_id}/retry", status_code=202)
def retry(run_id: UUID, key: Key) -> dict:
    return submit(str(key), {}, str(run_id))


@app.patch(prefix + "/runs/{run_id}/scenes/{scene_id}", status_code=202)
def edit(
    run_id: UUID, scene_id: Annotated[str, Param(pattern=r"^(0[1-9]|1[0-6])$")], body: Edit, key: Key
) -> dict:
    return submit(str(key), body.model_dump(exclude_none=True), str(run_id), scene_id)


@app.get(prefix + "/runs/{run_id}/artifacts/{artifact_id}")
def download(run_id: UUID, artifact_id: UUID, request: Request) -> FileResponse:
    with sessions() as db:
        r = find(db, str(run_id))
        a = db.get(Artifact, str(artifact_id))
        if not a or a.run_id != r.id:
            raise Problem("not_found", "Tệp không thuộc lần dựng.", 404)
        p = safe_path(folder(db.get(Version, r.version_id), r.id), a.file_key)
        if p.stat().st_size != a.bytes_count:
            raise Problem("file_invalid", "Kích thước tệp đã thay đổi.", 409)
        if value := request.headers.get("range"):
            match = re.fullmatch(r"bytes=(\d{0,18})-(\d{0,18})", value)
            if not match:
                raise Problem("range", "Khoảng byte không hợp lệ.", 416)
            start, end = match.groups()
            if (
                (not start and not int(end or 0))
                or int(start or 0) >= a.bytes_count
                or (start and end and int(start) > int(end))
            ):
                raise Problem("range", "Khoảng byte vượt tệp.", 416)
        return FileResponse(
            p,
            media_type=a.content_type,
            filename=p.name,
            content_disposition_type="inline" if p.suffix in (".mp4", ".png", ".wav") else "attachment",
        )
