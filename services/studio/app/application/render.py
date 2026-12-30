import json
import mimetypes
import os
import shutil
import time
import zipfile
from pathlib import Path

from app.application.lease import Lease
from app.config import DATA, ROOT
from app.domain.rules import Problem, digest, uid
from app.infra.process import execute
from app.infra.repository import Artifact, Version, find, record
from app.infra.storage import checksum, folder, safe_path
from PIL import Image
from run import BASE, read, studio
from sqlalchemy import select

FILES = {
    "clean.mp4": "clean",
    "subtitled.mp4": "subtitled",
    "narration.txt": "narration",
    "vi.srt": "srt",
    "captions.ass": "ass",
    "episode.json": "episode",
    "direction.json": "direction",
    "timeline.json": "timeline",
    "sources.json": "sources",
    "ambience.wav": "ambience",
    "checks.json": "report",
    "project.zip": "bundle",
}


def manifest(rid: str, p: Path, kind: str, scene: str = "00", key: str = "") -> Artifact:
    return Artifact(
        id=uid(),
        run_id=rid,
        kind=kind,
        scene_code=scene,
        file_key=p.relative_to(DATA).as_posix(),
        content_type=mimetypes.guess_type(p.name)[0] or "application/octet-stream",
        bytes_count=p.stat().st_size,
        sha256=checksum(p),
        metadata_json={"key": key},
    )


def cache_keys(t: dict) -> dict:
    paths = [
        BASE / "run.py",
        BASE / "scripts/studio.py",
        BASE / "packs/catalog.json",
        *sorted((BASE / "assets/v2").glob("*")),
        *sorted((BASE / "packs" / t["pack"]).glob("*")),
    ]
    version = digest([checksum(p) for p in paths if p.is_file()])
    return {
        s["id"]: digest(
            [version, t["pack"], t["pack_version"], s["motion"], s["first"], s["frames"], 1080, 30]
        )
        for s in t["scenes"]
    }


def prepare_cache(job: Lease, v: Version, keys: dict, cache: Path) -> None:
    with job.transaction() as (db, r, _):
        if not r.parent_run_id:
            return
        parent = find(db, r.parent_run_id)
        pv = db.get(Version, parent.version_id)
        old = folder(pv, parent.id)
        artifacts = list(db.scalars(select(Artifact).filter_by(run_id=parent.id)))
    forced = v.config_snapshot.get("force_scene")
    (cache / "shots").mkdir(parents=True)
    for a in artifacts:
        if a.kind not in ("shot", "proof", "clean"):
            continue
        if a.kind == "clean":
            if forced or a.metadata_json["key"] != digest(keys):
                continue
        elif forced == a.scene_code or a.metadata_json["key"] != keys.get(a.scene_code):
            continue
        try:
            p = safe_path(old, a.file_key)
            if checksum(p) == a.sha256:
                shutil.copyfile(p, (cache / "shots" if a.kind == "shot" else cache) / p.name)
        except (Problem, OSError):
            continue


def render(job: Lease) -> None:
    with job.transaction() as (_, r, v):
        t = v.timeline_json
        root = folder(v, r.id) / job.token
        rid = r.id
    if not root.resolve().is_relative_to(DATA):
        raise Problem("path", "Thư mục không hợp lệ.")
    if shutil.disk_usage(DATA.parent if not DATA.exists() else DATA).free < 1024**3:
        raise Problem("disk_full", "Cần ít nhất 1 GB trống để dựng.", 503)
    source = root / "input"
    source.mkdir(parents=True)
    cache = root / "cache"
    keys = cache_keys(t)
    prepare_cache(job, v, keys, cache)
    for kind in ("episode", "direction", "request", "research", "evidence", "story"):
        studio.save(source / (kind + ".json"), getattr(v, kind + "_json"))
    deadline = time.monotonic() + int(os.getenv("RENDER_TIMEOUT_S", "3600"))
    count = 0

    def notify(line: str) -> None:
        nonlocal count
        if line.startswith(("OK ", "REUSED ")):
            status, scene, frames = line.split()
            count += 1
            job.progress(
                "rendering",
                35 + int(48 * count / len(keys)),
                scene,
                frames=int(frames),
                finished=count,
                reused=status == "REUSED",
                hash=keys[scene],
            )
        elif line.startswith('{"stage"'):
            stage = json.loads(line)["stage"]
            if stage in ("muxing", "ass", "checking"):
                job.progress(
                    "checking" if stage == "checking" else "muxing",
                    {"muxing": 85, "ass": 91, "checking": 95}[stage],
                    step=stage,
                )

    def run(mode: str, target: Path) -> None:
        args = [BASE / "run.py", mode, source, "--out", target, "--jobs", os.getenv("RENDER_JOBS", "2")]
        if cache.exists():
            args.extend(["--reuse", cache])
        execute(args, job.lost, deadline, notify)
        if read(target / "timeline.json") != t:
            raise Problem("timeline", "Lịch không khớp với phiên bản đã lưu.")

    proof = root / "proof.tmp"
    run("proof", proof)
    for code in keys:
        with Image.open(proof / (code + ".png")) as im:
            if im.size != (1080, 640):
                raise Problem("proof", "Kích thước ảnh kiểm sai.")
            im.verify()
    proof = proof.rename(root / "proof")
    rows = [manifest(rid, proof / (k + ".png"), "proof", k, val) for k, val in keys.items()]
    with job.transaction() as (db, r, _):
        for row in rows:
            old = db.scalar(
                select(Artifact).filter_by(run_id=rid, kind="proof", scene_code=row.scene_code)
            )
            if old is None:
                db.add(row)
        record(db, r, "rendering", 35)
    result = root / "result.tmp"
    run("render", result)
    execute([ROOT / "ops/verify_run.py", result, "--decode"], job.lost, deadline, notify)
    with zipfile.ZipFile(result / "project.zip", "x", compression=zipfile.ZIP_DEFLATED) as z:
        for p in source.glob("*.json"):
            z.write(p, p.name)
        for name in (
            "timeline.json",
            "sources.json",
            "checks.json",
            "narration.txt",
            "captions.ass",
            "vi.srt",
            "scenes.csv",
        ):
            z.write(result / name, name)
        z.writestr(
            "README.txt",
            f"Wildlife Studio • {t['pack']} v{t['pack_version']}\nGiải nén vào input. Từ gốc cùng phiên bản mã chạy python renderer/run.py render input --out runs/new-output\n",
        )
        z.writestr("scene-hashes.json", json.dumps(keys))
    result = result.rename(root / "result")
    rows = [manifest(rid, result / name, kind, key=digest(keys)) for name, kind in FILES.items()]
    rows.extend(
        manifest(rid, result / "shots" / (code + ".mp4"), "shot", code, key)
        for code, key in keys.items()
    )
    with job.transaction() as (db, r, _):
        db.add_all(rows)
        record(db, r, "ready", 100)
