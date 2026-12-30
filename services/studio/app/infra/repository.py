from datetime import timedelta

from app.config import engine
from app.domain.rules import DONE, Problem, now, uid
from sqlalchemy import select
from sqlalchemy.ext.automap import automap_base
from sqlalchemy.orm import Session, sessionmaker

# Reflect the migrated DDL, including native MySQL JSON and ENUM types.
Base = automap_base()
Base.prepare(autoload_with=engine)
Run, Episode, Version, Artifact, Event, Delivery, Step = [
    Base.classes[k]
    for k in ("runs", "episodes", "episode_versions", "artifacts", "run_events", "outbox", "run_steps")
]
sessions = sessionmaker(engine, expire_on_commit=False)
engine.dispose()


def find(db: Session, rid: str, lock: bool = False) -> Run:
    r = db.get(Run, rid, with_for_update=lock)
    if not r:
        raise Problem("not_found", "Không tìm thấy lần dựng.", 404)
    return r


def record(
    db: Session, r: Run, state: str, percent: int, scene: str | None = None, **extra: object
) -> None:
    r.state = state
    r.progress = percent
    r.scene_code = scene
    r.updated_at = now()
    if state in DONE:
        r.finished_at = now()
        r.lease_token = r.lease_until = None
    db.add(Event(run_id=r.id, event_type=state, payload=dict(progress=percent, scene_id=scene, **extra)))


def enqueue(db: Session, r: Run, stage: str, n: int = 1) -> None:
    db.add(Delivery(id=uid(), run_id=r.id, stage=stage, delivery_no=n, available_at=now()))


def latest(db: Session, rid: str, stage: str) -> int | None:
    return db.scalar(
        select(Delivery.delivery_no)
        .filter_by(run_id=rid, stage=stage)
        .order_by(Delivery.delivery_no.desc())
        .limit(1)
    )


def claim(rid: str, stage: str, n: int) -> str | None:
    with sessions.begin() as db:
        r = find(db, rid, True)
        v = db.get(Version, r.version_id)
        if (
            r.state in DONE
            or r.cancel_requested
            or r.lease_token
            or stage != ("render" if v.frozen_at else "ai")
            or latest(db, rid, stage) != n
        ):
            return None
        r.lease_token = uid()
        r.lease_until = now() + timedelta(seconds=90)
        record(
            db, r, "previewing" if v.frozen_at else "researching", 28 if v.frozen_at else 4, attempt=n
        )
        return r.lease_token
