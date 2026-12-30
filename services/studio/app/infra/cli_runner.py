"""Worker-only subprocess boundary. Only a trusted native binary receives stdin."""

import hashlib
import json
import os
import re
import shutil
import signal
import subprocess as sp
import tempfile
import time
from pathlib import Path
from threading import Event

from app.config import CLI_PROVIDERS, CLI_RESEARCH, MODELS
from app.domain.rules import Problem


def windows_cli_home(root: Path, configured: str | None) -> Path:
    """Use the process login, since a sandbox can inherit the desktop USERNAME."""
    if configured and configured.strip():
        path = Path(configured.strip())
        return (root / path).resolve()
    account = os.getlogin().casefold().encode("utf8")
    profile = hashlib.sha256(account).hexdigest()[:20]
    return root / "runs" / "ai-cli" / f"user-{profile}"


def executable(name: str) -> Path:
    binary = CLI_PROVIDERS[name]
    override = os.getenv("AI_CLI_BIN", "")
    paths = []
    if override:
        paths.append(Path(override))
    elif os.getenv("AI_CLI_DIR"):
        paths.append(Path(os.environ["AI_CLI_DIR"]) / binary)
    else:
        if os.name == "nt" and name == "antigravity_cli" and os.getenv("LOCALAPPDATA"):
            paths.append(Path(os.environ["LOCALAPPDATA"]) / "agy/bin/agy.exe")
        if os.name == "nt" and name == "codex_cli" and os.getenv("APPDATA"):
            npm = Path(os.environ["APPDATA"]) / "npm/node_modules/@openai/codex"
            paths.extend(npm.glob("node_modules/@openai/codex-win32-*/vendor/*/bin/codex.exe"))
        if found := shutil.which(binary + (".exe" if os.name == "nt" else "")):
            paths.append(Path(found))
    for path in paths:
        if not path.is_absolute() or not path.is_file() or not os.access(path, os.X_OK):
            continue
        if os.name == "nt" and (path.suffix.lower() != ".exe" or ".vscode" in str(path).lower()):
            continue
        return path.resolve()
    raise Problem(
        "provider_unconfigured",
        f"Không tìm thấy {binary}. Cài CLI hoặc đặt AI_CLI_BIN là đường dẫn tuyệt đối tới chương trình.",
        503,
    )


def environment(name: str) -> dict[str, str]:
    allowed = (
        "PATH",
        "SYSTEMROOT",
        "WINDIR",
        "PATHEXT",
        "COMSPEC",
        "TEMP",
        "TMP",
        "TMPDIR",
        "LANG",
        "LC_ALL",
        "SYSTEMDRIVE",
        "PROGRAMFILES",
        "PROGRAMFILES(X86)",
        "PROGRAMDATA",
    )
    env = {k: os.environ[k] for k in allowed if k in os.environ}
    base = Path(os.getenv("AI_CLI_HOME") or (Path.home() / ".wildlife-studio"))
    home = base.resolve() / name
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    env.update(HOME=str(home), USERPROFILE=str(home), NO_COLOR="1")
    if os.name == "nt":
        for key, part in (("APPDATA", "Roaming"), ("LOCALAPPDATA", "Local")):
            folder = home / "AppData" / part
            folder.mkdir(parents=True, exist_ok=True)
            env[key] = str(folder)
    if name == "codex_cli":
        env["CODEX_HOME"] = str(home)
    return env


def login(name: str, interactive: bool = False) -> bool:
    args = [executable(name), "login"]
    if interactive and os.name != "nt":
        args.append("--device-auth" if name == "codex_cli" else "--no-browser")
    if not interactive:
        args.append("status" if name == "codex_cli" else "--status")
    with tempfile.TemporaryDirectory(prefix="wildlife-auth-") as cwd:
        stream = None if interactive else sp.DEVNULL
        return (
            sp.run(
                args,
                cwd=cwd,
                env=environment(name),
                stdin=stream,
                stdout=stream,
                stderr=stream,
                timeout=None if interactive else 8,
            ).returncode
            == 0
        )


def configured_cli(name: str) -> bool:
    if CLI_RESEARCH not in ("gemini", "curated") or (
        CLI_RESEARCH == "gemini" and not (os.getenv("GEMINI_API_KEY") and MODELS[0])
    ):
        return False
    try:
        return login(name)
    except (OSError, Problem, sp.TimeoutExpired, RuntimeError):
        return False


