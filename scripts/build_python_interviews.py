"""Build the Python interview library from scripts/python_interviews_source.py.

    python3.12 -I scripts/build_python_interviews.py

Runs every reference solution on every input to get the expected output, checks it against the
brute-force program when there is one, checks the starter fails and the reference runs well
inside the sandbox's 3 s, then writes the public catalogue
(datasets/python_interviews/catalog.json: no solutions, only the first case) and the private
keys (private/grading/python-interviews/<id>/: every case and the reference program)."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
CATALOG = APP / "datasets" / "python_interviews" / "catalog.json"
PRIVATE = APP / "private" / "grading" / "python-interviews"
LEVELS = {"Easy": "easy", "Medium": "medium", "Hard": "hard"}
SLOW = 1.0  # seconds on this machine; the server's sandbox allows 3 s of CPU


def run(code: str, stdin: str) -> tuple[int, str, float]:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "main.py"
        path.write_text(code, encoding="utf-8")
        start = time.perf_counter()
        done = subprocess.run(
            [sys.executable, "-I", str(path)],
            input=stdin,
            text=True,
            capture_output=True,
            timeout=20,
            cwd=folder,
        )
        took = time.perf_counter() - start
    if done.returncode != 0:
        raise SystemExit(f"program failed: {done.stderr[-400:]}")
    return done.returncode, done.stdout, took


def main() -> None:
    spec = importlib.util.spec_from_file_location(
        "source", APP / "scripts/python_interviews_source.py"
    )
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    problems, ids = [], set()
    if PRIVATE.exists():
        shutil.rmtree(PRIVATE)
    for p in source.PROBLEMS:
        pid = p["id"]
        assert pid.startswith("pyi-") and pid not in ids, pid
        ids.add(pid)
        cases = []
        for number, stdin in enumerate(p["inputs"]):
            _, out, took = run(p["solution"], stdin)
            if len(out.encode()) > 60_000:
                raise SystemExit(
                    f"{pid} case {number}: output beyond the sandbox's 64 KB"
                )
            if took > SLOW:
                raise SystemExit(f"{pid} case {number}: reference took {took:.2f}s")
            if "check" in p:
                _, other, _ = run(p["check"], stdin)
                if other != out:
                    raise SystemExit(
                        f"{pid} case {number}: reference {out!r} != check {other!r}"
                    )
            cases.append({"stdin": stdin, "expected_stdout": out})
        if len({c["expected_stdout"] for c in cases}) < 2:
            raise SystemExit(f"{pid}: every case has the same output")
        try:
            fails = any(
                run(p["starter"], c["stdin"])[1] != c["expected_stdout"] for c in cases
            )
        except SystemExit:
            fails = True
        if not fails:
            raise SystemExit(f"{pid}: the starter passes every case")
        assert len(cases) <= 20
        folder = PRIVATE / pid
        folder.mkdir(parents=True)
        (folder / "reference_solution.py").write_text(p["solution"], encoding="utf-8")
        key = {
            "schema_version": 1,
            "lesson_id": pid,
            "exercises": {
                pid: {
                    "mode": "stdout",
                    "reference_file": "reference_solution.py",
                    "cases": cases,
                    "comparison": {
                        "normalize_crlf": True,
                        "ignore_final_newline": False,
                        "trim_spaces": True,
                    },
                    "explanation": {"summary": p["explanation"]},
                    "explanation_en": {"summary": p["explanation"]},
                }
            },
            "quizzes": {},
        }
        (folder / "grading.json").write_text(
            json.dumps(key, indent=2) + "\n", encoding="utf-8"
        )
        example = cases[0]
        problems.append(
            {
                "id": pid,
                "title": p["title"],
                "topic": p["topic"],
                "pattern": p["pattern"],
                "difficulty": p["difficulty"],
                "minutes": p["minutes"],
                "exercise": {
                    "id": pid,
                    "type": "python_code",
                    "title": p["title"],
                    "instructions": p["prompt"],
                    "difficulty": LEVELS[p["difficulty"]],
                    "starter_code": p["starter"],
                    "hints": p["hints"],
                    "validation": {"mode": "stdout"},
                    "stdin": example["stdin"],
                    "public_examples": [
                        {
                            "stdin": example["stdin"],
                            "stdout": example["expected_stdout"],
                        }
                    ],
                },
            }
        )
        print(f"{pid}: {len(cases)} cases")
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "authorship": "Original Chalkline wording of classic interview patterns.",
                "problems": problems,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"{len(problems)} problems -> {CATALOG.relative_to(APP)}, keys -> {PRIVATE.relative_to(APP)}"
    )


if __name__ == "__main__":
    main()
