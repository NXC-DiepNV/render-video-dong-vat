import json
import logging
import os
import shutil
import threading
import time

from app.application.lease import Lease
from app.config import BROKER, CLI_PROVIDERS, MODELS, PROVIDER, engine
from app.domain.rules import Problem
from app.infra.repository import claim, find, record, sessions
from celery import Celery
from celery.signals import worker_process_init, worker_ready
from redis import Redis, RedisError

celery = Celery("studio", broker=BROKER)
celery.conf.update(
    task_ignore_result=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    accept_content=["json"],
    broker_connection_timeout=4,
    broker_connection_retry_on_startup=True,
)


@worker_process_init.connect
def reset(**kwargs: object) -> None:
    engine.dispose(close=False)


@worker_ready.connect
def ready(sender: object, **kwargs: object) -> None:
    queues = [q.name for q in sender.task_consumer.queues]

    def beat() -> None:
        client = Redis.from_url(BROKER)
        while True:
            try:
                if "ai" in queues:
                    configured = PROVIDER == "fixture" or (
                        PROVIDER == "gemini" and all(MODELS) and os.getenv("GEMINI_API_KEY")
                    )
                    if PROVIDER in CLI_PROVIDERS:
                        from app.infra.cli_runner import configured_cli

                        configured = configured_cli(PROVIDER)
                    client.setex("studio:ai", 45, PROVIDER if configured else "missing")
                if "render" in queues:
                    client.setex(
                        "studio:render",
                        45,
                        "ok"
                        if all(shutil.which(k) for k in ("g++", "ffmpeg", "ffprobe"))
                        else "missing",
                    )
            except RedisError:
                pass
            time.sleep(12)

    threading.Thread(target=beat, daemon=True).start()


@celery.task(name="studio.execute")
def execute_job(rid: str, stage: str, n: int) -> None:
    token = claim(rid, stage, n)
    if not token:
        return
    job = Lease(rid, token, n)
    job.thread.start()
    try:
        if stage == "ai":
            from app.application.plan import plan

            plan(job)
        else:
            from app.application.render import render

            render(job)
    except Exception as exc:
        logging.error(json.dumps(dict(run_id=rid, stage=stage, attempt=n, error=type(exc).__name__)))
        err = (
            exc
            if isinstance(exc, Problem)
            else Problem("processing_error", "Lỗi xử lý. Kiểm tra dịch vụ và dữ liệu đầu vào.", 503)
        )
        if isinstance(exc, ValueError):
            err = Problem(
                "needs_asset" if str(exc).startswith("needs_asset") else "invalid_story",
                "Kiểm tra mã động tác, nhịp đọc và dữ kiện.",
            )
        with sessions.begin() as db:
            r = find(db, rid, True)
            if r.lease_token != token:
                return
            if r.cancel_requested:
                record(db, r, "cancelled", r.progress)
            else:
                r.error_json = dict(err.dto(r.id), stage=r.state)
                if scene := err.details.get("scene_id"):
                    r.error_json["scene_id"] = scene
                record(
                    db,
                    r,
                    err.code if err.code in ("needs_asset", "needs_sources") else "failed",
                    r.progress,
                )
    finally:
        job.stop.set()
