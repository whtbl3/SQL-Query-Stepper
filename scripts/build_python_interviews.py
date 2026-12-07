"""Build the Python interview library from scripts/python_interviews_source.py.

    python3.12 -I scripts/build_python_interviews.py

Runs every reference solution on every input to get the expected output, checks it against the
brute-force program when there is one, checks the starter fails and the reference runs well
inside the sandbox's 3 s, then writes the public catalogue
(datasets/python_interviews/catalog.json: no solutions, only the first case) and the private
keys (private/grading/python-interviews/<id>/: every case and the reference program)."""

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP / "backend"))
from sqlstepper import python_driver  # noqa: E402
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


def run_function(function: str, driver: str, name: str, stdin: str) -> tuple[str, dict | None]:
    """The function inside its driver, as the server runs it: (stdout, the recorded call)."""
    program = python_driver.program(function, driver, name)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "main.py"
        path.write_text(program, encoding="utf-8")
        done = subprocess.run(
            [sys.executable, "-I", str(path)],
            input=stdin,
            text=True,
            capture_output=True,
            timeout=20,
            cwd=folder,
        )
    call, _ = python_driver.report(done.stderr)
    return done.stdout, call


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
        # The function-shaped problem (2026-11-27): the learner writes the function; the
        # rest of the program is the hidden driver. Each case's call is recorded.
        function, driver, name = python_driver.split(p["solution"])
        starter_function, _, starter_name = python_driver.split(p["starter"])
        assert starter_name == name, pid
        calls = []
        for number, case in enumerate(cases):
            out, call = run_function(function, driver, name, case["stdin"])
            if out != case["expected_stdout"] or call is None:
                raise SystemExit(f"{pid} case {number}: the driver changes the output")
            calls.append(call)
        if all(
            run_function(starter_function, driver, name, case["stdin"])[0]
            == case["expected_stdout"]
            for case in cases
        ):
            raise SystemExit(f"{pid}: the function starter passes every case")
        params = python_driver.parameters(starter_function, name)
        # A problem may state its signature when the cases' types say too little.
        header = p.get("signature") or python_driver.signature(
            name,
            params,
            [
                python_driver.merged([call["arg_types"][i] for call in calls])
                for i in range(len(params))
            ],
            python_driver.merged([call["result_type"] for call in calls]),
        )
        starter = python_driver.annotate(starter_function, name, header)
        brief = "\n\n".join(
            part
            for part in re.split(r"\n\s*\n", p["prompt"])
            if not part.startswith(("Input:", "Output:"))
            # Advice the Return sentence already gives is said once.
            and part.strip() not in source.RETURNS[pid]
        )
        # The brief spoke of reading and printing; a function is given values and returns.
        brief = re.sub(r"\bRead (a list of [a-z]+) and print\b", r"Given \1, return", brief)
        brief = re.sub(r"\bPrint\b", "Return", brief)
        brief = re.sub(r"\bprint\b", "return", brief)
        brief = f"{brief}\n\n{source.RETURNS[pid]}"
        folder = PRIVATE / pid
        folder.mkdir(parents=True)
        (folder / "reference_solution.py").write_text(p["solution"], encoding="utf-8")
        (folder / "reference_function.py").write_text(function, encoding="utf-8")
        (folder / "driver.py").write_text(driver, encoding="utf-8")
        (folder / "calls.json").write_text(
            json.dumps(
                {"name": name, "params": params, "results": [c["result"] for c in calls]},
                indent=1,
            )
            + "\n",
            encoding="utf-8",
        )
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
        examples = [
            {"args": dict(zip(params, call["args"], strict=False)), "expected": call["result"]}
            for call in calls[:3]
        ]
        problems.append(
            {
                "id": pid,
                **({"published_at": p["published_at"]} if p.get("published_at") else {}),
                "title": p["title"],
                "topic": p["topic"],
                "pattern": p["pattern"],
                "difficulty": p["difficulty"],
                "minutes": p["minutes"],
                # LeetCode's shape: the function to write and three cases to read.
                "function": {"name": name, "params": params, "signature": header},
                "examples": examples,
                "exercise": {
                    "id": pid,
                    "type": "python_code",
                    "title": p["title"],
                    "instructions": brief,
                    "difficulty": LEVELS[p["difficulty"]],
                    "starter_code": starter,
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
