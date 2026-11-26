"""Turn locally crawled DataLemur SQL questions into runnable local-only interview cases.

backend/.venv/bin/python scripts/build_local_interview_sources.py

Reads  .local/interview-sources/datalemur.json  (crawled with --include-solutions)
Writes .local/interview-sources/cases.json      (git ignored; personal study only)

Third-party text is never written into the repository or the public catalogue. The API
serves this file only on the machine that holds it.
"""

from __future__ import annotations

import argparse
import datetime as dt
import decimal
import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import duckdb
import sqlglot
from sqlglot import exp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
# Loaded by name: the backend package becomes importable only after the path line above.
content_system = importlib.import_module("sqlstepper.content_system")
# PostgreSQL month and day names in TO_CHAR ('Mon-YYYY'), which sqlglot leaves untranslated.
importlib.import_module("sqlstepper.pg_formats")
ContentError = content_system.ContentError
parse_markdown = content_system.parse_markdown

LOCAL = ROOT / ".local/interview-sources"
MINUTES = {"Easy": 10, "Medium": 20, "Hard": 30}
TYPES = {
    "integer": "BIGINT",
    "int": "BIGINT",
    "bigint": "BIGINT",
    "smallint": "BIGINT",
    "decimal": "DOUBLE",
    "numeric": "DOUBLE",
    "float": "DOUBLE",
    "double": "DOUBLE",
    "real": "DOUBLE",
    "string": "VARCHAR",
    "varchar": "VARCHAR",
    "text": "VARCHAR",
    "char": "VARCHAR",
    "datetime": "TIMESTAMP",
    "timestamp": "TIMESTAMP",
    "date": "DATE",
    "boolean": "BOOLEAN",
    "bool": "BOOLEAN",
}
STAMPS = (
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M",
    "%m/%d/%Y",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M:%SZ",
    "%Y-%m-%dT%H:%M:%S.%fZ",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d",
)
# Reference answers that are wrong as crawled (2026-11-26). The expected output is computed
# by running the answer, so a wrong answer made a wrong expected output.
FIXED_SOLUTIONS = {
    # The joins did not require the same user: three different users on three days matched.
    "dl-amazon-shopping-spree": """
SELECT DISTINCT t1.user_id
FROM transactions AS t1
JOIN transactions AS t2
  ON t2.user_id = t1.user_id
  AND CAST(t2.transaction_date AS DATE) = CAST(t1.transaction_date AS DATE) + 1
JOIN transactions AS t3
  ON t3.user_id = t1.user_id
  AND CAST(t3.transaction_date AS DATE) = CAST(t1.transaction_date AS DATE) + 2
ORDER BY t1.user_id;
""",
    # AND bound tighter than OR, so the trial_request test applied to one branch only, and a
    # single neighbouring week passed for a three-week streak.
    "dl-marketing-touch-streak": """
WITH weeks AS (
  SELECT DISTINCT contact_id, DATE_TRUNC('week', event_date) AS week_start
  FROM marketing_touches
),
streaks AS (
  SELECT w1.contact_id
  FROM weeks AS w1
  JOIN weeks AS w2
    ON w2.contact_id = w1.contact_id AND w2.week_start = w1.week_start + INTERVAL '1 week'
  JOIN weeks AS w3
    ON w3.contact_id = w1.contact_id AND w3.week_start = w1.week_start + INTERVAL '2 weeks'
)
SELECT contacts.email
FROM crm_contacts AS contacts
WHERE contacts.contact_id IN (SELECT contact_id FROM streaks)
  AND contacts.contact_id IN (
    SELECT contact_id FROM marketing_touches WHERE event_type = 'trial_request'
  );
""",
    # Did not check that none of a senior manager's direct reports is a senior manager.
    "dl-senior-managers-reportees": """
WITH managers AS (
  SELECT DISTINCT manager_id AS emp_id FROM employees
),
senior AS (
  SELECT DISTINCT e.manager_id AS emp_id
  FROM employees AS e
  JOIN managers AS m ON m.emp_id = e.emp_id
)
SELECT MAX(e.manager_name) AS manager_name, COUNT(DISTINCT e.emp_id) AS direct_reportees
FROM employees AS e
JOIN senior AS s ON s.emp_id = e.manager_id
JOIN managers AS m ON m.emp_id = e.emp_id
WHERE NOT EXISTS (
  SELECT 1
  FROM employees AS r
  JOIN senior AS s2 ON s2.emp_id = r.emp_id
  WHERE r.manager_id = e.manager_id
)
GROUP BY e.manager_id
ORDER BY direct_reportees DESC, manager_name;
""",
    # Named its column mth; the question asks for month.
    "dl-user-retention": """
SELECT
  EXTRACT(MONTH FROM curr_month.event_date) AS month,
  COUNT(DISTINCT curr_month.user_id) AS monthly_active_users
FROM user_actions AS curr_month
WHERE
  EXISTS(
    SELECT last_month.user_id
    FROM user_actions AS last_month
    WHERE
      last_month.user_id = curr_month.user_id
      AND EXTRACT(MONTH FROM last_month.event_date)
        = EXTRACT(MONTH FROM curr_month.event_date - INTERVAL '1 MONTH')
  )
  AND EXTRACT(MONTH FROM curr_month.event_date) = 7
  AND EXTRACT(YEAR FROM curr_month.event_date) = 2022
GROUP BY EXTRACT(MONTH FROM curr_month.event_date);
""",
    # Two users share a date; without a tie-break the graded row order was arbitrary.
    "dl-histogram-users-purchases": """
WITH latest_transactions_cte AS (
  SELECT
    transaction_date,
    user_id,
    product_id,
    RANK() OVER (PARTITION BY user_id ORDER BY transaction_date DESC) AS transaction_rank
  FROM user_transactions
)
SELECT
  transaction_date,
  user_id,
  COUNT(product_id) AS purchase_count
FROM latest_transactions_cte
WHERE transaction_rank = 1
GROUP BY transaction_date, user_id
ORDER BY transaction_date, user_id;
""",
}
# Sample rows added so the wrong answers above fail: on the crawled rows they gave the right
# output by luck (2026-11-26). The expected output is unchanged by these rows.
EXTRA_ROWS = {
    # Users 1, 3, 1 on three days in a row: no spree, unless users are mixed up.
    "dl-amazon-shopping-spree": {
        "transactions": [[3, 20.0, "2022-08-18 10:00:00"], [1, 12.0, "2022-08-19 10:00:00"]],
    },
    # John (1008) now has a manager too: he manages Rick, a senior manager, so he is not one.
    "dl-senior-managers-reportees": {"employees": [[1008, 2000, "Mia"]]},
    # The crawl lost product 3, which customer 1 bought: without it nobody is a Supercloud
    # customer and the answer is empty.
    "dl-supercloud-customer": {"products": [[3, "Compute", "Azure Batch"]]},
    # The question asks about July 2022 but the rows stopped in June: an empty answer. Users
    # 445 and 648 come back in July; 999 is new in July, so is not counted.
    "dl-user-retention": {
        "user_actions": [
            [445, 8001, "sign-in", "2022-07-05 12:00:00"],
            [648, 8002, "comment", "2022-07-10 12:00:00"],
            [999, 8003, "like", "2022-07-11 12:00:00"],
        ]
    },
}
TABLE_BLOCK = re.compile(r"^\s*\|.*\|\s*$", re.MULTILINE)
DATA_HEADING = re.compile(
    r"\b(table|schema|example\s+input|example\s+output)\b", re.IGNORECASE
)


