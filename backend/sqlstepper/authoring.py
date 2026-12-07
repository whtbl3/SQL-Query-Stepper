"""Authoring SQL interview problems (spec 068): who may author, what a draft must hold, and the
files a saved draft becomes. Pure functions, so the checks can be tested without the server.

A problem is two entries: its case in `datasets/interview_cases/catalog.json` and its brief in
`datasets/interview_cases/briefs.json`. The reference answer's expected output is not written
here; `manage.sh interviews-init` computes it and stores it in the PostgreSQL state.
"""

import fcntl
import json
import os
import re
from contextlib import contextmanager
from datetime import UTC, date, datetime
from pathlib import Path

import yaml

from sqlstepper import auth, premium
from sqlstepper.interview_engines import OFFERED

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "datasets/interview_cases/catalog.json"
BRIEFS = ROOT / "datasets/interview_cases/briefs.json"
LANGUAGES = ("vi", "en")
DIFFICULTIES = ("Easy", "Medium", "Hard")
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
MINUTES = range(5, 61)


def is_author(account: auth.Account | None) -> bool:
    """The shared account (signed in as admin) or an owner's Google account (the emails in
    CHALKLINE_OWNER_EMAILS). The same rule as Premium's `always()`."""
    if account is None:
        return False
    if account.user_id is None:
        return True
    owners = premium._owner_emails()
    return bool(owners) and premium._email_of(account.user_id) in owners


def writes_enabled() -> bool:
    """Saving writes the repository's files: on the local machine only."""
    return os.environ.get("CHALKLINE_AUTHORING_WRITE") == "1"


def _bilingual(value, field: str, problems: list[str]) -> None:
    """A text in both languages: {"vi": "...", "en": "..."}."""
    if not isinstance(value, dict):
        problems.append(f"{field} must have both vi and en")
        return
    for language in LANGUAGES:
        text = value.get(language)
        if not (isinstance(text, str) and text.strip()):
            problems.append(f"{field}.{language} is missing")


def _lines(value, field: str, problems: list[str]) -> None:
    """A non-empty list of sentences, as a brief's goal or rules."""
    if not (
        isinstance(value, list) and value and all(isinstance(x, str) and x.strip() for x in value)
    ):
        problems.append(f"{field} must be a list of sentences")


def draft_problems(draft: dict, catalog_tables: dict, existing_ids: set[str]) -> list[str]:
    """Every reason the draft cannot be saved; an empty list means it can be checked and saved."""
    problems: list[str] = []
    if not isinstance(draft, dict):
        return ["the draft must be an object"]
    case_id = draft.get("id")
    if not isinstance(case_id, str) or not ID_PATTERN.match(case_id):
        problems.append("id: lowercase letters, digits and dashes, 3 to 64 characters")
    elif case_id in existing_ids:
        problems.append(f"id {case_id} is already used")
    _bilingual(draft.get("title"), "title", problems)
    _bilingual(draft.get("prompt"), "prompt", problems)
    brief = draft.get("brief")
    if not isinstance(brief, dict):
        problems.append("brief must have vi and en")
    else:
        for language in LANGUAGES:
            part = brief.get(language)
            if not isinstance(part, dict):
                problems.append(f"brief.{language} is missing")
                continue
            _lines(part.get("goal"), f"brief.{language}.goal", problems)
            _lines(part.get("rules"), f"brief.{language}.rules", problems)
            returns = part.get("returns")
            ok = (
                isinstance(returns, list)
                and returns
                and all(
                    isinstance(item, list)
                    and len(item) == 2
                    and all(isinstance(s, str) for s in item)
                    for item in returns
                )
            )
            if not ok:
                problems.append(f"brief.{language}.returns must list [column, description] pairs")
    if draft.get("starter") is not None and not isinstance(draft["starter"], str):
        problems.append("starter must be SQL text")
    if draft.get("difficulty") not in DIFFICULTIES:
        problems.append(f"difficulty must be one of {', '.join(DIFFICULTIES)}")
    if not isinstance(draft.get("minutes"), int) or draft["minutes"] not in MINUTES:
        problems.append("minutes must be a whole number from 5 to 60")
    if not isinstance(draft.get("topic"), str) or not draft["topic"].strip():
        problems.append("topic is missing")
    tables = draft.get("tables")
    data = draft.get("data") or {}
    if not isinstance(tables, list) or not tables or not all(isinstance(t, str) for t in tables):
        problems.append("choose at least one table")
    else:
        for name in tables:
            if name not in catalog_tables and name not in data:
                problems.append(f"table {name} is not in the data sets or in data")
        for name in data:
            if name not in tables:
                problems.append(f"data has {name}, which the tables list does not name")
    if not isinstance(draft.get("ordered"), bool):
        problems.append("ordered must be true or false (does the row order count?)")
    if not isinstance(draft.get("solution"), str) or not draft["solution"].strip():
        problems.append("solution is missing")
    solutions = draft.get("solutions")
    if solutions is not None:
        if not isinstance(solutions, dict):
            problems.append("solutions must be a mapping of engine names to code")
        else:
            for engine, code in solutions.items():
                if engine not in OFFERED:
                    problems.append(f"solutions.{engine}: choose {', '.join(OFFERED)}")
                elif not isinstance(code, str) or not code.strip() or len(code.strip()) > 16_384:
                    problems.append(
                        f"solutions.{engine}: provide code between 1 and 16384 characters"
                    )
    # The interview page reads hints[lang] and the solution view reads explanation: both are
    # required, or the saved problem breaks its page.
    for field in ("hints", "explanation"):
        value = draft.get(field)
        if not isinstance(value, dict):
            problems.append(f"{field} must have vi and en lists")
            continue
        for language in LANGUAGES:
            _lines(value.get(language), f"{field}.{language}", problems)
    reference = draft.get("reference")
    if reference is not None and not (
        isinstance(reference, dict)
        and set(reference) <= REFERENCE_KEYS
        and all(isinstance(v, str) for v in reference.values())
    ):
        problems.append(f"reference may hold only {', '.join(sorted(REFERENCE_KEYS))} (text)")
    forbid = draft.get("forbid")
    if forbid is not None:
        if not (isinstance(forbid, list) and all(isinstance(x, str) and x for x in forbid)):
            problems.append("forbid must be a list of patterns")
        else:
            for pattern in forbid:
                try:
                    re.compile(pattern)
                except re.error as error:
                    problems.append(f"forbid /{pattern}/ is not a valid pattern: {error}")
    names = set()
    for test in draft.get("tests") or ():
        name = test["name"]
        if name in names:
            problems.append(f"tests: the name {name!r} is used twice")
        names.add(name)
        if (
            isinstance(tables, list)
            and all(isinstance(t, str) for t in tables)
            and set(test["data"]) != set(tables)
        ):
            problems.append(
                f"tests.{name}: data must give every table in tables ({', '.join(tables)})"
            )
    return problems


