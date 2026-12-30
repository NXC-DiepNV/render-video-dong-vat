from app.application.lease import Lease
from app.config import MODELS, PROVIDER, evidence_origin
from app.domain.rules import Problem, now, uid
from app.infra.providers import provider
from app.infra.repository import Step, enqueue, record
from compile_story import compile_story
from demo import check_evidence
from run import assemble, validate
from typeset import build_ass


def plan(job: Lease) -> None:
    with job.transaction() as (_, r, v):
        req = v.request_json
        name = r.provider
        config = v.config_snapshot
    title = req["title"]
    if name != PROVIDER or config["models"] != MODELS:
        raise Problem("provider_unconfigured", "Cấu hình AI đã thay đổi. Hãy tạo lại tác vụ.", 503)
    client = provider(name, job.lost)
    start = now()
    research, evidence = client.collect(title)
    try:
        validate("research", research)
        check_evidence(research, evidence, evidence_origin(config))
    except ValueError as exc:
        raise Problem("needs_sources", "Chưa đủ nguồn liên kết với từng dữ kiện.") from exc
    with job.transaction() as (db, r, v):
        v.research_json = research
        v.evidence_json = evidence
        record(db, r, "writing", 12, sources=len(evidence["sources"]))
    story = client.write(title, research)
    job.progress("planning", 21)
    ep, dr = compile_story(req, research, story)
    timeline, _ = assemble(ep, dr)
    build_ass(timeline)
    with job.transaction() as (db, r, v):
        v.story_json = story
        v.episode_json = ep
        v.direction_json = dr
        v.timeline_json = timeline
        v.frozen_at = now()
        db.add(
            Step(
                id=uid(),
                run_id=r.id,
                stage="ai",
                attempt=job.attempt,
                state="done",
                input_hash=r.request_hash,
                metrics_json=client.metrics,
                started_at=start,
                ended_at=now(),
            )
        )
        r.lease_token = r.lease_until = None
        record(db, r, "planning", 25, scenes=len(timeline["scenes"]))
        enqueue(db, r, "render")
