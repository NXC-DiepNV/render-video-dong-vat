"""Run from the root after uv sync and npm ci --prefix apps/web."""

import shutil
import subprocess
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    for module, args in (
        ("ruff", ["check", "services", "ops/check_fast.py", "ops/check_fhd.py"]),
        ("pytest", ["-q"]),
    ):
        subprocess.run([sys.executable, "-m", module, *args], cwd=root, check=True)
    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("npm is required")
    for target in ("generate", "typecheck", "lint", "test"):
        subprocess.run([npm, "run", target], cwd=root / "apps/web", check=True)


if __name__ == "__main__":
    main()
