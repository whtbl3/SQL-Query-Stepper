"""Server-only Coding Practice grading by Expected Output on the real seeded PostgreSQL.

The private reference SQL is executed against the live dataset on every grade; no expected
rows are stored. The learner's SQL goes through the same policy/read-only runner as the
Practice editor. The browser only receives status and a short message.
"""

import json
import threading
import time
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Literal

import psycopg2
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from sqlstepper.content_system import ROOT, unique_json
from sqlstepper.pg_runner import RunnerError, cell, connection_options, execute_query
from sqlstepper.quiz_grading import GradingError
from sqlstepper.solution_text import explain

GRADING_DIR = ROOT / "private" / "grading" / "sql"
SEED_MANIFEST = ROOT / "datasets" / "sales_orders_v1" / "SEED_MANIFEST.json"
GRADING_ROWS = 2000
FINGERPRINT_TTL = 300
_fingerprint_lock = threading.Lock()
_fingerprint_seen: dict[str, float] = {}

FINGERPRINT_SQL = (
    "SELECT md5(concat_ws('|',"
    + ",".join(
        f"(SELECT COALESCE(string_agg(to_jsonb(t)::text,'|' ORDER BY to_jsonb(t)::text "
        f"COLLATE \"C\"),'') FROM sales_orders_v1.{table} t)"
        for table in (
            "customers",
            "stores",
            "employees",
            "categories",
            "products",
            "vendors",
            "product_vendors",
            "orders",
            "order_items",
            "payments",
        )
    )
    + "))"
)


class ExpectedOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    mode: Literal["execute_reference_sql"]
    dataset_id: str
    dataset_revision: int
    verify_seed_checksum_before_grading: bool
    columns: list[str]
    compare_rows: Literal["multiset", "ordered"]


class Reference(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson_id: str
    reference_sql: str = Field(min_length=1)
    expected_columns: list[str]
    order_sensitive: bool
    expected_output: ExpectedOutput
    note: str = ""


class ReferenceFile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    schema_version: Literal[1]
    dataset_id: str
    dataset_revision: int
    purpose: str
    exercises: dict[str, Reference]


def load_references(directory: Path = GRADING_DIR) -> dict[str, tuple[ReferenceFile, Reference]]:
    found: dict[str, tuple[ReferenceFile, Reference]] = {}
    try:
        for path in sorted(directory.glob("exercise-reference*.json")):
            file = ReferenceFile.model_validate(
                json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json)
            )
            for exercise_id, reference in file.exercises.items():
                if exercise_id in found:
                    raise ValueError(f"duplicate reference {exercise_id}")
                if (
                    reference.expected_output.columns != reference.expected_columns
                    or reference.expected_output.compare_rows
                    != ("ordered" if reference.order_sensitive else "multiset")
                    or reference.expected_output.dataset_id != file.dataset_id
                    or reference.expected_output.dataset_revision != file.dataset_revision
                ):
                    raise ValueError(f"inconsistent reference {exercise_id}")
                found[exercise_id] = (file, reference)
    except (OSError, ValueError, ValidationError) as error:
        raise GradingError(
            "GRADING_DATA_INVALID", "The exercise grading data is not valid.", 503
        ) from error
    return found


def verify_seed(dataset_id: str, revision: int) -> None:
    """Refuse to grade unless the live tables still match the pinned seed fingerprint."""
    manifest = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
    if manifest["dataset_id"] != dataset_id or manifest["seed_revision"] != revision:
        raise GradingError(
            "SEED_MISMATCH", "The grading dataset does not match the confirmed seed.", 503
        )
    with _fingerprint_lock:
        checked = _fingerprint_seen.get(dataset_id)
        if checked and time.monotonic() - checked < FINGERPRINT_TTL:
            return
        try:
            with psycopg2.connect(**connection_options()) as connection:
                connection.set_session(readonly=True)
                with connection.cursor() as cursor:
                    cursor.execute(FINGERPRINT_SQL)
                    actual = cursor.fetchone()[0]
        except psycopg2.Error:
            raise GradingError(
                "RUNNER_UNAVAILABLE", "Could not verify the grading dataset.", 503
            ) from None
        if actual != manifest["expected_baseline_fingerprint"]:
            _fingerprint_seen.pop(dataset_id, None)
            raise GradingError(
                "SEED_MISMATCH", "The dataset differs from the confirmed seed revision.", 503
            )
        _fingerprint_seen[dataset_id] = time.monotonic()


def _norm(value):
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, (int, float, Decimal)):
        number = Decimal(str(value))
        return number.normalize() if number.is_finite() else str(number)
    return value


def _key(row):
    return tuple(_norm(value) for value in row)


def compare(student: dict, expected: dict, reference: Reference) -> tuple[bool, str]:
    wanted = [column.lower() for column in reference.expected_columns]
    got = [column.lower() for column in student["columns"]]
    if got != wanted:
        return False, (
            f"The result columns are not right. Expected exactly {len(wanted)} columns, in order: "
            f"{', '.join(reference.expected_columns)}."
        )
    mine = [_key(row) for row in student["rows"]]
    target = [_key(row) for row in expected["rows"]]
    if len(mine) != len(target):
        return False, f"Wrong row count: your result has {len(mine)} rows, expected {len(target)}."
    if reference.order_sensitive:
        if mine != target:
            same_set = Counter(mine) == Counter(target)
            return False, (
                "All the rows are there but in the wrong order; check ORDER BY."
                if same_set
                else "The rows' values do not match the expected result."
            )
    elif Counter(mine) != Counter(target):
        return False, "The rows' values do not match the expected result."
    return True, "Correct. The result matches the expected result on the real data."