def clean(value: str) -> str:
    return re.sub(
        r"\\([_*`|$])", r"\1", value.replace("`", "").replace("**", "")
    ).strip()


def stamp(value: str) -> dt.datetime | None:
    for pattern in STAMPS:
        try:
            return dt.datetime.strptime(value, pattern)
        except ValueError:
            continue
    return None


def convert(value: str, kind: str):
    """Typed cell, or raise ValueError so the column falls back to text."""
    if value == "" or value.lower() in {"null", "none"}:
        return None
    if kind == "BIGINT":
        return int(value.replace(",", ""))
    if kind == "DOUBLE":
        return float(value.replace(",", "").replace("$", ""))
    if kind == "BOOLEAN":
        lowered = value.lower()
        if lowered in {"true", "t", "1", "yes"}:
            return True
        if lowered in {"false", "f", "0", "no"}:
            return False
        raise ValueError(value)
    if kind in {"TIMESTAMP", "DATE"}:
        parsed = stamp(value)
        if parsed is None:
            raise ValueError(value)
        return (
            parsed.date().isoformat() if kind == "DATE" else parsed.isoformat(sep=" ")
        )
    return value


def guess(values: list[str]) -> str:
    present = [
        value for value in values if value and value.lower() not in {"null", "none"}
    ]
    for kind in ("BIGINT", "DOUBLE", "TIMESTAMP"):
        try:
            for value in present:
                convert(value, kind)
        except ValueError:
            continue
        if present:
            return kind
    return "VARCHAR"


def loose(value: str):
    """Example-output cell when the reference query could not produce the output."""
    if value == "" or value.lower() in {"null", "none"}:
        return None
    for kind in ("BIGINT", "DOUBLE", "TIMESTAMP"):
        try:
            return convert(value, kind)
        except ValueError:
            continue
    return value


