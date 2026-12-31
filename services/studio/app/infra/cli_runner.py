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

from app.config import CLI_PROVIDERS, CLI_RESEARCH, CLI_RESEARCH_MODES, MODELS
from app.domain.rules import Problem


def windows_cli_home(root: Path, configured: str | None) -> Path:
    """Use the process login, since a sandbox can inherit the desktop USERNAME."""
    if configured and configured.strip():
        path = Path(configured.strip())
        return (root / path).resolve()
    account = os.getlogin().casefold().encode("utf8")
    profile = hashlib.sha256(account).hexdigest()[:20]
    return root / "runs" / "ai-cli" / f"user-{profile}"


def _codex_npm_candidates(base: Path) -> list[Path]:
    modules = base / "node_modules/@openai"
    if not modules.is_dir():
        return []
    found: list[Path] = []
    for root in (modules / "codex/node_modules/@openai", modules):
        if root.is_dir():
            found.extend(root.glob("codex-win32-*/vendor/*/bin/codex.exe"))
    return found


def executable(name: str) -> Path:
    binary = CLI_PROVIDERS[name]
    override = os.getenv("AI_CLI_BIN", "")
    paths: list[Path] = []
    if override:
        paths.append(Path(override))
    elif os.getenv("AI_CLI_DIR"):
        paths.append(Path(os.environ["AI_CLI_DIR"]) / binary)
    else:
        if os.name == "nt" and name == "antigravity_cli" and os.getenv("LOCALAPPDATA"):
            paths.append(Path(os.environ["LOCALAPPDATA"]) / "agy/bin/agy.exe")
        if os.name == "nt" and name == "codex_cli":
            roots: list[Path] = []
            if os.getenv("APPDATA"):
                roots.append(Path(os.environ["APPDATA"]) / "npm")
            if os.getenv("LOCALAPPDATA"):
                local = Path(os.environ["LOCALAPPDATA"])
                roots.append(local / "npm")
                paths.append(local / "OpenAI/Codex/codex.exe")
                paths.append(local / "Programs/OpenAI/Codex/codex.exe")
            for shim in (
                shutil.which(binary),
                shutil.which(binary + ".cmd"),
                shutil.which(binary + ".exe"),
            ):
                if not shim:
                    continue
                shim_path = Path(shim)
                paths.append(shim_path)
                if shim_path.parent not in roots:
                    roots.append(shim_path.parent)
            for root in roots:
                paths.extend(_codex_npm_candidates(root))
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
    if CLI_RESEARCH not in CLI_RESEARCH_MODES or (
        CLI_RESEARCH == "gemini" and not (os.getenv("GEMINI_API_KEY") and MODELS[0])
    ):
        return False
    try:
        if not login(name):
            return False
        if CLI_RESEARCH in ("antigravity_search", "codex_search"):
            search_cli = "antigravity_cli" if CLI_RESEARCH == "antigravity_search" else "codex_cli"
            if search_cli != name and not login(search_cli):
                return False
        return True
    except (OSError, Problem, sp.TimeoutExpired, RuntimeError):
        return False


def _record_source(
    collected: list[dict[str, str]], seen: set[str], url: str, title: str = "", summary: str = ""
) -> None:
    from urllib.parse import urlsplit

    from app.infra.gemini import valid_source

    url = url.strip().rstrip(").,;\"'")
    if not url or len(url) > 4096 or not valid_source(url):
        return
    host = urlsplit(url).hostname or url
    title = " ".join(title.split())[:200]
    if title.casefold() in {"untitled", "no title"}:
        title = ""
    if url in seen:
        record = next(row for row in collected if row["url"] == url)
        if title and record["title"] == host:
            record["title"] = title
    else:
        if len(collected) >= 48:
            return
        seen.add(url)
        record = dict(url=url, title=title or host, summary="", passages="")
        collected.append(record)
    # Keep distinct tool excerpts for later matching; a URL is not a passage.
    snippet = " ".join(summary.split())[:8192]
    if len(snippet) < 10 or re.search(r"[{}\\<>]", snippet) or snippet in (title, url, host):
        return
    current = record["passages"]
    if snippet not in current.splitlines() and len(current) + len(snippet) <= 32768:
        record["passages"] = current + "\n" + snippet if current else snippet
    if len(snippet) > len(record["summary"]):
        record["summary"] = snippet[:600]