def case_entry(draft: dict, test_outputs: list | None = None) -> dict:
    """The catalog case the draft becomes, in the shape the other cases have."""
    entry = {
        "id": draft["id"],
        "difficulty": draft["difficulty"],
        "topic": draft["topic"].strip(),
        "tables": list(draft["tables"]),
        "minutes": draft["minutes"],
        "title": {language: draft["title"][language].strip() for language in LANGUAGES},
        "prompt": {language: draft["prompt"][language].strip() for language in LANGUAGES},
        "solution": draft["solution"].strip() + "\n",
        "ordered": draft["ordered"],
        "starter": (draft.get("starter") or "SELECT *\nFROM " + draft["tables"][0] + ";").strip()
        + "\n",
    }
    entry["hints"] = {
        language: [text.strip() for text in draft["hints"][language]] for language in LANGUAGES
    }
    entry["explanation"] = {
        language: [text.strip() for text in draft["explanation"][language]]
        for language in LANGUAGES
    }
    entry["reference"] = {
        "provider": "Chalkline",
        "company": "",
        "title": entry["title"]["en"],
        "url": "",
        **(draft.get("reference") or {}),
    }
    if draft.get("solutions"):
        entry["solutions"] = {engine: code.strip() for engine, code in draft["solutions"].items()}
    if draft.get("data"):
        entry["table_data"] = draft["data"]
    if draft.get("forbid"):
        entry["forbid"] = list(draft["forbid"])
    if draft.get("tests"):
        # Each hidden test's expected rows come from the solution on DuckDB (check_draft), so
        # Submit works at once; interviews-init then recomputes them on PostgreSQL.
        outputs = {item["name"]: item for item in test_outputs or ()}
        entry["hidden_tests"] = [
            {
                "name": test["name"],
                "tables": test["data"],
                "expected": {
                    "columns": outputs[test["name"]]["columns"],
                    "rows": outputs[test["name"]]["rows"],
                },
            }
            for test in draft["tests"]
        ]
    return entry


def brief_entry(draft: dict) -> dict:
    return {
        language: {
            "goal": [text.strip() for text in draft["brief"][language]["goal"]],
            "returns": [
                [column.strip(), description.strip()]
                for column, description in draft["brief"][language]["returns"]
            ],
            "rules": [text.strip() for text in draft["brief"][language]["rules"]],
        }
        for language in LANGUAGES
    }


TOP_KEYS = frozenset(
    {
        "id", "title", "prompt", "brief", "difficulty", "minutes", "topic", "tables",
        "ordered", "starter", "solution", "hints", "explanation", "data",
        "reference", "tests", "forbid", "solutions",
    }
)  # fmt: skip
BRIEF_KEYS = frozenset({"goal", "returns", "rules"})
REFERENCE_KEYS = frozenset({"provider", "company", "title", "url"})
TEST_KEYS = frozenset({"name", "data"})


