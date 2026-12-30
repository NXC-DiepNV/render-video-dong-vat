from app.config import CLI_PROVIDERS, MODELS, PROJECT, PROVIDER
from app.domain.rules import DONE, Problem, digest, uid
from app.infra.repository import Artifact, Episode, Run, Version, enqueue, find, record, sessions
from demo import resolve
from run import ROOT, read, studio, validate
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

TITLES = [read(ROOT / "examples" / k / "request.json")["title"] for k in ("tilapia", "eggs", "koel")]


def accepted(r: Run, v: Version) -> dict:
    return dict(run_id=r.id, episode_id=v.episode_id, version=v.version_no, state=r.state)


def snapshot(db: Session, r: Run, detail: bool = True) -> dict:
    v = db.get(Version, r.version_id)
    result = dict(
        **accepted(r, v),
        title=v.request_json["title"],
        provider=r.provider,
        progress=r.progress,
        created_at=r.created_at.isoformat() + "Z",
        artifacts=[],
    )
    if r.error_json:
        result["error"] = r.error_json
    if r.scene_code:
        result["scene_id"] = r.scene_code
    if r.parent_run_id:
        result["parent_run_id"] = r.parent_run_id
    if v.timeline_json:
        t = v.timeline_json
        result.update(scene_count=len(t["scenes"]), duration_s=t["duration_s"])
        if detail:
            result["scenes"] = t["scenes"]
    if detail and v.research_json:
        result["research"] = v.research_json
    if detail and v.evidence_json:
        result["evidence"] = v.evidence_json
    q = select(Artifact).filter_by(run_id=r.id)
    if not detail:
        q = q.filter_by(kind="proof", scene_code="01")
    for a in db.scalars(q):
        result["artifacts"].append(
            dict(
                id=a.id,
                kind=a.kind,
                scene_id=a.scene_code,
                size_bytes=a.bytes_count,
                sha256=a.sha256,
                url=f"/api/v1/runs/{r.id}/artifacts/{a.id}",
            )
        )
    return result


def replay(db: Session, key: str, h: str) -> dict | None:
    r = db.scalar(select(Run).filter_by(idempotency_key=key))
    if not r:
        return None
    if r.request_hash != h:
        raise Problem("idempotency_conflict", "Khóa gửi đã được dùng cho nội dung khác.", 409)
    return accepted(r, db.get(Version, r.version_id))


def submit(key: str, body: dict, parent: str | None = None, scene: str | None = None) -> dict:
    kind = "edit" if scene else "retry" if parent else "create"
    h = digest([kind, parent, scene, body])
    try:
        with sessions.begin() as db:
            if existing := replay(db, key, h):
                return existing
            cfg = dict(provider=PROVIDER, models=MODELS)
            if parent:
                old = find(db, parent, True)
                if existing := replay(db, key, h):
                    return existing
                prev = db.get(Version, old.version_id)
                ep = db.get(Episode, prev.episode_id, with_for_update=True)
                if scene:
                    from app.application.edit import revise

                    if (
                        old.state != "ready"
                        or body["base_version"] != ep.latest_version
                        or prev.version_no != ep.latest_version
                    ):
                        raise Problem(
                            "stale_version", "Đã có phiên bản mới hơn. Hãy mở lịch sử để đối chiếu.", 409
                        )
                    ep.latest_version += 1
                    v = revise(prev, scene, body)
                elif old.state not in DONE - {"ready"}:
                    raise Problem("invalid_retry", "Chỉ thử lại khi đã dừng hoặc gặp lỗi.", 409)
                elif prev.frozen_at:
                    v = prev
                else:
                    ep.latest_version += 1
                    v = Version(
                        id=uid(),
                        episode_id=ep.id,
                        version_no=ep.latest_version,
                        request_json=prev.request_json,
                        config_snapshot=cfg,
                    )
            else:
                validate("request", body)
                if not studio.safe_text(body["title"]):
                    raise Problem("invalid_title", "Tiêu đề chứa ký tự không hợp lệ.")
                ep = Episode(id=uid(), project_id=PROJECT, title=body["title"], latest_version=1)
                db.add(ep)
                db.flush()
                v = Version(
                    id=uid(), episode_id=ep.id, version_no=1, request_json=body, config_snapshot=cfg
                )
            if not v.frozen_at:
                if PROVIDER == "fixture":
                    try:
                        resolve(v.request_json["title"])
                    except ValueError:
                        raise Problem(
                            "fixture_title_unknown",
                            "Bạn đang dùng dữ liệu mẫu. Chọn một đề tài bên dưới hoặc cấu hình AI để viết tập mới.",
                            titles=TITLES,
                        ) from None
                elif PROVIDER not in (*CLI_PROVIDERS, "gemini") or not all(MODELS):
                    raise Problem("provider_unconfigured", "Kiểm tra cấu hình AI và tên model.", 503)
            db.add(v)
            db.flush()
            r = Run(
                id=uid(),
                version_id=v.id,
                parent_run_id=parent,
                origin_kind=kind,
                idempotency_key=key,
                request_hash=h,
                provider=v.config_snapshot["provider"],
                state="queued",
            )
            db.add(r)
            db.flush()
            record(db, r, "queued", 0)
            enqueue(db, r, "render" if v.frozen_at else "ai")
            return accepted(r, v)
    except IntegrityError:
        with sessions() as db:
            if existing := replay(db, key, h):
                return existing
        raise