def _extract_web_sources(payload: object, collected: list[dict[str, str]], seen: set[str]) -> None:
    """Harvest validated public HTTPS URLs and excerpts from CLI tool events."""
    if isinstance(payload, dict):
        url = ""
        for key in ("url", "uri", "link", "href"):
            val = payload.get(key)
            if isinstance(val, str) and val.startswith("https://"):
                url = val.strip()
                break
        if url:
            title = next(
                (
                    v
                    for k in ("title", "name", "domain")
                    if isinstance((v := payload.get(k)), str) and v.strip()
                ),
                "",
            )
            _record_source(collected, seen, url, title)
            for key in ("snippet", "summary", "description", "text", "content", "output"):
                excerpt = payload.get(key)
                if isinstance(excerpt, str):
                    _record_source(collected, seen, url, title, excerpt)
        for key, val in payload.items():
            if isinstance(val, str) and key in (
                "output",
                "result",
                "content",
                "text",
                "summary",
                "snippet",
            ):
                if url:
                    # Do not attribute this page's text to outbound links.
                    continue
                # Text with multiple links cannot prove which URL supports a claim.
                snippet = val if val.count("https://") == 1 else ""
                for m in re.finditer(r"\[([^\]]{1,160})\]\((https://[^\s)]+)\)", val):
                    _record_source(collected, seen, m.group(2), m.group(1), snippet)
                for m in re.finditer(r"https://[^\s<>\"')\]\\]+", val):
                    _record_source(collected, seen, m.group(0), "", snippet)
            else:
                _extract_web_sources(val, collected, seen)
    elif isinstance(payload, list):
        for item in payload:
            _extract_web_sources(item, collected, seen)


def command(name: str, message: str, search: bool = False) -> tuple[list[str], bytes]:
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
                "--web-search",
                "live" if search else "disabled",
            ]
        )
        for feature in (
            "shell_tool",
            "unified_exec",
            "hooks",
            "apps",
            "multi_agent",
            "goals",
            "view_image",
            "image_generation",
        ):
            args.extend(["--disable", feature])
    else:
        settings = '{"agentMode":""}' if search else '{"toolPermission":"strict","agentMode":""}'
        args.extend(
            [
                "--no-server",
                "--sandbox",
                "--disable-slash-commands",
                "--settings",
                settings,
                "--input-format",
                "stream-json",
                "--output-format",
                "stream-json",
            ]
        )
        if search:
            from app.infra.cli_research import SearchReport

            args.extend(["--json-schema", json.dumps(SearchReport.model_json_schema())])
        message = json.dumps({"event": "user", "message": {"content": message}}, ensure_ascii=False)
    if model:
        args.extend(["--model", model])
    if name == "codex_cli":
        args.append("-")
    return args, (message + "\n").encode("utf8")


def _event_label(value: object) -> str:
    """Keep short protocol identifiers only. Never copy arguments or output to errors."""
    if isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9_.-]{0,47}", value):
        return value
    return "unknown"


