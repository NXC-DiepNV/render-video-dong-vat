"""Pinned, project-local Windows distributions. Publish only verified, complete trees."""

import hashlib
import http.client
import json
import os
import shutil
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
LOCK = json.loads((ROOT / "ops/windows-tools.lock.json").read_text("utf8"))
CACHE = RUNS / "downloads"
MYSQL = RUNS / "mysql" / Path(LOCK["mysql"]["file"]).stem
REDIS = RUNS / "redis" / Path(LOCK["redis"]["file"]).stem
NODE = RUNS / "node"


def checksum(path: Path) -> str:
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def fetch(package: dict, cache: Path = CACHE) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / package["file"]
    expected = package["sha256"]
    if target.is_file() and checksum(target) == expected:
        return target
    print("  Tải", target.name, flush=True)
    for url in package["urls"]:
        if not url.startswith("https://"):
            raise ValueError("Chỉ cho phép tải qua HTTPS.")
        for attempt in range(3):
            with tempfile.TemporaryDirectory(dir=cache) as temp:
                staged = Path(temp) / "download"
                try:
                    with urllib.request.urlopen(url, timeout=90) as response, staged.open("wb") as out:
                        shutil.copyfileobj(response, out, 1024 * 1024)
                    if checksum(staged) != expected:
                        raise OSError("SHA-256 không khớp")
                    staged.replace(target)
                    return target
                except (OSError, http.client.HTTPException) as exc:
                    error = str(exc)
                    if attempt < 2:
                        time.sleep(2**attempt)
    raise RuntimeError(f"Không tải được {target.name}. {error}")


def unpack_zip(source: Path, folder: Path) -> None:
    with zipfile.ZipFile(source) as z:
        for entry in z.infolist():
            path = Path(entry.filename)
            if path.anchor or ".." in path.parts or ":" in entry.filename:
                raise ValueError("Đường dẫn không hợp lệ trong gói ZIP.")
            z.extract(entry, folder)


def install_tree(key: str, dest: Path, required: tuple[str, ...]) -> None:
    if all((dest / name).is_file() for name in required):
        return
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError(f"Thiếu thành phần trong {dest}. Giữ nguyên thư mục cũ. Kiểm tra bản cài.")
    pkg = LOCK[key]
    source = fetch(pkg)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=RUNS) as temp:
        unpack_zip(source, Path(temp))
        folder = Path(temp) / Path(pkg["file"]).stem
        if not all((folder / name).is_file() for name in required):
            raise RuntimeError(f"Gói {key} không đủ tệp.")
        if dest.exists():
            dest.rmdir()  # only an empty directory
        folder.rename(dest)


def install_ffmpeg() -> None:
    dest = RUNS / "bin"
    dest.mkdir(exist_ok=True)
    for name in ("ffmpeg.exe", "ffprobe.exe"):
        if (dest / name).is_file():
            continue
        with zipfile.ZipFile(fetch(LOCK["ffmpeg"])) as z, tempfile.TemporaryDirectory(dir=RUNS) as temp:
            entry = next(file for file in z.namelist() if file.endswith("/bin/" + name))
            staged = Path(temp) / name
            with z.open(entry) as src, staged.open("wb") as output:
                shutil.copyfileobj(src, output)
            staged.rename(dest / name)


def mingw_package(filename: str) -> Path:
    return fetch(
        dict(
            file=filename,
            sha256=LOCK["ucrt64"][filename],
            urls=[
                f"https://{mirror}/mingw/ucrt64/{filename}"
                for mirror in ("repo.msys2.org", "mirror.msys2.org")
            ],
        )
    )


def install_compiler() -> None:
    dest = RUNS / "ucrt64"
    required = ("bin/g++.exe", "include/cairo/cairo.h", "bin/libcairo-2.dll")
    if all((dest / file).is_file() for file in required):
        return
    if dest.exists():
        raise RuntimeError(f"Đã có thư mục {dest} nhưng thiếu GCC hoặc Cairo. Giữ nguyên bản cũ.")
    with tempfile.TemporaryDirectory(dir=RUNS) as temp:
        folder = Path(temp)
        # The standalone CPython 3.12 wheel is used only to unpack MSYS2, never in the app.
        wheel = fetch(LOCK["zstandard"])
        lib = RUNS / "bootstrap" / wheel.stem
        if not lib.exists():
            (folder / "lib").mkdir()
            unpack_zip(wheel, folder / "lib")
            lib.parent.mkdir(parents=True, exist_ok=True)
            (folder / "lib").rename(lib)
        sys.path.insert(0, str(lib))
        try:
            import zstandard
        finally:
            sys.path.pop(0)
        aliases: list[tuple[Path, Path]] = []
        with ThreadPoolExecutor(max_workers=4) as pool:
            for archive in pool.map(mingw_package, LOCK["ucrt64"]):
                with (
                    archive.open("rb") as stream,
                    zstandard.ZstdDecompressor().stream_reader(stream) as reader,
                    tarfile.open(fileobj=reader, mode="r|") as tar,
                ):
                    for member in tar:
                        if member.isfile() and member.name.startswith("ucrt64/"):
                            tar.extract(member, folder, filter="data")
                        elif member.islnk() and member.name.startswith("ucrt64/"):
                            # Streaming tar readers cannot seek back to GCC aliases such as g++.exe.
                            alias = (folder / member.name).resolve()
                            original = (folder / member.linkname).resolve()
                            if not all(p.is_relative_to(folder / "ucrt64") for p in (alias, original)):
                                raise ValueError("Liên kết ngoài thư mục UCRT64.")
                            aliases.append((original, alias))
        for original, alias in aliases:
            alias.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, alias)
        if not all((folder / "ucrt64" / file).is_file() for file in required):
            raise RuntimeError("Thiếu GCC hoặc Cairo trong các gói MSYS2.")
        (folder / "ucrt64").rename(dest)


def install() -> None:
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = [
            pool.submit(install_tree, "mysql", MYSQL, ("bin/mysqld.exe",)),
            pool.submit(install_tree, "redis", REDIS, ("redis-server.exe", "msys-2.0.dll")),
            pool.submit(install_tree, "node", NODE, ("node.exe", "npm.cmd")),
            pool.submit(install_ffmpeg),
        ]
        for task in tasks:
            task.result()
    install_compiler()


def runtime_path() -> str:
    return os.pathsep.join([str(RUNS / "ucrt64/bin"), str(RUNS / "bin"), str(NODE), os.environ["PATH"]])
