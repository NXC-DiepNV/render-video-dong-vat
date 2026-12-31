"""Start the installed Windows workspace without Docker. The portable tools live under runs/."""

import argparse
import json
import os
import shutil
import socket
import subprocess as sp
import sys
import time
import urllib.request
from pathlib import Path

import pymysql
import redis

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ops.windows_packages import MYSQL, NODE, REDIS, runtime_path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "runs"
WEB = ROOT / "apps/web"
PY = ROOT / ".venv/Scripts/python.exe"
WEB_PORTS = (3100, 3101)
LOCAL = "127.0.0.1"
CONFIG = dict(
    line.strip().split("=", 1)
    for line in (ROOT / ".env").read_text("utf-8-sig").splitlines()
    if "=" in line and not line.startswith("#")
)


def online(port: int) -> bool:
    try:
        with socket.create_connection((LOCAL, port), 1):
            return True
    except OSError:
        return False


def status(port: int) -> dict:
    with urllib.request.urlopen(f"http://{LOCAL}:{port}/api/v1/health", timeout=8) as res:
        return json.load(res)


def choose_web_port() -> int:
    for port in WEB_PORTS:
        if not online(port):
            return port
    raise SystemExit("Cả hai cổng web 3100 và 3101 đều đang được sử dụng.")


def existing_studio(provider: str) -> bool:
    if not online(8104):
        return False
    for port in WEB_PORTS:
        if not online(port):
            continue
        try:
            running = status(port)
        except (OSError, ValueError):
            continue
        if isinstance(running, dict) and running.get("provider") == provider and "ai_worker" in running:
            print(f"http://{LOCAL}:{port}", provider, running.get("status"))
            return True
    raise SystemExit(
        "Cổng API 8104 đang bận. Nếu Studio đang chạy, chờ dựng xong rồi nhấn Ctrl+C ở cửa sổ cũ."
    )


