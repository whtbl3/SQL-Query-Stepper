"""Turn the owner's sql-practice problem set into local-only interview cases.

backend/.venv/bin/python scripts/build_practice_interview_sources.py [--repo PATH]

Reads  <repo>/problems/<group>/NN_*.sql, hidden/<group>/NN_*.sql, solutions/<group>/NN_*.sql
Writes .local/interview-sources/practice.json   (git ignored, like the DataLemur copies)

Each reference solution is run on the app's DuckDB runner against the visible test and every
hidden test. A solution that does not run marks its case read only; one that runs but does
not match marks it ungraded. Both are listed at the end, so nothing is dropped silently.
"""

from __future__ import annotations

import argparse
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
# Loaded by name: the backend package becomes importable only after the path line above.
interview_api = importlib.import_module("sqlstepper.interview_api")

OUT = ROOT / ".local/interview-sources/practice.json"
# English for the notes written in Vietnamese (2026-11-13): explanation.en takes these, and
# explanation.vi keeps the notes as written. Notes already in English need no entry.
ENGLISH = {
    key: lines
    for key, lines in json.loads(
        (ROOT / "scripts/practice_explanations_en.json").read_text(encoding="utf-8")
    ).items()
    if not key.startswith("_")
}
SKIP = {"func", "dml"}  # functions, procedures, triggers and DML: not one SELECT (spec 054)
MINUTES = {"Easy": 10, "Medium": 20, "Hard": 30}
# The group's tag as the library shows it; the three shared with the catalogue use its names.
TAGS = {
    "agg": "Aggregation",
    "antijoin": "Anti-join",
    "churn": "Churn",
    "cohort": "Cohort retention",
    "dp": "Dynamic programming",
    "fifo": "FIFO",
    "funnel": "Funnel",
    "gaps": "Gaps",
    "graph": "Graph",
    "intervals": "Intervals",
    "islands": "Islands",
    "ltv": "LTV",
    "median": "Median",
    "misc": "Misc",
    "pivot": "Pivot",
    "recursive": "Recursive CTE",
    "rfm": "RFM",
    "selfjoin": "Self-join",
    "sessions": "Sessions",
    "subquery": "Subqueries",
    "topn": "Top-N",
    "window": "Window functions",
}
TYPES = {
    "int": "BIGINT",
    "integer": "BIGINT",
    "bigint": "BIGINT",
    "numeric": "DOUBLE",
    "decimal": "DOUBLE",
    "float": "DOUBLE",
    "text": "VARCHAR",
    "varchar": "VARCHAR",
    "date": "DATE",
    "timestamp": "TIMESTAMP",
    "bool": "BOOLEAN",
    "boolean": "BOOLEAN",
}


