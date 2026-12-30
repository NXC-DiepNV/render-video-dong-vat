from collections.abc import Iterator
from contextlib import contextmanager
from datetime import timedelta
from threading import Event, Thread

from app.domain.rules import Problem, now, uid
from app.infra.repository import Run, Step, Version, find, record, sessions
from sqlalchemy.orm import Session


class Lease:
    def __init__(self, rid: str, token: str, attempt: int) -> None:
        self.id = rid
        self.token = token
        self.attempt = attempt
        self.stop = Event()
        self.lost = Event()
        self.thread = Thread(target=self.heartbeat, daemon=True)

    @contextmanager
    def transaction(self) -> Iterator[tuple[Session, Run, Version]]:
        with sessions.begin() as db:
            r = find(db, self.id, True)
            if (
                r.lease_token != self.token
                or r.lease_until < now()
                or r.cancel_requested
                or self.lost.is_set()
            ):
                raise Problem("cancelled", "Đã dừng lần dựng.")
            yield db, r, db.get(Version, r.version_id)

    def heartbeat(self) -> None:
        while not self.stop.wait(2):
            try:
                with self.transaction() as (_, r, _v):
                    if r.lease_until < now() + timedelta(seconds=70):
                        r.lease_until = now() + timedelta(seconds=90)
            except Exception:
                self.lost.set()
                return

    def progress(self, state: str, pct: int, scene: str | None = None, **metrics: object) -> None:
        with self.transaction() as (db, r, v):
            record(db, r, state, pct, scene, **metrics)
            if scene:
                db.add(
                    Step(
                        id=uid(),
                        run_id=r.id,
                        stage=state,
                        scene_code=scene,
                        attempt=self.attempt,
                        state="reused" if metrics.get("reused") else "done",
                        input_hash=metrics.get("hash", r.request_hash),
                        metrics_json=metrics,
                        ended_at=now(),
                    )
                )