def from_document(doc) -> dict:
    """One problem file, read as the draft the checks take. A misspelt key is an error, not
    silently ignored; `returns` is a list of {column, description} mappings in the file."""
    if not isinstance(doc, dict):
        raise ValueError("the file must hold one problem: a mapping of keys")
    unknown = sorted(map(str, set(doc) - TOP_KEYS))
    if unknown:
        raise ValueError(f"unknown keys: {', '.join(unknown)}")
    for field in ("title", "prompt", "brief", "hints", "explanation"):
        value = doc.get(field)
        if isinstance(value, dict):
            for language in value:
                if language not in LANGUAGES:
                    raise ValueError(f"{field}.{language}: unknown language key")
    draft = {key: value for key, value in doc.items() if key not in ("brief", "data", "tests")}
    if doc.get("data") is not None:
        draft["data"] = _data(doc["data"])
    if doc.get("tests") is not None:
        draft["tests"] = _tests(doc["tests"])
    brief = doc.get("brief")
    if brief is not None and not isinstance(brief, dict):
        raise ValueError("brief must have vi and en")
    if isinstance(brief, dict):
        converted = {}
        for language, part in brief.items():
            if not isinstance(part, dict):
                converted[language] = part
                continue
            unknown_brief = sorted(map(str, set(part) - BRIEF_KEYS))
            if unknown_brief:
                raise ValueError(f"brief.{language}: unknown keys {', '.join(unknown_brief)}")
            returns = part.get("returns")
            if isinstance(returns, list):
                pairs = []
                for item in returns:
                    if not (
                        isinstance(item, dict)
                        and set(item) == {"column", "description"}
                        and all(isinstance(v, str) and v.strip() for v in item.values())
                    ):
                        raise ValueError(
                            f"brief.{language}.returns: each item needs column and description"
                        )
                    pairs.append([str(item["column"]), str(item["description"])])
                part = {**part, "returns": pairs}
            converted[language] = part
        draft["brief"] = converted
    return draft


def _tests(value) -> list:
    """Hidden tests: [{name, data}], data shaped as the sample data; a table may be empty."""
    if not isinstance(value, list):
        raise ValueError("tests must be a list of {name, data}")
    for index, test in enumerate(value):
        if not (isinstance(test, dict) and set(test) == TEST_KEYS):
            raise ValueError(f"tests[{index}] needs name and data")
        if not (isinstance(test["name"], str) and test["name"].strip()):
            raise ValueError(f"tests[{index}].name is missing")
        _data(test["data"], allow_empty=True, field=f"tests.{test['name']}")
    return value


def _data(value, allow_empty: bool = False, field: str = "data") -> dict:
    """The sample data written in the file: {table: {columns: [[name, type]], rows: [[...]]}}.
    Every row has one value per column."""
    if not isinstance(value, dict):
        raise ValueError(f"{field} must map table names to columns and rows")
    for name, table in value.items():
        if not isinstance(name, str):
            raise ValueError(f"{field} needs text table names")
        if not (isinstance(table, dict) and set(table) == {"columns", "rows"}):
            raise ValueError(f"{field}.{name} needs columns and rows")
        columns = table["columns"]
        if not (
            isinstance(columns, list)
            and columns
            and all(
                isinstance(item, list) and len(item) == 2 and all(isinstance(x, str) for x in item)
                for item in columns
            )
        ):
            raise ValueError(f"{field}.{name}.columns must be [name, type] pairs")
        rows = table["rows"]
        if not isinstance(rows, list) or not (rows or allow_empty):
            raise ValueError(f"{field}.{name}.rows must list at least one row")
        for row in rows:
            if not (isinstance(row, list) and len(row) == len(columns)):
                raise ValueError(f"{field}.{name}: every row needs {len(columns)} values")
            for index, cell in enumerate(row):
                if isinstance(cell, date):
                    row[index] = cell.isoformat()
                elif cell is not None and not isinstance(cell, (str, int, float, bool)):
                    raise ValueError(f"{field}.{name}.rows: each cell must be a scalar value")
    return value


def load_file(path: Path) -> dict:
    """Read a problem's YAML file. Raises ValueError with the reason for a file that is not one."""
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise ValueError(f"not valid YAML: {error}") from error
    return from_document(doc)


YAML_DIR = ROOT / "datasets/interview_cases/authoring/sql"


@contextmanager
def publication_lock():
    """Serialize local catalog writers across CLI and HTTP processes."""
    handle = os.open(YAML_DIR, os.O_RDONLY)
    try:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield
    finally:
        os.close(handle)


def _append(path: Path, key: str, item_key: str, entry_id: str, value) -> None:
    """Add one entry to a JSON file, keeping its layout (two-space indent, UTF-8)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    container = data[key]
    if isinstance(container, list):
        container.append(value)
    else:
        container[entry_id] = value
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def write_draft(draft: dict, test_outputs: list | None = None) -> None:
    """Append the case and the brief. The caller has checked the draft and the write switch;
    test_outputs are check_draft's "tests" (the solution's rows on each hidden test)."""
    _append(BRIEFS, "briefs", "id", draft["id"], brief_entry(draft))
    case = case_entry(draft, test_outputs)
    case["published_at"] = datetime.now(UTC).isoformat()
    _append(CATALOG, "cases", "id", draft["id"], case)
