import os
import signal
import subprocess as sp
import sys
import time
from collections.abc import Callable
from queue import Empty, Queue
from threading import Event, Thread

from app.domain.rules import Problem


def execute(args: list, stop: Event, deadline: float, notify: Callable[[str], None]) -> None:
    if stop.is_set():
        raise Problem("cancelled", "Tác vụ đã dừng.")
    with sp.Popen(
        [sys.executable, "-u", *map(str, args)],
        stdout=sp.PIPE,
        stderr=sp.STDOUT,
        text=True,
        encoding="utf8",
        errors="replace",
        start_new_session=os.name != "nt",
        env={k: v for k, v in os.environ.items() if "PASSWORD" not in k and "API_KEY" not in k},
    ) as child:
        group = None
        if os.name == "nt":
            from app.infra.winjob import WinJob

            group = WinJob(child)
        lines = Queue()

        def pump() -> None:
            for line in child.stdout:
                lines.put(line.strip())
            lines.put(None)

        Thread(target=pump, daemon=True).start()
        try:
            scene = None
            while True:
                if stop.is_set():
                    raise Problem("cancelled", "Tác vụ đã dừng.")
                if time.monotonic() > deadline:
                    raise Problem("timeout", "Quá thời gian dựng. Kiểm tra tài nguyên CPU.", 503)
                try:
                    line = lines.get(timeout=0.25)
                except Empty:
                    continue
                if line is None:
                    break
                if line.startswith("Drawing failed at "):
                    scene = line[-2:]
                notify(line)
            if child.wait() != 0:
                raise Problem(
                    "render_error",
                    "Không dựng hoặc xác minh được tệp. Kiểm tra FFmpeg, Cairo, phông chữ và đĩa.",
                    503,
                    scene_id=scene,
                )
        finally:
            if group is not None:
                group.close()
            elif child.poll() is None:
                if os.name != "nt":
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=3)
                    except sp.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