def _parse_response(
    name: str, raw: bytes, search: bool = False, *, review: bool = False
) -> tuple[str, int, dict[str, dict[str, str]]]:
    """Read final answer, usage, and (only when search=True) validated URLs from tool events."""
    try:
        result = None
        usage = None
        found: list[dict[str, str]] = []
        seen: set[str] = set()
        search_tools_done = 0
        codex_exec_seen = False
        response_step = None
        fragments: list[str] = []
        for line in raw.decode("utf-8-sig").strip().split("\n"):
            if not line.strip():
                continue
            event = json.loads(line)
            if name == "codex_cli":
                kind = event["type"]
                if kind in ("turn.failed", "error"):
                    raise Problem(
                        "ai_response", "Codex báo lỗi khi xử lý yêu cầu.", 503, reason="turn_failed"
                    )
                if kind == "item.completed":
                    item = event["item"]
                    item_type = item["type"]
                    if item_type == "error" and item.get("severity") == "warning":
                        # Codex 0.180 can report nonfatal warnings before turn.started.
                        continue
                    if item_type == "agent_message":
                        if item.get("phase") != "commentary":
                            result = item["text"]
                    elif item_type in ("reasoning", "todo_list"):
                        continue
                    elif search and item_type == "tool_call" and item.get("tool") == "tool_search":
                        # Codex 0.180 emits tool discovery separately from web results.
                        # It supplies no evidence, even if its payload contains URLs.
                        continue
                    elif (
                        search
                        and item_type == "tool_call"
                        and item.get("tool") == "exec"
                        and item.keys() <= {"id", "type", "tool"}
                    ):
                        # In code_mode_only this is a notification, not a shell command
                        # or evidence. Require a separate web_search URL below.
                        codex_exec_seen = True
                    elif search and item_type == "web_search":
                        if review:
                            action = item.get("action")
                            if isinstance(action, dict) and action.get("type") in (
                                "open_page",
                                "find_in_page",
                            ):
                                url = action.get("url")
                                if isinstance(url, str):
                                    _record_source(found, seen, url)
                        else:
                            _extract_web_sources(item, found, seen)
                    else:
                        if item_type == "error":
                            raise Problem(
                                "ai_response", "Codex báo lỗi trong tác vụ.", 503, reason="item_error"
                            )
                        label = _event_label(item_type)
                        details = {"reason": "unexpected_item", "item_type": label}
                        if item_type in ("tool_call", "mcp_tool_call", "dynamic_tool_call"):
                            details["tool"] = _event_label(item.get("tool"))
                            label += " / " + details["tool"]
                        raise Problem(
                            "ai_response",
                            f"Codex trả về tác vụ ngoài phạm vi cho phép ({label}).",
                            503,
                            **details,
                        )
                if kind == "turn.completed":
                    usage = event["usage"]
            else:
                ev = event.get("event")
                if ev == "error":
                    raise ValueError
                if ev in ("tool_call", "tool_use", "tool_result"):
                    if not search:
                        raise ValueError
                    if (
                        ev == "tool_result"
                        and "search" in str(event.get("tool_name", event.get("name", ""))).lower()
                    ):
                        search_tools_done += 1
                        _extract_web_sources(event, found, seen)
                elif search and ev == "step_update":
                    step = event.get("step_update")
                    if not isinstance(step, dict):
                        raise ValueError
                    if step.get("step_type") == "agent_response":
                        if step.get("step_index") != response_step:
                            response_step = step.get("step_index")
                            fragments.clear()
                        delta = step.get("text_delta")
                        if isinstance(delta, str):
                            fragments.append(delta)
                    if (
                        step.get("step_type") == "tool"
                        and step.get("state") == "DONE"
                        and "search" in str(step.get("tool_name", "")).lower()
                    ):
                        search_tools_done += 1
                        fragments.clear()
                        _extract_web_sources(step.get("tool_info", {}), found, seen)
                if ev == "result":
                    data = event["result"]
                    if result is not None or data["status"] != "SUCCESS":
                        raise ValueError
                    usage = data["usage"]
                    result = data["response"] if not search else data.get("response", "")
                    if search:
                        if isinstance(result, dict):
                            result = json.dumps(result, ensure_ascii=False)
                        if not isinstance(result, str):
                            raise ValueError
                        streamed = "".join(fragments).strip()
                        if not result.strip().startswith("{") and streamed.startswith("{"):
                            try:
                                candidate = json.loads(streamed)
                            except ValueError:
                                candidate = None
                            if isinstance(candidate, dict) and "status" in candidate:
                                result = streamed
                        if not result.strip() and streamed:
                            result = streamed
        if name == "codex_cli" and (not isinstance(result, str) or not result.strip()):
            raise Problem(
                "ai_response", "Codex chưa trả câu trả lời cuối.", 503, reason="missing_answer"
            )
        if isinstance(result, str) and isinstance(usage, dict):
            count = usage.get("total_tokens")
            if count is None:
                count = usage["input_tokens"] + usage["output_tokens"]
            if type(count) is int and count >= 0:
                if codex_exec_seen and not found:
                    raise Problem(
                        "needs_sources",
                        "Codex đã gọi công cụ nhưng chưa trả URL từ bước tra cứu web để đối chiếu.",
                        reason="missing_web_url",
                    )
                sources = {f"S{i}": src for i, src in enumerate(found, 1)}
                if search and not sources and search_tools_done > 0:
                    sources["__tool_verified__"] = {
                        "url": "",
                        "title": "",
                        "summary": str(search_tools_done),
                    }
                return result, count, sources
    except (UnicodeError, ValueError, KeyError, TypeError, RecursionError):
        pass
    raise Problem("ai_response", "CLI trả dữ liệu không đúng định dạng. Kiểm tra phiên bản CLI.", 503)


