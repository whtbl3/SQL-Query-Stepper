"""Runs a learner's Python program for grading (spec 061), isolated from the server.

The program runs under bubblewrap (bwrap): its own user, PID, network, IPC and mount
namespaces, no network, a read-only /usr and Python install, an empty /tmp, a cleared
environment and every capability dropped. Resource limits (CPU seconds, address space, file
size, open files, processes) are set before bwrap starts and are inherited by the program;
a wall-clock timeout kills the whole sandbox. Output goes to files capped by RLIMIT_FSIZE.

CHALKLINE_PYTHON_SANDBOX chooses how:
  bwrap   (default) bubblewrap is required; without it grading is unavailable.
  rlimit  resource limits only, NO filesystem or network isolation. Tests and local
          development only, never a server others can reach.
CHALKLINE_PYTHON_BIN names the CPython 3.12 interpreter (default: python3.12 on PATH).
"""

import contextlib
import functools
import os
import resource
import shutil
import signal
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

WALL_SECONDS = 5.0
CPU_SECONDS = 3
MEMORY_BYTES = 512 * 1024 * 1024
OUTPUT_BYTES = 64 * 1024
TMP_BYTES = 16 * 1024 * 1024
EXTRA_PROCESSES = 32


class SandboxUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class RunResult:
    # ok: exited 0. error: exited non-zero (an exception). timeout, output_limit, memory.
    status: str
    stdout: str
    stderr: str
    exit_code: int | None


def mode() -> str:
    value = os.getenv("CHALKLINE_PYTHON_SANDBOX", "bwrap")
    if value not in {"bwrap", "rlimit"}:
        raise SandboxUnavailable(f"Unknown CHALKLINE_PYTHON_SANDBOX: {value}")
    return value


@functools.cache
def interpreter() -> tuple[str, str]:
    """The interpreter's path and the install folder bwrap must show it (sys.base_prefix)."""
    binary = os.getenv("CHALKLINE_PYTHON_BIN") or shutil.which("python3.12")
    if not binary:
        raise SandboxUnavailable("CPython 3.12 is not installed")
    probe = subprocess.run(
        [
            binary,
            "-I",
            "-c",
            "import sys; print(sys.version_info[:2] == (3, 12)); print(sys.base_prefix)",
        ],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    lines = probe.stdout.split("\n")
    if probe.returncode != 0 or lines[0] != "True":
        raise SandboxUnavailable(f"{binary} is not CPython 3.12")
    return str(Path(binary).resolve()), lines[1]


@functools.cache
def bwrap() -> tuple[str, bool]:
    """bwrap's path and whether it can size a tmpfs (--size, bubblewrap 0.8+)."""
    path = shutil.which("bwrap")
    if not path:
        raise SandboxUnavailable("bubblewrap (bwrap) is not installed")
    usage = subprocess.run([path, "--help"], capture_output=True, text=True, check=False)
    return path, "--size" in usage.stdout


def _processes_of_user() -> int:
    """The tasks this user runs now. RLIMIT_NPROC counts threads, not processes (2026-11-27:
    counting processes left the sandbox no room once the server's threads grew, and bwrap
    failed with "Creating new namespace failed: Resource temporarily unavailable")."""
    uid, count = os.getuid(), 0
    for entry in os.scandir("/proc"):
        if entry.name.isdigit():
            with contextlib.suppress(OSError):
                if entry.stat().st_uid == uid:
                    count += len(os.listdir(f"/proc/{entry.name}/task"))
    return count


@dataclass(frozen=True)
class Limits:
    """What one run may use. The defaults are the Python course's; the dataframe engines of
    the interview problems (2026-11-26) take more: pandas and DuckDB load in about a second
    and map far more address space than they touch."""

    cpu: int = CPU_SECONDS
    memory: int = MEMORY_BYTES
    output: int = OUTPUT_BYTES
    wall: float = WALL_SECONDS
    # (host folder, path inside the sandbox), both read-only.
    binds: tuple[tuple[str, str], ...] = ()
    env: tuple[tuple[str, str], ...] = ()
    # Threads beyond what this user already runs (RLIMIT_NPROC counts threads). PySpark on
    # Sail (2026-12-02) starts a tokio pool and gRPC's threads, so it takes more.
    threads: int = EXTRA_PROCESSES


DEFAULT = Limits()


def _limits(nproc: int, limits: Limits = DEFAULT):
    def apply() -> None:
        resource.setrlimit(resource.RLIMIT_CPU, (limits.cpu, limits.cpu))
        resource.setrlimit(resource.RLIMIT_AS, (limits.memory, limits.memory))
        resource.setrlimit(resource.RLIMIT_FSIZE, (limits.output, limits.output))
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_NPROC, (nproc, nproc))

    return apply