def grade_exercise(
    index: dict,
    references: dict[str, tuple[ReferenceFile, Reference]],
    lesson_id: str,
    exercise_id: str,
    sql: str,
    allow_draft: bool = False,
) -> dict[str, str]:
    lesson = next((item for item in index["lessons"] if item["id"] == lesson_id), None)
    if not lesson or (lesson["status"] != "published" and not allow_draft):
        raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
    exercise = next((item for item in lesson["exercises"] if item["id"] == exercise_id), None)
    if not exercise:
        raise GradingError("EXERCISE_NOT_FOUND", "Exercise not found.", 404)
    if exercise["type"] != "sql_read_only":
        raise GradingError(
            "WORKSPACE_UNAVAILABLE", "This exercise is not graded automatically yet.", 422
        )
    entry = references.get(exercise_id)
    if not entry or entry[1].lesson_id != lesson_id:
        raise GradingError("GRADING_UNAVAILABLE", "This exercise has no grading data yet.", 404)
    file, reference = entry
    verify_seed(file.dataset_id, file.dataset_revision)
    tables = exercise["allowed_tables"]
    try:
        expected = execute_query(reference.reference_sql, tables, max_rows=GRADING_ROWS, raw=True)
    except RunnerError as error:
        raise GradingError(
            "GRADING_DATA_INVALID", "The reference query did not run.", 503
        ) from error
    if expected["truncated"]:
        raise GradingError(
            "GRADING_DATA_INVALID", "The reference result exceeds the grading limit.", 503
        )
    try:
        student = execute_query(sql, tables, max_rows=GRADING_ROWS, raw=True)
    except RunnerError as error:
        if error.kind == "system":
            # Database, connection or analyser fault: not the learner's SQL, so never "incorrect".
            raise GradingError(error.code, error.message, error.status) from error
        message = f"The query did not run: {error.message}"
        if error.hint:
            message += f" What to check: {error.hint}"
        return {"status": "incorrect", "message": message}
    if student["truncated"]:
        return {
            "status": "incorrect",
            "message": f"The result is too large (over {GRADING_ROWS} rows) to compare.",
        }
    ok, message = compare(student, expected, reference)
    return {"status": "correct" if ok else "incorrect", "message": message}


def expected_output(
    index: dict,
    references: dict[str, tuple[ReferenceFile, Reference]],
    lesson_id: str,
    exercise_id: str,
    allow_draft: bool = False,
    shown: int = 50,
) -> dict:
    """The Expected Output a learner is graded against: columns, the first rows and the row
    count of the reference run on the real seed. The reference SQL itself is never returned."""
    lesson = next((item for item in index["lessons"] if item["id"] == lesson_id), None)
    if not lesson or (lesson["status"] != "published" and not allow_draft):
        raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
    exercise = next((item for item in lesson["exercises"] if item["id"] == exercise_id), None)
    if not exercise:
        raise GradingError("EXERCISE_NOT_FOUND", "Exercise not found.", 404)
    entry = references.get(exercise_id)
    if exercise["type"] != "sql_read_only" or not entry or entry[1].lesson_id != lesson_id:
        raise GradingError("GRADING_UNAVAILABLE", "This exercise has no expected result yet.", 404)
    file, reference = entry
    verify_seed(file.dataset_id, file.dataset_revision)
    try:
        result = execute_query(
            reference.reference_sql, exercise["allowed_tables"], max_rows=GRADING_ROWS, raw=True
        )
    except RunnerError as error:
        raise GradingError(
            "GRADING_DATA_INVALID", "The reference query did not run.", 503
        ) from error
    if result["truncated"]:
        raise GradingError(
            "GRADING_DATA_INVALID", "The reference result exceeds the grading limit.", 503
        )
    return {
        "columns": result["columns"],
        "rows": [[cell(value) for value in row] for row in result["rows"][:shown]],
        "row_count": len(result["rows"]),
        "ordered": reference.order_sensitive,
    }


def solution(
    index: dict,
    references: dict[str, tuple[ReferenceFile, Reference]],
    lesson_id: str,
    exercise_id: str,
    allow_draft: bool = False,
) -> dict:
    """The reference SQL, only when the learner asks to see the answer. Nothing else of the
    private key (its notes, its comparison rules) leaves the server."""
    lesson = next((item for item in index["lessons"] if item["id"] == lesson_id), None)
    if not lesson or (lesson["status"] != "published" and not allow_draft):
        raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
    exercise = next((item for item in lesson["exercises"] if item["id"] == exercise_id), None)
    if not exercise:
        raise GradingError("EXERCISE_NOT_FOUND", "Exercise not found.", 404)
    entry = references.get(exercise_id)
    if exercise["type"] != "sql_read_only" or not entry or entry[1].lesson_id != lesson_id:
        raise GradingError("GRADING_UNAVAILABLE", "This exercise has no answer yet.", 404)
    reference = entry[1]
    sql = reference.reference_sql.strip()
    explanation = explain(sql) or {"summary": None, "steps": []}
    columns = ", ".join(f"`{c}`" for c in reference.expected_columns)
    explanation["output"] = (
        f"The result has {len(reference.expected_columns)} columns {columns}"
        + (
            ", in the row order ORDER BY sets."
            if reference.order_sensitive
            else "; the row order does not matter."
        )
    )
    return {"sql": sql, "explanation": explanation}
