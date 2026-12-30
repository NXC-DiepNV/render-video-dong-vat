import time
from datetime import timedelta

from app.domain.rules import DONE, Problem, now
from app.infra.repository import Delivery, Run, Version, enqueue, find, latest, record, sessions
from app.workers.jobs import celery
from sqlalchemy import or_, select


def recover() -> None:
    with sessions.begin() as db:
        stale = (
            select(Run)
            .where(
                Run.state.not_in(DONE),
                or_(
                    Run.lease_until < now(),
                    (Run.lease_token.is_(None)) & (Run.updated_at < now() - timedelta(seconds=120)),
                ),
            )
            .limit(30)
            .with_for_update(skip_locked=True)
        )
        for r in db.scalars(stale):
            if r.cancel_requested:
                record(db, r, "cancelled", r.progress)
                continue
            stage = "render" if db.get(Version, r.version_id).frozen_at else "ai"
            n = latest(db, r.id, stage)
            msg = db.scalar(select(Delivery).filter_by(run_id=r.id, stage=stage, delivery_no=n))
            if not r.lease_token:
                # Never discard a queued job just because a long film occupies the worker.
                # Re-publish the SAME delivery so the first consumer can still claim it.
                if msg.sent_at and msg.sent_at < now() - timedelta(seconds=300):
                    msg.sent_at = None
                    msg.available_at = now()
                    r.updated_at = now()
                continue
            r.lease_token = r.lease_until = None
            if n >= 4:
                r.error_json = Problem(
                    "worker_lost", "Worker đã ngắt quá nhiều lần. Kiểm tra dịch vụ và thử lại.", 503
                ).dto(r.id)
                record(db, r, "failed", r.progress)
            else:
                record(
                    db,
                    r,
                    "planning" if stage == "render" else "queued",
                    25 if stage == "render" else 0,
                    recovered=True,
                )
                enqueue(db, r, stage, n + 1)


def dispatch() -> bool:
    with sessions.begin() as db:
        d = db.scalar(
            select(Delivery)
            .where(Delivery.sent_at.is_(None), Delivery.available_at <= now())
            .order_by(Delivery.available_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if not d:
            return False
        if find(db, d.run_id).state not in DONE:
            d.attempts += 1
            try:
                celery.send_task(
                    "studio.execute", args=[d.run_id, d.stage, d.delivery_no], queue=d.stage, retry=False
                )
            except Exception:
                d.available_at = now() + timedelta(seconds=min(30, 2 ** min(d.attempts, 5)))
                return False
        d.sent_at = now()
        return True


if __name__ == "__main__":
    last = 0
    while True:
        try:
            if time.monotonic() - last > 12:
                recover()
                last = time.monotonic()
            if not dispatch():
                time.sleep(1)
        except Exception:
            print("dispatcher unavailable", flush=True)
            time.sleep(5)