def sections(text: str, names: list[str]) -> dict[str, str]:
    parts = re.split(rf"^--\s*({'|'.join(names)})\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_tables(block: str) -> list[tuple[str, list[str], list[str | None], list[list]]]:
    """Markdown tables, each under its name line, as check.py reads them."""
    out: list = []
    current = None
    for raw in block.splitlines():
        line = raw.strip()
        if not line or (line.startswith("--") and not line.startswith("|")):
            continue
        if line.startswith("|"):
            row = cells(line)
            if all(re.fullmatch(r":?-{2,}:?", c) for c in row):
                continue
            if current is None:
                current = ["", [], [], []]
                out.append(current)
            if not current[1]:
                for c in row:
                    name, _, kind = c.partition(":")
                    current[1].append(name.strip())
                    current[2].append(kind.strip() or None)
            else:
                current[3].append([None if c == "NULL" else c for c in row])
        else:
            current = [line.strip("`# "), [], [], []]
            out.append(current)
    return [tuple(t) for t in out]


def infer(values: list) -> str:
    v = [x for x in values if x is not None]
    if v and all(re.fullmatch(r"-?\d+", x) for x in v):
        return "BIGINT"
    if v and all(re.fullmatch(r"-?\d+\.\d+", x) for x in v):
        return "DOUBLE"
    if v and all(re.fullmatch(r"\d{4}-\d\d-\d\d", x) for x in v):
        return "DATE"
    if v and all(re.fullmatch(r"\d{4}-\d\d-\d\d[ T]\d\d:\d\d(:\d\d)?", x) for x in v):
        return "TIMESTAMP"
    return "VARCHAR"


def typed(value, kind: str):
    if value is None:
        return None
    if kind == "BIGINT":
        return int(value)
    if kind == "DOUBLE":
        return float(value)
    if kind == "BOOLEAN":
        return value.lower() in {"t", "true", "1"}
    return value


def table_data(parsed) -> dict:
    data = {}
    for name, columns, kinds, rows in parsed:
        resolved = [
            TYPES.get((kind or "").lower()) or infer([row[i] for row in rows])
            for i, kind in enumerate(kinds)
        ]
        data[name] = {
            "columns": [[c, k] for c, k in zip(columns, resolved, strict=True)],
            "rows": [[typed(v, k) for v, k in zip(row, resolved, strict=True)] for row in rows],
        }
    return data


def expected_of(parsed) -> dict:
    _, columns, _, rows = parsed[0]

    # Numbers as numbers, so the expected table reads and compares as the result does.
    def value(cell):
        if cell is None:
            return None
        if re.fullmatch(r"-?\d+", cell):
            return int(cell)
        if re.fullmatch(r"-?\d+\.\d+", cell):
            return float(cell)
        return cell

    return {"columns": columns, "rows": [[value(c) for c in row] for row in rows]}


def comment_block(lines: list[str]) -> list[str]:
    """`-- a` starts an item, `--   b` continues it."""
    items: list[str] = []
    for line in lines:
        m = re.match(r"^--( +)(.*)$", line)
        if not m or not m.group(2).strip():
            continue
        if len(m.group(1)) > 1 and items:
            items[-1] += " " + m.group(2).strip()
        else:
            items.append(m.group(2).strip())
    return items


def header(text: str):
    head = text.split("-- INPUT")[0]
    title = re.search(r"^-- Problem [^:]+: (.*?)\s+\[(\w+)\]", head, re.M)
    fields: dict[str, list[str]] = {}
    key = None
    for line in head.splitlines():
        m = re.match(r"^-- (Task|Pattern|Variant|Learn):\s*(.*)$", line)
        if m:
            key = m.group(1)
            fields[key] = [m.group(2).strip()]
        elif key and re.match(r"^--\s{2,}\S", line):
            fields[key].append(line[2:].strip())
        else:
            key = None
    return (
        title.group(1),
        title.group(2),
        {k: " ".join(v) for k, v in fields.items()},
        re.findall(r"^--\s*@forbid:\s*(.+?)\s*$", text, flags=re.M),
        bool(re.search(r"^--\s*@order:\s*any\b", text, flags=re.M)),
    )


def solution_of(path: Path) -> tuple[str, list[str]]:
    if not path.exists():
        return "", []
    text = path.read_text(encoding="utf-8")
    query = sections(text, ["INPUT", "QUERY", "EXPECTED"]).get("QUERY", "")
    sql, _, notes = query.partition("-- ===== Giải thích =====")
    return sql.strip(), comment_block(notes.splitlines())


def hidden_of(path: Path) -> list[dict]:
    if not path.exists():
        return []
    parts = re.split(r"^--\s*CASE\s*(.*)$", path.read_text(encoding="utf-8"), flags=re.M)
    tests = []
    for i in range(1, len(parts), 2):
        body = sections(parts[i + 1], ["INPUT", "EXPECTED", "CALL"])
        expected = parse_tables(body.get("EXPECTED", ""))
        if not expected:
            continue
        tests.append(
            {
                "name": parts[i].strip(),
                "tables": table_data(parse_tables(body.get("INPUT", ""))),
                "expected": expected_of(expected),
            }
        )
    return tests


def check(case: dict) -> str | None:
    """None when the reference solution passes every test; otherwise why not."""
    try:
        compiled = interview_api.compile_query(case["solution"], case["tables"], local=True)
        columns, rows, _ = interview_api.run_on(case["table_data"], compiled)
    except Exception as error:  # noqa: BLE001 - reported, not raised
        return f"does not run: {getattr(error, 'detail', None) or str(error).splitlines()[0]}"
    if not interview_api.matches(columns, rows, case["expected"], case["ordered"]):
        return "visible test does not match"
    failed = [t["name"] for t in interview_api.hidden_results(case, compiled) if not t["passed"]]
    return f"hidden tests fail: {', '.join(failed)}" if failed else None


def build(repo: Path) -> tuple[list[dict], list[tuple[str, str]]]:
    cases, problems = [], []
    for group_dir in sorted((repo / "problems").iterdir()):
        group = group_dir.name
        if group in SKIP or not group_dir.is_dir():
            continue
        for path in sorted(group_dir.glob("*.sql")):
            text = path.read_text(encoding="utf-8")
            title, level, fields, forbid, any_order = header(text)
            body = sections(text, ["INPUT", "QUERY", "EXPECTED", "CALL"])
            inputs = parse_tables(body.get("INPUT", ""))
            expected = parse_tables(body.get("EXPECTED", ""))
            sql, notes = solution_of(repo / "solutions" / group / path.name)
            number = path.name.split("_")[0]
            task = fields.get("Task", "")
            hints = [f"Pattern: {fields['Pattern']}"] if fields.get("Pattern") else []
            if fields.get("Variant"):
                hints.append(f"Variant: {fields['Variant']}")
            case = {
                "id": f"sp-{group}-{number}",
                "source": "sql-practice",
                "difficulty": level if level in MINUTES else "Medium",
                "topic": TAGS.get(group, group),
                "pattern": fields.get("Pattern", ""),
                "tables": [name for name, *_ in inputs],
                "table_data": table_data(inputs),
                "minutes": MINUTES.get(level, 20),
                "reference": {
                    "provider": "sql-practice",
                    "company": "sql-practice",
                    "title": title,
                    "url": "",
                },
                "title": {"vi": title, "en": title},
                "prompt": {"vi": task, "en": task},
                "hints": {"vi": hints, "en": hints},
                "ordered": not any_order,
                "starter": "",
                "expected": expected_of(expected) if expected else {"columns": [], "rows": []},
                "hidden_tests": hidden_of(repo / "hidden" / group / path.name),
                "forbid": forbid,
                "solution": sql,
                "explanation": {"vi": notes, "en": ENGLISH.get(f"sp-{group}-{number}", notes)},
                "runnable": True,
                "gradable": bool(expected),
            }
            why = check(case) if sql else "no reference solution"
            if why:
                problems.append((case["id"], why))
                if why.startswith("does not run"):
                    case["runnable"] = case["gradable"] = False
                else:
                    case["gradable"] = False
            cases.append(case)
    return cases, problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path.home() / "projects/sql-practice")
    args = parser.parse_args()
    cases, problems = build(args.repo.expanduser())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps({"schema_version": 1, "cases": cases}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"{len(cases)} cases -> {OUT.relative_to(ROOT)}")
    print(f"{len(cases) - len(problems)} pass every test on DuckDB; {len(problems)} do not:")
    for case_id, why in problems:
        print(f"  {case_id}: {why}")


if __name__ == "__main__":
    main()