def command(name: str, message: str) -> tuple[list[str], bytes]:
    args = [str(executable(name))]
    model = os.getenv("AI_CLI_MODEL", "").strip()
    if model and (model.startswith("-") or len(model) > 128 or re.search(r"[\x00-\x1f]", model)):
        raise Problem("provider_unconfigured", "Kiểm tra AI_CLI_MODEL.", 503)
    if name == "codex_cli":
        args.extend(
            [
                "exec",
                "--json",
                "--ignore-user-config",
                "--skip-git-repo-check",
                "--ephemeral",
                "--sandbox",
                "read-only",
                "--color",
                "never",
                "-c",
                'web_search="disabled"',
            ]
        )
        for feature in ("shell_tool", "unified_exec", "hooks", "apps", "multi_agent"):
            args.extend(["--disable", feature])
    else:
        args.extend(
            [
                "--no-server",
                "--sandbox",
                "--disable-slash-commands",
                "--settings",
                '{"toolPermission":"strict","agentMode":""}',
                "--input-format",
                "stream-json",
                "--output-format",
                "stream-json",
            ]
        )
        message = json.dumps({"event": "user", "message": {"content": message}}, ensure_ascii=False)
    if model:
        args.extend(["--model", model])
    if name == "codex_cli":
        args.append("-")
    return args, (message + "\n").encode("utf8")


def response(name: str, raw: bytes) -> tuple[str, int]:
    """Read only the final answer and run usage, never persist the event stream."""
    try:
        result = None
        usage = None
        for line in raw.decode("utf8").strip().split("\n"):
            if not line.strip():
                continue
            event = json.loads(line)
            if name == "codex_cli":
                if event["type"] == "turn.failed":
                    raise ValueError
                if event["type"] == "item.completed":
                    item = event["item"]
                    if item["type"] == "agent_message":
                        result = item["text"]
                    elif item["type"] != "reasoning":
                        raise ValueError
                if event["type"] == "turn.completed":
                    usage = event["usage"]
            else:
                if event["event"] in ("error", "tool_call", "tool_use"):
                    raise ValueError
                if event["event"] == "result":
                    data = event["result"]
                    if result is not None or data["status"] != "SUCCESS":
                        raise ValueError
                    usage = data["usage"]
                    result = data["response"]
        if isinstance(result, str) and isinstance(usage, dict):
            count = usage.get("total_tokens")
            if count is None:
                count = usage["input_tokens"] + usage["output_tokens"]
            if type(count) is int and count >= 0:
                return result, count
    except (UnicodeError, ValueError, KeyError, TypeError, RecursionError):
        pass
    raise Problem("ai_response", "CLI trả dữ liệu không đúng định dạng. Kiểm tra phiên bản CLI.", 503)


def invoke(name: str, message: str, deadline: float, stop: Event) -> tuple[str, int]:
    args, data = command(name, message)
    if len(data) > 500_000:
        raise Problem("ai_budget", "Đầu vào CLI quá dài.", 429)
    try:
        with (
            tempfile.TemporaryDirectory(prefix="wildlife-story-") as cwd,
            tempfile.TemporaryFile() as payload,
            tempfile.TemporaryFile() as output,
        ):
            payload.write(data)
            payload.seek(0)
            with sp.Popen(
                args,
                shell=False,
                cwd=cwd,
                env=environment(name),
                stdin=payload,
                stdout=output,
                stderr=sp.DEVNULL,
                start_new_session=os.name != "nt",
                creationflags=sp.CREATE_NO_WINDOW if os.name == "nt" else 0,
            ) as child:
                group = None
                if os.name == "nt":
                    from app.infra.winjob import WinJob

                    try:
                        group = WinJob(child)
                    except OSError:
                        if child.poll() != 0:
                            raise
                try:
                    while True:
                        if stop.is_set():
                            raise Problem("cancelled", "Đã hủy viết kịch bản.")
                        if time.monotonic() >= deadline:
                            raise Problem("ai_budget", "Hết thời gian viết. Kiểm tra AI_TIMEOUT_S.", 429)
                        if os.fstat(output.fileno()).st_size > 2_000_000:
                            raise Problem("ai_response", "Phản hồi CLI quá dài.", 503)
                        if child.poll() is not None:
                            break
                        stop.wait(0.2)
                    if child.returncode:
                        raise Problem(
                            "ai_cli_failed",
                            f"{CLI_PROVIDERS[name]} dừng với mã {child.returncode}. Kiểm tra đăng nhập, model, phiên bản và hạn mức CLI.",
                            503,
                        )
                    output.seek(0)
                    raw = output.read(2_000_001)
                    if len(raw) > 2_000_000:
                        raise Problem("ai_response", "Phản hồi CLI quá dài.", 503)
                    return response(name, raw)
                finally:
                    if group:
                        group.close()
                    elif child.poll() is None:
                        try:
                            os.killpg(child.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
    except OSError as exc:
        raise Problem(
            "provider_unconfigured",
            f"Không thể chạy CLI (OS {getattr(exc, 'winerror', exc.errno)}). Kiểm tra quyền và thư mục đăng nhập.",
            503,
        ) from None


if __name__ == "__main__":
    from app.config import PROVIDER

    if PROVIDER not in CLI_PROVIDERS:
        raise SystemExit("Chọn AI_PROVIDER=codex_cli hoặc antigravity_cli trước khi đăng nhập.")
    try:
        raise SystemExit(0 if login(PROVIDER, interactive=True) else 1)
    except Problem as exc:
        raise SystemExit(exc.message) from None
