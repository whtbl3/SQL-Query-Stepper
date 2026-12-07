"""Check datasets/interview_cases/briefs.json against the interview problems.

Every problem needs a brief whose returned columns are exactly the expected output's columns,
in order, and whose rules state the row order (or that any order passes).
    python3 scripts/check_interview_briefs.py            # report
    python3 scripts/check_interview_briefs.py --merge a.json b.json   # add briefs, then report
"""

import json
import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP / "backend"))
from sqlstepper.interview_briefs import brief_problems

BRIEFS = APP / "datasets/interview_cases/briefs.json"
SOURCES = [
    APP / "datasets/interview_cases/catalog.json",
    APP / "datasets/interview_cases/originals.json",
    APP / ".local/interview-sources/cases.json",
    APP / ".local/interview-sources/practice.json",
]


def cases():
    found = []
    for path in SOURCES:
        if path.exists():
            found += json.loads(path.read_text(encoding="utf-8"))["cases"]
    return found


def main(argv):
    data = (
        json.loads(BRIEFS.read_text(encoding="utf-8"))
        if BRIEFS.exists()
        else {"schema_version": 1, "briefs": {}}
    )
    if argv[:1] == ["--merge"]:
        for name in argv[1:]:
            data["briefs"].update(json.loads(Path(name).read_text(encoding="utf-8")))
        BRIEFS.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    expected_path = APP / ".local/interview-pg/expected.json"
    outputs = json.loads(expected_path.read_text())["cases"] if expected_path.exists() else {}
    problems, missing = [], []
    known = {case["id"] for case in cases()}
    for case in cases():
        brief = data["briefs"].get(case["id"], {}).get("en")
        if not brief:
            missing.append(case["id"])
            continue
        expected = case.get("expected") or outputs.get(case["id"], {}).get("sample", {})
        problems.extend(brief_problems(case, brief, expected))
    problems += [f"{key}: no such problem" for key in data["briefs"] if key not in known]
    print(f"{len(known) - len(missing)}/{len(known)} problems have a brief")
    if missing:
        print("missing:", " ".join(missing))
    for line in problems:
        print("PROBLEM", line)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
