"""Build Chalkline's own SQL interview problems (2026-11-27).

    backend/.venv/bin/python scripts/build_sql_originals.py

Reads  scripts/sql_originals_source.py   (wording, tables, data, hidden tests, answers)
Writes datasets/interview_cases/originals.json   (the cases, committed: all original)
       datasets/interview_cases/briefs.json      (their briefs, merged)

Expected outputs are never typed by hand: the reference answer runs on PostgreSQL over the
sample and every hidden test. It is also run on DuckDB and SQLite; a different result there
means the problem is ambiguous (an unstated order, a tie) and fails the build. An answer
that does not run on one of them is only noted: dialects differ, the learner writes their
own. A hidden test whose output equals the sample's, or another hidden test's, is flagged:
it checks nothing new.
"""

from __future__ import annotations

import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))
engines = importlib.import_module("sqlstepper.interview_engines")
source = importlib.import_module("sql_originals_source")

OUT = ROOT / "datasets/interview_cases/originals.json"
BRIEFS = ROOT / "datasets/interview_cases/briefs.json"
MINUTES = {"Easy": 10, "Medium": 20, "Hard": 30}


def columns_of(schema: str) -> list[list[str]]:
    out = []
    for part in schema.split(","):
        name, kind = part.split()
        out.append([name, kind.upper()])
    return out


_loaded: set[str] = set()


def load_pg(tables):
    """Load a data set's schema, as interviews-init does, so the reader can query it."""
    import getpass
    import hashlib
    import os

    import psycopg2

    pg = importlib.import_module("sqlstepper.interview_pg")
    schema = pg.schema_of(tables)
    if schema in _loaded:
        return
    state = str(ROOT / ".local/sales-orders-postgres")
    socket = f"/tmp/chalkline-{os.getuid()}-{hashlib.sha256(state.encode()).hexdigest()[:12]}-socket"
    admin = psycopg2.connect(
        host=os.environ.get("PGHOST", socket),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", getpass.getuser()),
        dbname=pg.DATABASE,
        connect_timeout=3,
    )
    admin.autocommit = True
    try:
        with admin.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_namespace WHERE nspname = %s", (schema,))
            if not cursor.fetchone():
                cursor.execute("BEGIN")
                pg._load_schema(cursor, schema, tables)
                cursor.execute("COMMIT")
    finally:
        admin.close()
    _loaded.add(schema)


def run(engine_name, case, tables):
    engine = engines.ENGINES[engine_name]
    if engine_name == "postgres":
        load_pg(tables)
    compiled = engine.compile(case["solution"], case)
    with engine.session() as session:
        columns, rows, truncated = session.run(tables, compiled)
    if truncated:
        raise RuntimeError("result truncated")
    return {"columns": columns, "rows": rows}