def build_tables(record: dict) -> tuple[dict, dict | None]:
    declared: dict[str, dict[str, str]] = {}
    inputs: dict[str, dict] = {}
    example = None
    spare: dict[str, dict] = {}
    for table in record.get("tables", []):
        heading = table.get("heading") or ""
        name = (table.get("name") or "").strip().lower() or None
        columns = [clean(value) for value in table["columns"]]
        rows = [
            [clean(value) for value in row]
            for row in table["rows"]
            if not all(set(value.strip()) <= set(". …") for value in row)
        ]
        if [value.lower() for value in columns[:2]] == ["column name", "type"]:
            if name:
                declared[name] = {
                    row[0].lower(): TYPES.get(
                        (re.match(r"[a-z]+", row[1].lower()) or [""])[0], "VARCHAR"
                    )
                    for row in rows
                    if len(row) >= 2 and row[0]
                }
        elif re.search(r"example\s*output", heading, re.IGNORECASE):
            example = example or {"columns": columns, "rows": rows}
        elif name and re.search(r"example\s*input", heading, re.IGNORECASE):
            inputs.setdefault(name, {"columns": columns, "rows": rows})
        elif name:
            # One source heading repeats "Table:" above its example rows; use such a table
            # only when the question has no "Example Input" for that name.
            spare.setdefault(name, {"columns": columns, "rows": rows})
    for name, table in spare.items():
        if name in declared:
            inputs.setdefault(name, table)
    tables = {}
    for name, table in inputs.items():
        width = len(table["columns"])
        rows = [(row + [""] * width)[:width] for row in table["rows"]]
        kinds = []
        for index, column in enumerate(table["columns"]):
            values = [row[index] for row in rows]
            kind = declared.get(name, {}).get(column.lower()) or guess(values)
            try:
                for value in values:
                    convert(value, kind)
            except ValueError:
                kind = "VARCHAR"
            kinds.append(kind)
        tables[name] = {
            "columns": [
                [column, kind]
                for column, kind in zip(table["columns"], kinds, strict=True)
            ],
            "rows": [
                [convert(value, kind) for value, kind in zip(row, kinds, strict=True)]
                for row in rows
            ],
        }
    return tables, example


def cell(value):
    if isinstance(value, dt.datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, (dt.date, dt.time)):
        return value.isoformat()
    if isinstance(value, dt.timedelta):
        return str(value)
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, (list, tuple, dict)):
        return json.dumps(value, default=str)
    return value


def run_reference(query: str, tables: dict) -> tuple[dict | None, bool, str | None]:
    """Run the source's own answer on the example data to obtain a consistent expected output."""
    try:
        tree = sqlglot.parse_one(query, read="postgres")
        compiled = tree.sql(dialect="duckdb")
    except Exception as error:  # noqa: BLE001 - any parser failure only disables grading
        return None, False, f"parse: {str(error)[:120]}"
    ordered = bool(tree.args.get("order")) if isinstance(tree, exp.Query) else False
    connection = duckdb.connect(
        config={"enable_external_access": "false", "threads": "1"}
    )
    try:
        for name, table in tables.items():
            columns = ", ".join(f'"{key}" {kind}' for key, kind in table["columns"])
            connection.execute(f'CREATE TABLE "{name}" ({columns})')
            if table["rows"]:
                slots = ", ".join("?" for _ in table["columns"])
                connection.executemany(
                    f'INSERT INTO "{name}" VALUES ({slots})', table["rows"]
                )
        cursor = connection.execute(compiled)
        columns = [item[0] for item in cursor.description]
        rows = [[cell(value) for value in row] for row in cursor.fetchmany(200)]
        return {"columns": columns, "rows": rows}, ordered, None
    except duckdb.Error as error:
        return None, ordered, f"run: {str(error).splitlines()[0][:120]}"
    finally:
        connection.close()


def topic(query: str) -> str:
    text = query.upper()
    if re.search(r"\bOVER\s*\(", text):
        return "Window functions"
    if re.search(r"\b(EXTRACT|DATE_TRUNC|DATE_PART|INTERVAL|TO_CHAR)\b", text):
        return "Date & time"
    if "JOIN" in text:
        return "Joins"
    if re.search(r"\bWITH\b|\(\s*SELECT\b", text):
        return "Subqueries"
    return "Aggregation"


def blocks(markdown: str) -> list[dict]:
    try:
        return [
            node for node in parse_markdown(markdown) if node["type"] != "blank_line"
        ]
    except (ContentError, KeyError, TypeError, ValueError):
        return [{"type": "block_code", "raw": markdown, "attrs": {"info": "text"}}]