def response(name: str, raw: bytes) -> tuple[str, int]:
    """Read only the final answer and run usage, never persist the event stream."""
    text, count, _ = _parse_response(name, raw, search=False)
    return text, count


def _run_cli(
    name: str, message: str, deadline: float, stop: Event, search: bool = False, *, review: bool = False
) -> tuple[str, int, dict[str, dict[str, str]]]:
    args, data = command(name, message, search=search)
    if len(data) > 500_000:
        raise Problem("ai_budget", "Đầu vào CLI quá dài.", 429)
    try:
        with (
            tempfile.TemporaryDirectory(prefix="wildlife-story-") as cwd,
            tempfile.TemporaryFile() as payload,
            tempfile.TemporaryFile() as output,
            tempfile.TemporaryFile() as err_output,
        ):
            if search and name == "codex_cli":
                from app.infra.cli_research import CodexSearchReport, SourceReview

                schema = Path(cwd) / "output.schema.json"
                model = SourceReview if review else CodexSearchReport
                schema.write_text(json.dumps(model.model_json_schema()), encoding="utf8")
                args[-1:-1] = ["--output-schema", str(schema)]
            payload.write(data)
            payload.seek(0)
            with sp.Popen(
                args,
                shell=False,
                cwd=cwd,
                env=environment(name),
                stdin=payload,
                stdout=output,
                stderr=err_output,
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
                        err_output.seek(0)
                        detail = " ".join(err_output.read(4096).decode("utf8", "replace").split())[:300]
                        msg = (
                            f"{CLI_PROVIDERS[name]} dừng với mã {child.returncode}."
                            + (f" Chi tiết: {detail}" if detail else "")
                            + " Kiểm tra đăng nhập, model, phiên bản và hạn mức CLI."
                        )
                        raise Problem("ai_cli_failed", msg, 503)
                    output.seek(0)
                    raw = output.read(2_000_001)
                    if len(raw) > 2_000_000:
                        raise Problem("ai_response", "Phản hồi CLI quá dài.", 503)
                    return _parse_response(name, raw, search=search, review=review)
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


def invoke(name: str, message: str, deadline: float, stop: Event) -> tuple[str, int]:
    text, count, _ = _run_cli(name, message, deadline, stop, search=False)
    return text, count


def invoke_source_review(
    message: str, deadline: float, stop: Event
) -> tuple[str, int, dict[str, dict[str, str]]]:
    return _run_cli("codex_cli", message, deadline, stop, search=True, review=True)


def invoke_search(
    name: str, message: str, deadline: float, stop: Event
) -> tuple[str, int, dict[str, dict[str, str]]]:
    return _run_cli(name, message, deadline, stop, search=True)


if __name__ == "__main__":
    from app.config import PROVIDER

    if PROVIDER not in CLI_PROVIDERS:
        raise SystemExit("Chọn AI_PROVIDER=codex_cli hoặc antigravity_cli trước khi đăng nhập.")
    try:
        raise SystemExit(0 if login(PROVIDER, interactive=True) else 1)
    except Problem as exc:
        raise SystemExit(exc.message) from None