ENV = {
    "PYTHONUTF8": "1",
    "PYTHONIOENCODING": "utf-8",
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONHASHSEED": "0",
    "LANG": "C.UTF-8",
    "HOME": "/tmp",
    "PATH": "/usr/bin:/bin",
}


def _command(work: Path, limits: Limits = DEFAULT) -> tuple[list[str], dict[str, str], str]:
    python, prefix = interpreter()
    env = dict(ENV, **dict(limits.env))
    if mode() == "rlimit":
        return [python, "-I", str(work / "main.py")], dict(env, HOME=str(work)), str(work)
    path, sized = bwrap()
    command = [path, "--unshare-all", "--die-with-parent", "--new-session", "--cap-drop", "ALL"]
    command += ["--hostname", "sandbox", "--clearenv"]
    for key, value in env.items():
        command += ["--setenv", key, value]
    command += ["--ro-bind", "/usr", "/usr", "--proc", "/proc", "--dev", "/dev"]
    for link in ("bin", "lib", "lib64", "sbin"):
        if Path(f"/{link}").is_symlink():
            command += ["--symlink", os.readlink(f"/{link}"), f"/{link}"]
        elif Path(f"/{link}").is_dir():
            command += ["--ro-bind", f"/{link}", f"/{link}"]
    # A time zone (2026-12-02): Sail, behind PySpark, reads /etc/localtime and nothing else.
    if Path("/usr/share/zoneinfo/UTC").exists():
        command += ["--symlink", "/usr/share/zoneinfo/UTC", "/etc/localtime"]
    if not prefix.startswith("/usr/"):
        command += ["--ro-bind", prefix, prefix]
    command += (["--size", str(TMP_BYTES)] if sized else []) + ["--tmpfs", "/tmp"]
    for source, target in limits.binds:
        command += ["--ro-bind", source, target]
    command += ["--ro-bind", str(work / "main.py"), "/tmp/main.py", "--chdir", "/tmp"]
    return command + ["--", python, "-I", "/tmp/main.py"], {}, "/"


def run_python(
    code: str, stdin: str, timeout: float = WALL_SECONDS, limits: Limits = DEFAULT
) -> RunResult:
    """Runs `code` with `stdin` in the sandbox; never raises for anything the code does."""
    if limits is not DEFAULT:
        timeout = limits.wall
    output_bytes = limits.output
    with tempfile.TemporaryDirectory(prefix="chalkline-py-") as folder:
        work = Path(folder)
        (work / "main.py").write_text(code, encoding="utf-8")
        (work / "stdin").write_text(stdin, encoding="utf-8")
        command, env, cwd = _command(work, limits)
        with (
            open(work / "stdin", "rb") as given,
            open(work / "stdout", "wb") as out,
            open(work / "stderr", "wb") as err,
        ):
            started = time.monotonic()
            process = subprocess.Popen(
                command,
                stdin=given,
                stdout=out,
                stderr=err,
                env=env,
                cwd=cwd,
                start_new_session=True,
                preexec_fn=_limits(_processes_of_user() + limits.threads, limits),
            )
            try:
                code_ = process.wait(timeout=timeout)
                timed_out = False
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                code_, timed_out = None, True
            elapsed = time.monotonic() - started
        stdout = (work / "stdout").read_bytes()[:output_bytes].decode("utf-8", "replace")
        stderr = (work / "stderr").read_bytes()[:output_bytes].decode("utf-8", "replace")
        # A traceback names the program as main.py, wherever the sandbox put it.
        for place in (str(work / "main.py"), "/tmp/main.py"):
            stderr = stderr.replace(f'"{place}"', '"main.py"')
    # Killed by a signal: Python reports it as -N; bwrap, which outlives its child, as 128+N.
    signalled = {
        number
        for number in (signal.SIGXCPU, signal.SIGKILL, signal.SIGXFSZ)
        if code_ in (-number, 128 + number)
    }
    if timed_out or (signalled & {signal.SIGXCPU, signal.SIGKILL} and elapsed >= limits.cpu):
        status = "timeout"
    elif signal.SIGXFSZ in signalled or len(stdout.encode()) >= output_bytes:
        status = "output_limit"
    elif code_ != 0 and "MemoryError" in stderr:
        status = "memory"
    else:
        status = "ok" if code_ == 0 else "error"
    return RunResult(status, stdout, stderr, code_)