def statement(markdown: str, drop_data: bool) -> str:
    kept = []
    for block in re.split(r"\n\s*\n", markdown):
        heading = block.strip().splitlines()[0] if block.strip() else ""
        if (
            drop_data
            and TABLE_BLOCK.search(block)
            and heading.startswith("#")
            and DATA_HEADING.search(heading)
        ):
            continue
        kept.append(block)
    return "\n\n".join(kept).strip()


def pretty(query: str) -> str:
    try:
        return (
            sqlglot.transpile(query, read="postgres", write="postgres", pretty=True)[0]
            + ";"
        )
    except Exception:  # noqa: BLE001 - formatting is cosmetic
        return query.strip()


def build_case(record: dict) -> tuple[dict, str | None]:
    tables, example = build_tables(record)
    for name, rows in EXTRA_ROWS.get(f"dl-{record['slug']}", {}).items():
        tables[name]["rows"] = tables[name]["rows"] + rows
    served = [name.lower() for name in record.get("served_tables") or []] or list(
        tables
    )
    runnable = bool(tables) and all(name in tables for name in served)
    query = FIXED_SOLUTIONS.get(f"dl-{record['slug']}", "").strip() or (
        record.get("solution_query") or ""
    )
    expected, ordered, problem = (None, False, "no reference query")
    if runnable and query:
        expected, ordered, problem = run_reference(query, tables)
    elif not runnable:
        problem = "no example input for " + ", ".join(
            n for n in served if n not in tables
        )
    if expected is not None and not expected["rows"]:
        # An empty answer on the example rows cannot tell a right query from a wrong one.
        expected, problem = None, "reference answer returns no rows on the example data"
    gradable = expected is not None
    if expected is None:
        expected = (
            {
                "columns": example["columns"],
                "rows": [[loose(v) for v in r] for r in example["rows"]],
            }
            if example
            else {"columns": [], "rows": []}
        )
    names = [name for name in served if name in tables] if runnable else []
    markdown = record["question_markdown"]
    first = next(
        (
            clean(block)
            for block in re.split(r"\n\s*\n", markdown)
            if block.strip() and not block.lstrip().startswith(("#", "|", "```"))
        ),
        record["title"],
    )
    hints = [
        blocks(hint["text"])
        for hint in record.get("hints") or []
        if not hint.get("runtimes") or "postgres" in hint["runtimes"]
    ]
    title = record["title"]
    return {
        "id": f"dl-{record['slug']}",
        "source": "datalemur",
        "difficulty": record.get("difficulty") or "Medium",
        "topic": topic(query),
        "tables": names,
        "table_data": {name: tables[name] for name in names},
        "minutes": MINUTES.get(record.get("difficulty"), 20),
        "reference": {
            "provider": "DataLemur",
            "company": record.get("company") or "DataLemur",
            "title": title,
            "url": record["url"],
        },
        "title": {"vi": title, "en": title},
        "prompt": {"vi": first, "en": first},
        "prompt_blocks": blocks(statement(markdown, drop_data=runnable)),
        "solution": pretty(query) if query else "",
        "explanation": {"vi": [], "en": []},
        "explanation_blocks": blocks(record.get("solution_markdown") or ""),
        "hints": {"vi": [], "en": []},
        "hint_blocks": hints,
        "ordered": ordered,
        "starter": f"SELECT *\nFROM {names[0]};" if names else "SELECT 1;",
        "expected": expected,
        "runnable": runnable,
        "gradable": gradable,
    }, problem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=LOCAL / "datalemur.json")
    parser.add_argument("--output", type=Path, default=LOCAL / "cases.json")
    args = parser.parse_args()
    records = [
        row
        for row in json.loads(args.input.read_text(encoding="utf-8"))["records"]
        if row.get("category") == "SQL" and row.get("status") == "downloaded"
    ]
    if not records or "solution_query" not in records[0]:
        parser.error(
            "Crawl first with: crawl_interview_sources.py --refresh --include-solutions"
        )
    cases, notes = [], []
    for record in records:
        case, problem = build_case(record)
        cases.append(case)
        if problem:
            notes.append(f"  {case['id']}: {problem}")
    order = {"Easy": 0, "Medium": 1, "Hard": 2}
    cases.sort(key=lambda case: order.get(case["difficulty"], 1))
    args.output.write_text(
        json.dumps({"schema_version": 1, "cases": cases}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    counts = Counter(
        "gradable"
        if case["gradable"]
        else "runnable"
        if case["runnable"]
        else "read-only"
        for case in cases
    )
    print(f"{len(cases)} local cases: {dict(counts)}; {args.output}")
    if notes:
        print("Not gradable against the reference answer:")
        print("\n".join(notes))


if __name__ == "__main__":
    main()
