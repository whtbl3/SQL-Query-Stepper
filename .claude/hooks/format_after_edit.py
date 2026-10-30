#!/usr/bin/env python3
"""PostToolUse hook: format and lint ONLY the file Claude just edited.

Fast and file-scoped on purpose; the full test suite belongs in `make check`.
Exit 2 when lint errors remain, so Claude sees stderr and fixes them right away.
Tools that are not installed are skipped silently.
Backend: ruff from backend/.venv. Frontend: biome from frontend/node_modules.
"""

import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()


def run(cmd: list[str], cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=cwd, env=env)


def node_env() -> dict | None:
    """Env with node on PATH, or None if node can't be found (nvm isn't loaded in hooks)."""
    if shutil.which("node"):
        return dict(os.environ)
    nvm_bins = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/v20*/bin")))
    if not nvm_bins:
        return None
    return {**os.environ, "PATH": nvm_bins[-1] + os.pathsep + os.environ.get("PATH", "")}


def handle_python(path: str) -> str | None:
    venv_ruff = ROOT / "backend/.venv/bin/ruff"
    ruff = str(venv_ruff) if venv_ruff.exists() else shutil.which("ruff")
    if not ruff:
        return None
    run([ruff, "format", path])
    result = run([ruff, "check", "--fix", path])
    return None if result.returncode == 0 else result.stdout + result.stderr


def handle_ts(path: str) -> str | None:
    frontend = ROOT / "frontend"
    biome = frontend / "node_modules/.bin/biome"
    env = node_env()
    if not biome.exists() or env is None:
        return None
    result = run([str(biome), "check", "--write", path], cwd=frontend, env=env)
    return None if result.returncode == 0 else result.stdout + result.stderr


HANDLERS = {
    ".py": handle_python,
    ".js": handle_ts,
    ".jsx": handle_ts,
    ".ts": handle_ts,
    ".tsx": handle_ts,
}


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    path = (data.get("tool_input") or {}).get("file_path") or ""
    handler = HANDLERS.get(Path(path).suffix)
    if not path or handler is None or not Path(path).exists():
        return 0
    try:
        errors = handler(str(Path(path).resolve()))
    except (subprocess.TimeoutExpired, OSError):
        return 0
    if errors:
        print(f"Lint errors remain in {path}; fix them now:\n{errors}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
