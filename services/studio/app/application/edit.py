import re
from copy import deepcopy

from app.config import evidence_origin
from app.domain.rules import Problem, normalize, now, uid
from app.infra.repository import Version
from compile_story import compile_story
from demo import check_evidence
from run import assemble
from typeset import build_ass


def revise(prev: Version, scene: str, body: dict) -> Version:
    story = deepcopy(prev.story_json)
    shots = prev.timeline_json["scenes"]
    idx = int(scene) - 1
    if not 0 <= idx < len(shots):
        raise Problem("scene_unknown", "Không tìm thấy cảnh.", 404)
    beat = story["scenes"][idx]
    lines = [normalize(line) for line in body["lines"]]
    new_numbers = set(re.findall(r"\d+", " ".join(lines)))
    if not new_numbers.issubset(re.findall(r"\d+", " ".join(beat["lines"]))):
        raise Problem("needs_sources", "Có số liệu mới. Hãy xác minh nguồn và tạo tập mới.")
    if beat["lines"] != lines:
        beat["lines"] = lines
        beat.pop("cue_weights", None)
    if "seconds" in body:
        total = 0
        for i, (s, b) in enumerate(zip(shots, story["scenes"], strict=True)):
            frames = round(body["seconds"] * 30) if i == idx else s["frames"]
            b["seconds"] = frames / 30
            total += frames
        story["duration_s"] = total / 30
    try:
        check_evidence(
            prev.research_json,
            prev.evidence_json,
            evidence_origin(prev.config_snapshot),
        )
        ep, dr = compile_story(prev.request_json, prev.research_json, story)
        t, _ = assemble(ep, dr)
        build_ass(t)
    except ValueError as e:
        raise Problem("invalid_edit", "Kiểm tra nhịp đọc và tổng 60–120 giây. " + str(e)[:170]) from None
    config = {
        **prev.config_snapshot,
        "force_scene": scene if body.get("force_render") else None,
        "review": "pending",
    }
    return Version(
        id=uid(),
        episode_id=prev.episode_id,
        version_no=prev.version_no + 1,
        request_json=prev.request_json,
        research_json=prev.research_json,
        evidence_json=prev.evidence_json,
        story_json=story,
        episode_json=ep,
        direction_json=dr,
        timeline_json=t,
        config_snapshot=config,
        frozen_at=now(),
    )