def build_case(p: dict) -> tuple[dict, dict, list[str]]:
    notes: list[str] = []
    schemas = {name: columns_of(schema) for name, (schema, _) in p["tables"].items()}
    sample = {
        name: {"columns": schemas[name], "rows": [list(r) for r in rows]}
        for name, (_, rows) in p["tables"].items()
    }
    case = {
        "id": p["id"],
        "source": "chalkline",
        "difficulty": p["difficulty"],
        "topic": p["topic"],
        "pattern": p["pattern"],
        "tables": list(p["tables"]),
        "table_data": sample,
        "minutes": MINUTES[p["difficulty"]],
        "reference": {
            "provider": "Chalkline",
            "company": "",
            "title": p["title"][1],
            "url": "",
        },
        "title": {"vi": p["title"][0], "en": p["title"][1]},
        "prompt": {"vi": p["prompt"][0], "en": p["prompt"][1]},
        "hints": {"vi": p["hints"][0], "en": p["hints"][1]},
        "ordered": p.get("ordered", True),
        "starter": "",
        "solution": p["solution"].strip(),
        "explanation": {"vi": p["explanation"][0], "en": p["explanation"][1]},
        "forbid": [],
        "runnable": True,
        "gradable": True,
    }
    sets = [("sample", sample)]
    for name, changes in p["hidden"]:
        tables = {
            t: {
                "columns": schemas[t],
                "rows": [list(r) for r in changes.get(t, sample[t]["rows"])],
            }
            for t in p["tables"]
        }
        unknown = set(changes) - set(p["tables"])
        if unknown:
            notes.append(f"hidden '{name}' names unknown tables {unknown}")
        sets.append((name, tables))
    outputs = []
    for name, tables in sets:
        reference = run("postgres", case, tables)
        outputs.append(reference)
        for other in ("duckdb", "sqlite"):
            try:
                got = run(other, case, tables)
            except Exception as error:  # noqa: BLE001 - noted, dialects differ
                if name == "sample":
                    detail = getattr(error, "detail", None) or str(error)
                    notes.append(
                        f"  ({other} cannot run the reference: {str(detail)[:90]})"
                    )
                continue
            if not engines.matches(
                got["columns"], got["rows"], reference, case["ordered"]
            ):
                notes.append(
                    f"FAIL [{name}] {other} differs: {got['rows'][:4]} vs {reference['rows'][:4]}"
                )
    if not outputs[0]["rows"]:
        notes.append("FAIL sample output is empty")
    seen = {}
    for (name, _), out in zip(sets, outputs, strict=True):
        key = json.dumps(out, default=str)
        if key in seen:
            notes.append(f"WARN hidden '{name}' has the same output as '{seen[key]}'")
        seen.setdefault(key, name)
    case["expected"] = outputs[0]
    case["hidden_tests"] = [
        {"name": name, "tables": tables, "expected": out}
        for (name, tables), out in zip(sets[1:], outputs[1:], strict=True)
    ]
    brief = {
        "en": {
            k: [list(x) if isinstance(x, tuple) else x for x in v]
            for k, v in p["brief"].items()
        }
    }
    columns = [c for c, _ in brief["en"]["returns"]]
    if [c.lower() for c in columns] != [c.lower() for c in outputs[0]["columns"]]:
        notes.append(f"FAIL brief columns {columns} != {outputs[0]['columns']}")
    if not any(
        re.search(r"sort|order", r, re.IGNORECASE) for r in brief["en"]["rules"]
    ):
        notes.append("FAIL brief states no row order")
    return case, brief, notes


def main() -> None:
    only = set(sys.argv[1:])
    cases, briefs, failed = [], {}, False
    ids = [p["id"] for p in source.PROBLEMS]
    assert len(ids) == len(set(ids)), "duplicate ids"
    for p in source.PROBLEMS:
        if only and p["id"] not in only:
            continue
        try:
            case, brief, notes = build_case(p)
        except Exception as error:  # noqa: BLE001 - reported per problem
            detail = getattr(error, "detail", None) or error
            print(f"{p['id']}: FAIL {str(detail)[:300]}")
            failed = True
            continue
        cases.append(case)
        briefs[case["id"]] = brief
        bad = [n for n in notes if n.startswith("FAIL")]
        failed |= bool(bad)
        rows = len(case["expected"]["rows"])
        print(f"{case['id']}: {rows} rows, {len(case['hidden_tests'])} hidden")
        for n in notes:
            print("   ", n)
    if only:
        print("(partial run: nothing written)")
        return
    if failed:
        print("Not written: fix the FAIL lines first.")
        raise SystemExit(1)
    OUT.write_text(
        json.dumps({"schema_version": 1, "cases": cases}, ensure_ascii=False, indent=1)
        + "\n",
        encoding="utf-8",
    )
    data = json.loads(BRIEFS.read_text(encoding="utf-8"))
    data["briefs"] = {
        k: v for k, v in data["briefs"].items() if not k.startswith("cl-")
    }
    data["briefs"].update(briefs)
    BRIEFS.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(f"{len(cases)} problems -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
