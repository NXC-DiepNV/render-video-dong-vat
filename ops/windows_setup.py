"""Run via setup.bat. A separate --check pass never downloads or migrates anything."""

import argparse
import os
import subprocess as sp
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ops import windows_database as database
from ops import windows_packages as packages

ROOT = packages.ROOT
RUNS = packages.RUNS
WEB = ROOT / "apps/web"
PY = ROOT / ".venv/Scripts/python.exe"


def load_config(check: bool) -> dict[str, str]:
    path = ROOT / ".env"
    if not path.exists():
        if (RUNS / "mysqldata").exists():
            raise RuntimeError("Đã có dữ liệu MySQL. Khôi phục .env cũ trước khi chạy lại.")
        if check:
            raise RuntimeError("Chưa có .env. Hãy chạy setup.bat.")
        sp.run([PY, ROOT / "ops/init_env.py"], cwd=ROOT, check=True)
    return dict(
        line.strip().split("=", 1)
        for line in path.read_text("utf-8-sig").splitlines()
        if "=" in line and not line.lstrip().startswith("#")
    )


def build_web() -> None:
    node = packages.NODE / "node.exe"
    npm = packages.NODE / "node_modules/npm/bin/npm-cli.js"
    env = dict(
        os.environ,
        NEXT_TELEMETRY_DISABLED="1",
        npm_config_cache=str(RUNS / "npm"),
        NODE_ENV="production",
    )
    sp.run([node, npm, "ci", "--include=dev", "--no-audit", "--no-fund"], cwd=WEB, env=env, check=True)
    sp.run([node, npm, "run", "build"], cwd=WEB, env=env, check=True)


def check_install(config: dict[str, str]) -> None:
    for file in [
        PY,
        RUNS / "mysqldata/mysql.ibd",
        WEB / ".next/BUILD_ID",
        WEB / ".next/standalone/server.js",
        RUNS / "ucrt64/bin/g++.exe",
        RUNS / "bin/ffmpeg.exe",
        RUNS / "bin/ffprobe.exe",
        ROOT / "renderer/assets/Inter_700Bold.ttf",
    ]:
        if not file.is_file():
            raise RuntimeError(f"Thiếu {file}. Chạy setup.bat.")
    for program, flag in [
        (packages.MYSQL / "bin/mysqld.exe", "--version"),
        (packages.REDIS / "redis-server.exe", "--version"),
        ("node", "--version"),
        ("ffmpeg", "-version"),
        ("ffprobe", "-version"),
        ("g++", "--version"),
    ]:
        result = sp.run([program, flag], capture_output=True, timeout=30, check=True)
        print(" ", result.stdout.decode("utf8", "replace").splitlines()[0])
    with tempfile.TemporaryDirectory(dir=RUNS) as temp:
        binary = Path(temp) / "cairo_check.exe"
        sp.run(
            ["g++", "-std=c++17", "-x", "c++", "-", "-o", binary, "-lcairo"],
            input=b"#include <cairo/cairo.h>\nint main(){return cairo_version() > 0 ? 0 : 1;}",
            check=True,
            timeout=90,
        )
        sp.run([binary], check=True, timeout=30)
    sp.run([PY, "-c", "import fastapi,sqlalchemy,alembic,redis,celery,pymysql,PIL"], check=True)
    sys.path.insert(0, str(ROOT / "services/studio"))
    from app.config import CLI_PROVIDERS
    from app.domain.rules import Problem
    from app.infra.cli_runner import executable

    provider = config.get("AI_PROVIDER", "fixture")
    for name in CLI_PROVIDERS:
        os.environ["AI_CLI_BIN"] = config.get("AI_CLI_BIN", "") if name == provider else ""
        try:
            print(f"  {name} · {executable(name).name}")
        except Problem:
            print(f"  {name} · chưa cài hoặc không tìm thấy CLI.")
            if name == provider:
                raise RuntimeError(
                    "Hãy cài CLI đang chọn hoặc đổi AI_PROVIDER=fixture trong .env."
                ) from None
    print(f"  AI_PROVIDER={provider} · Chưa kiểm tra đăng nhập hoặc gửi nội dung.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    if os.name != "nt" or sys.version_info[:2] != (3, 12):
        raise SystemExit("Cần Windows x64 và Python 3.12. Chạy setup.bat.")
    os.chdir(ROOT)
    os.environ["PATH"] = packages.runtime_path()
    config = load_config(check)
    database.account(config)
    if not check:
        for directory in (RUNS, ROOT / "data", ROOT / "artifacts"):
            directory.mkdir(exist_ok=True)
        print("[2/6] Tải và kiểm tra Node.js, MySQL, Redis, FFmpeg, GCC và Cairo")
        packages.install()
        print("[3/6] Chuẩn bị MySQL và migration")
        database.initialize(ROOT, packages.MYSQL, config)
        print("[4/6] Cài thư viện và build Next.js")
        build_web()
    print("[5/6] Kiểm tra công cụ, biên dịch C++17/Cairo và dò CLI")
    check_install(config)
    print("[6/6] Sẵn sàng. Chạy start.bat để mở Wildlife Studio.")


if __name__ == "__main__":
    try:
        main()
    except sp.CalledProcessError as exc:
        raise SystemExit(
            f"Lỗi khi chạy {Path(exc.cmd[0]).name} (mã {exc.returncode}). Xem thông báo phía trên."
        ) from None
    except (OSError, RuntimeError, ValueError, sp.TimeoutExpired) as exc:
        raise SystemExit(f"Chưa hoàn tất cài đặt. {exc}") from None