def wait_for(port: int) -> None:
    for _ in range(120):
        if online(port):
            return
        time.sleep(1)
    raise RuntimeError(f"Không thể mở cổng {port}. Xem nhật ký trong runs/.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Khởi động Wildlife Studio trên Windows")
    parser.add_argument(
        "--provider",
        choices=["fixture", "gemini", "codex", "antigravity", "codex_cli", "antigravity_cli"],
    )
    parser.add_argument("--login", action="store_true", help="Đăng nhập CLI riêng cho Studio rồi thoát")
    parser.add_argument(
        "--check-ai", action="store_true", help="Kiểm tra CLI và đăng nhập, không gửi nội dung"
    )
    parser.add_argument(
        "--external-db",
        action="store_true",
        help="Dùng MySQL và Redis đã chạy sẵn (ví dụ trong Docker) thay vì bản portable trong runs/",
    )
    opts = parser.parse_args()
    provider = opts.provider or CONFIG.get("AI_PROVIDER", "fixture")
    if provider in ("codex", "antigravity"):
        provider += "_cli"
    CONFIG["AI_PROVIDER"] = provider
    if not (opts.login or opts.check_ai) and existing_studio(provider):
        return
    if provider in ("codex_cli", "antigravity_cli"):
        sys.path.insert(0, str(ROOT / "services/studio"))
        os.environ.update(
            {k: v for k, v in CONFIG.items() if k.startswith("AI_") or k.endswith("_MODEL")}
        )
        from app.domain.rules import Problem
        from app.infra.cli_runner import executable, login, windows_cli_home

        try:
            CONFIG["AI_CLI_HOME"] = str(windows_cli_home(ROOT, CONFIG.get("AI_CLI_HOME")))
            os.environ["AI_CLI_HOME"] = CONFIG["AI_CLI_HOME"]
            print(f"{provider} · {executable(provider).name}", flush=True)
            if opts.login:
                raise SystemExit(0 if login(provider, interactive=True) else 1)
            if not login(provider):
                if opts.check_ai:
                    raise SystemExit("Chưa đăng nhập. Chạy lại với --login.")
                print("Đăng nhập CLI cho Wildlife Studio để tiếp tục.", flush=True)
                if not login(provider, interactive=True) or not login(provider):
                    raise SystemExit("Đăng nhập chưa hoàn tất.")
        except Problem as exc:
            raise SystemExit(exc.message) from None
        except PermissionError as exc:
            path = exc.filename or CONFIG.get("AI_CLI_HOME") or BIN / "ai-cli"
            raise SystemExit(
                f"Windows từ chối truy cập {path} (mã {getattr(exc, 'winerror', None) or exc.errno}). "
                "Nếu đây là thư mục hồ sơ, hãy để trống AI_CLI_HOME hoặc chọn thư mục bạn có quyền ghi."
            ) from None
        except (OSError, sp.TimeoutExpired) as exc:
            raise SystemExit(
                f"Không mở được CLI ({type(exc).__name__}). Kiểm tra AI_CLI_BIN và AI_CLI_HOME."
            ) from None
        research = CONFIG.get("AI_CLI_RESEARCH", "curated")
        if research not in ("curated", "gemini", "antigravity_search", "codex_search"):
            raise SystemExit(
                "AI_CLI_RESEARCH phải là curated, gemini, antigravity_search hoặc codex_search."
            )
        if research in ("antigravity_search", "codex_search"):
            search_cli = "antigravity_cli" if research == "antigravity_search" else "codex_cli"
            if search_cli != provider:
                try:
                    print(f"{search_cli} (search) · {executable(search_cli).name}", flush=True)
                    if not login(search_cli):
                        if opts.check_ai:
                            raise SystemExit(
                                f"Chưa đăng nhập {search_cli}. Chạy lại với --provider "
                                f"{search_cli.removesuffix('_cli')} --login."
                            )
                        print(f"Đăng nhập {search_cli} để tra cứu nguồn web.", flush=True)
                        if not login(search_cli, interactive=True) or not login(search_cli):
                            raise SystemExit(f"Đăng nhập {search_cli} chưa hoàn tất.")
                except Problem as exc:
                    raise SystemExit(exc.message) from None
        if research == "gemini" and not all(
            CONFIG.get(k) for k in ("GEMINI_API_KEY", "GEMINI_RESEARCH_MODEL")
        ):
            raise SystemExit("Thiếu GEMINI_API_KEY hoặc GEMINI_RESEARCH_MODEL để nghiên cứu.")
        print(f"Đã đăng nhập · Nguồn {research}", flush=True)
        if opts.check_ai:
            return
    elif opts.login or opts.check_ai:
        raise SystemExit("Dùng --provider codex hoặc --provider antigravity.")
    external_db = bool(opts.external_db)
    mysql_port = int(CONFIG.get("MYSQL_LOCAL_PORT") or "33184")
    redis_port = int(CONFIG.get("REDIS_LOCAL_PORT") or "6394")
    if external_db:
        if online(8104):
            raise SystemExit("Cổng API 8104 đang bận. Dừng tiến trình cũ trước khi chạy lại.")
        if not (online(mysql_port) and online(redis_port)):
            raise SystemExit(
                f"Chưa thấy MySQL ({mysql_port}) hoặc Redis ({redis_port}) trên {LOCAL}. "
                "Chạy: docker compose -f compose.yaml -f ops/compose.db.yaml up -d mysql redis"
            )
    elif any(online(p) for p in (mysql_port, redis_port, 8104)):
        raise SystemExit(
            f"Một dịch vụ vẫn đang chạy. Kiểm tra các cổng {mysql_port}, {redis_port} và 8104."
        )
    required = [PY, BIN / "bin/ffmpeg.exe", BIN / "ucrt64/bin/g++.exe", WEB / ".next/BUILD_ID"]
    if not external_db:
        required.extend([MYSQL / "bin/mysqld.exe", BIN / "mysqldata/mysql.ibd", REDIS / "redis-server.exe"])
    for item in required:
        if not item.exists():
            raise SystemExit("Thiếu thành phần Windows. Hãy chạy setup.bat.")
    os.chdir(ROOT)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GEMINI_", "MYSQL_", "AI_"))}
    env.update(
        PYTHONUTF8="1",
        PYTHONPATH=os.pathsep.join(map(str, [ROOT / "services/studio", ROOT / "renderer", ROOT])),
        PATH=runtime_path(),
        NEXT_TELEMETRY_DISABLED="1",
    )
    db = {
        **env,
        "MYSQL_USER": CONFIG.get("MYSQL_USER", "wildlife"),
        "MYSQL_DATABASE": CONFIG.get("MYSQL_DATABASE", "wildlife"),
        "MYSQL_PASSWORD": CONFIG["MYSQL_PASSWORD"],
        "MYSQL_HOST": LOCAL,
        "MYSQL_PORT": str(mysql_port),
        "CELERY_BROKER_URL": f"redis://{LOCAL}:{redis_port}/0",
        "ARTIFACT_ROOT": str(ROOT / "data"),
    }
    db.update(
        {k: v for k, v in CONFIG.items() if k.startswith(("AI_", "RENDER_")) or k.endswith("_MODEL")}
    )
    sys.path.insert(0, str(ROOT / "services/studio"))
    from app.infra.winjob import WinJob

    children = {}
    groups = {}

    def start(name: str, args: list, settings: dict, cwd: Path = ROOT) -> None:
        with (BIN / ("local-" + name + ".log")).open("ab") as log:
            children[name] = sp.Popen(
                args,
                cwd=cwd,
                env=settings,
                stdout=log,
                stderr=sp.STDOUT,
                creationflags=sp.CREATE_NO_WINDOW,
            )
            if name not in ("mysql", "redis"):
                groups[name] = WinJob(children[name])

    try:
        if not external_db:
            start(
                "mysql",
                [
                    MYSQL / "bin/mysqld.exe",
                    "--no-defaults",
                    f"--basedir={MYSQL}",
                    f"--datadir={BIN / 'mysqldata'}",
                    f"--port={mysql_port}",
                    "--bind-address=127.0.0.1",
                    "--mysqlx=OFF",
                    "--innodb-buffer-pool-size=96M",
                    "--console",
                ],
                env,
            )
            wait_for(mysql_port)
            start(
                "redis",
                [
                    REDIS / "redis-server.exe",
                    "--bind",
                    LOCAL,
                    "--port",
                    str(redis_port),
                    "--protected-mode",
                    "yes",
                ],
                env,
                REDIS,
            )
            wait_for(redis_port)
        sp.run([PY, "-m", "alembic", "upgrade", "head"], env=db, check=True)
        port = choose_web_port()
        site = f"http://{LOCAL}:{port}"
        if port != WEB_PORTS[0]:
            print(f"Cổng 3100 đang bận. Studio Windows dùng {site}.", flush=True)
        db["WEB_ORIGIN"] = site
        start("api", [PY, "-m", "uvicorn", "app.api.main:app", "--host", LOCAL, "--port", "8104"], db)
        start("dispatch", [PY, "-m", "app.workers.dispatch"], db)
        for queue in ("ai", "render"):
            settings = (
                db if queue == "render" else {**db, "GEMINI_API_KEY": CONFIG.get("GEMINI_API_KEY", "")}
            )
            start(
                queue,
                [
                    PY,
                    "-m",
                    "celery",
                    "-A",
                    "app.workers.jobs:celery",
                    "worker",
                    "-P",
                    "solo",
                    "-c",
                    "1",
                    "-Q",
                    queue,
                    "-n",
                    queue + "@localhost",
                    "-l",
                    "INFO",
                    "--without-mingle",
                    "--without-gossip",
                ],
                settings,
            )
        wait_for(8104)
        bundle = WEB / ".next/standalone"
        shutil.copytree(WEB / "public", bundle / "public", dirs_exist_ok=True)
        shutil.copytree(WEB / ".next/static", bundle / ".next/static", dirs_exist_ok=True)
        start(
            "web",
            [
                NODE / "node.exe" if (NODE / "node.exe").is_file() else "node",
                ".next/standalone/server.js",
            ],
            {
                **env,
                "INTERNAL_API_URL": "http://127.0.0.1:8104",
                "WEB_ORIGIN": site,
                "NODE_ENV": "production",
                "HOSTNAME": LOCAL,
                "PORT": str(port),
            },
            WEB,
        )
        wait_for(port)
        if children["web"].poll() is not None or status(port).get("provider") != provider:
            raise SystemExit(
                f"Web tại {site} chưa kết nối đúng worker {provider}. Xem runs/local-web.log."
            )
        print(site, provider, "· Nhấn Ctrl+C khi đã dựng xong để dừng.", flush=True)
        while True:
            for name, child in children.items():
                if child.poll() is not None:
                    raise SystemExit(f"{name} đã dừng. Xem runs/local-{name}.log")
            time.sleep(3)
    except KeyboardInterrupt:
        pass
    finally:
        for name, child in reversed(children.items()):
            if child.poll() is not None:
                continue
            if name == "mysql":
                with pymysql.connect(
                    host=LOCAL, user="root", port=mysql_port, password=CONFIG["MYSQL_ROOT_PASSWORD"]
                ) as conn:
                    conn.cursor().execute("SHUTDOWN")
            elif name == "redis":
                redis.Redis(host=LOCAL, port=redis_port).shutdown()
            else:
                groups[name].close()


if __name__ == "__main__":
    if os.name == "nt":
        for stream in (sys.stdout, sys.stderr):
            if stream is not None and not stream.isatty():
                stream.reconfigure(encoding="utf-8")
    main()
