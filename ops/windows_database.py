"""Initialize only a fresh private MySQL data directory, then publish it on success."""

import os
import re
import socket
import subprocess as sp
import tempfile
import time
from pathlib import Path

import pymysql
from pymysql.converters import escape_string


def account(config: dict[str, str]) -> tuple[str, str]:
    user = config.get("MYSQL_USER", "wildlife")
    schema = config.get("MYSQL_DATABASE", "wildlife")
    if (
        not all(re.fullmatch(r"[a-zA-Z0-9_]{1,32}", value) for value in (user, schema))
        or user.lower() == "root"
    ):
        raise ValueError("Kiểm tra MYSQL_USER và MYSQL_DATABASE trong .env.")
    if not config.get("MYSQL_PASSWORD") or not config.get("MYSQL_ROOT_PASSWORD"):
        raise ValueError("Thiếu mật khẩu MySQL trong .env. Giữ nguyên tệp và kiểm tra cấu hình.")
    return user, schema


def bootstrap_sql(config: dict[str, str]) -> str:
    user, schema = account(config)
    root = escape_string(config["MYSQL_ROOT_PASSWORD"])
    password = escape_string(config["MYSQL_PASSWORD"])
    return (
        f"ALTER USER 'root'@'localhost' IDENTIFIED BY '{root}';\n"
        f"CREATE DATABASE `{schema}` CHARACTER SET utf8mb4;\n"
        f"CREATE USER '{user}'@'127.0.0.1' IDENTIFIED BY '{password}';\n"
        f"GRANT ALL ON `{schema}`.* TO '{user}'@'127.0.0.1';\n"
    )


def initialize(root: Path, mysql: Path, config: dict[str, str]) -> None:
    user, schema = account(config)
    runs = root / "runs"
    final = runs / "mysqldata"
    if (final / "mysql.ibd").is_file():
        print("  Giữ cơ sở dữ liệu hiện có. Khi khởi động, Studio kiểm tra migration.")
        return
    if final.exists():
        raise RuntimeError("runs/mysqldata đã tồn tại nhưng thiếu mysql.ibd. Giữ nguyên để kiểm tra.")
    with tempfile.TemporaryDirectory(dir=runs, prefix="init-") as temp:
        stage = Path(temp)
        db = stage / "db"
        sql = stage / "init.sql"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        args = [
            mysql / "bin/mysqld.exe",
            "--no-defaults",
            f"--basedir={mysql}",
            f"--datadir={db}",
            "--bind-address=127.0.0.1",
            f"--port={port}",
            "--mysqlx=OFF",
            "--innodb-buffer-pool-size=96M",
            "--console",
        ]
        sp.run([*args, "--initialize-insecure"], cwd=stage, check=True, timeout=300)
        sql.write_text(bootstrap_sql(config), encoding="utf8", newline="\n")
        child = sp.Popen([*args, f"--init-file={sql}"], cwd=stage, stderr=sp.DEVNULL, stdout=sp.DEVNULL)
        conn = None
        try:
            deadline = time.monotonic() + 180
            while child.poll() is None and time.monotonic() < deadline:
                try:
                    conn = pymysql.connect(
                        host="127.0.0.1",
                        port=port,
                        user="root",
                        password=config["MYSQL_ROOT_PASSWORD"],
                        connect_timeout=3,
                    )
                    break
                except pymysql.OperationalError:
                    time.sleep(1)
            if not conn:
                raise RuntimeError(
                    "MySQL tạm không sẵn sàng. Kiểm tra phiên bản và mật khẩu trong .env."
                )
            sql.unlink()
            with conn.cursor() as cursor:
                cursor.execute("SELECT @@datadir")
                if not Path(cursor.fetchone()[0]).samefile(db):
                    conn.close()
                    conn = None
                    raise RuntimeError("MySQL trên cổng tạm không thuộc lần cài này.")
            env = dict(
                os.environ,
                MYSQL_USER=user,
                MYSQL_DATABASE=schema,
                MYSQL_PASSWORD=config["MYSQL_PASSWORD"],
                MYSQL_HOST="127.0.0.1",
                MYSQL_PORT=str(port),
                PYTHONPATH=os.pathsep.join(
                    [str(root / "services/studio"), str(root / "renderer"), str(root)]
                ),
            )
            sp.run(
                [root / ".venv/Scripts/python.exe", "-m", "alembic", "upgrade", "head"],
                cwd=root,
                env=env,
                check=True,
                timeout=120,
            )
            with conn.cursor() as cursor:
                cursor.execute(f"SELECT COUNT(*) FROM `{schema}`.projects")
                if cursor.fetchone()[0] != 1:
                    raise RuntimeError("Không tạo được dự án mặc định.")
        finally:
            try:
                if conn:
                    with conn:
                        conn.cursor().execute("SHUTDOWN")
            finally:
                if not conn and child.poll() is None:
                    child.terminate()
                child.wait(timeout=90)
        if child.returncode:
            raise RuntimeError("MySQL tạm dừng bất thường, chưa công bố dữ liệu.")
        db.rename(final)
