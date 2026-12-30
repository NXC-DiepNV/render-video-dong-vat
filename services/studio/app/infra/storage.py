import hashlib
from pathlib import Path

from app.config import DATA, PROJECT
from app.domain.rules import Problem


def checksum(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def folder(v: object, rid: str) -> Path:
    return DATA / PROJECT / v.episode_id / f"v{v.version_no}" / rid


def safe_path(root: Path, key: str) -> Path:
    p = DATA / key
    if (
        not p.is_relative_to(root)
        or ".." in p.parts
        or any(x.is_symlink() for x in (p, *p.parents))
        or not p.resolve().is_relative_to(root)
        or not p.is_file()
    ):
        raise Problem("file_missing", "Tệp không tồn tại trong lần dựng này.", 404)
    return p
