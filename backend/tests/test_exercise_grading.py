"""Coding Practice grading by Expected Output on the real seeded PostgreSQL.

Needs the native Chalkline PostgreSQL + provisioned reader (see test_pg_live.py):
CHALKLINE_TEST_POSTGRES=1 uv run pytest -q tests/test_exercise_grading.py
Reference-file consistency tests need no database and always run.
"""

import json
import os
import socket
import subprocess
import sys
import time

import httpx
import pytest
import sqlglot

from sqlstepper import exercise_grading
from sqlstepper.content_system import load_content
from sqlstepper.exercise_grading import GRADING_DIR, grade_exercise, load_references
from sqlstepper.quiz_grading import GradingError

LIVE = pytest.mark.skipif(
    os.environ.get("CHALKLINE_TEST_POSTGRES") != "1",
    reason="Requires native host PostgreSQL and provisioned reader; explicitly opt in",
)


def exercises():
    index, _ = load_content()
    return index, {e["id"]: (lesson, e) for lesson in index["lessons"] for e in lesson["exercises"]}


def test_every_exercise_of_bai_03_to_11_has_a_private_reference():
    index, by_id = exercises()
    refs = load_references()
    graded = {
        eid
        for eid, (lesson, exercise) in by_id.items()
        # SQL exercises; a choice exercise's key sits with the lesson's quiz keys.
        # Every file lesson from Bài 03 on (Bài 01-02 and the pilots have no SQL grading).
        if lesson["id"]
        not in {
            "sql-basic-database-la-gi",
            "sql-basic-bang-khoa-quan-he",
            "sql-pilot-select",
            "sql-pilot-where",
        }
        and exercise["type"].startswith("sql_")
    }
    assert graded and graded == set(refs)
    for eid, (_file, ref) in refs.items():
        lesson, exercise = by_id[eid]
        assert ref.lesson_id == lesson["id"]
        assert exercise["type"] == "sql_read_only"
        assert exercise["validation"]["mode"] == "result"
        assert not any(
            word in json.dumps(exercise).lower() for word in ("reference_sql", "expected_output")
        )
    assert "reference_sql" not in json.dumps(index)


def test_reference_sql_never_uses_a_products_price_column():
    import re

    _index, by_id = exercises()
    for eid, (_file, ref) in load_references().items():
        if "products" in by_id[eid][1]["allowed_tables"]:
            assert not re.search(r"(?<![_\w])price(?![_\w])", ref.reference_sql), ref.reference_sql


def test_bad_reference_file_is_rejected(tmp_path):
    (tmp_path / "exercise-reference-x.json").write_text('{"schema_version": 1}')
    with pytest.raises(GradingError) as error:
        load_references(tmp_path)
    assert error.value.code == "GRADING_DATA_INVALID"


def test_grader_refuses_unknown_lesson_exercise_and_draft():
    index, _ = exercises()
    refs = load_references()
    with pytest.raises(GradingError) as lesson:
        grade_exercise(index, refs, "missing", "x", "SELECT 1")
    assert lesson.value.status == 404
    with pytest.raises(GradingError) as exercise:
        grade_exercise(index, refs, "sql-basic-where", "nope", "SELECT 1")
    assert exercise.value.code == "EXERCISE_NOT_FOUND"
    with pytest.raises(GradingError) as no_reference:
        grade_exercise(index, refs, "sql-pilot-select", "sql-ex-select", "SELECT 1")
    assert no_reference.value.code == "GRADING_UNAVAILABLE"
    # An exercise of another lesson cannot be graded under this lesson's ID.
    with pytest.raises(GradingError):
        grade_exercise(index, refs, "sql-basic-where", "sql-basic-04-ex-01", "SELECT 1")


def test_compare_is_column_row_count_and_order_aware():
    ref = exercise_grading.Reference.model_validate(
        {
            "lesson_id": "l",
            "reference_sql": "SELECT 1",
            "expected_columns": ["a", "b"],
            "order_sensitive": True,
            "expected_output": {
                "mode": "execute_reference_sql",
                "dataset_id": "d",
                "dataset_revision": 1,
                "verify_seed_checksum_before_grading": True,
                "columns": ["a", "b"],
                "compare_rows": "ordered",
            },
        }
    )
    from decimal import Decimal

    want = {"columns": ["a", "b"], "rows": [[1, Decimal("2.50")], [2, None]]}
    same = {"columns": ["A", "b"], "rows": [[1, 2.5], [2, None]]}
    assert exercise_grading.compare(same, want, ref)[0]
    swapped = {"columns": ["a", "b"], "rows": [[2, None], [1, Decimal("2.5")]]}
    assert "wrong order" in exercise_grading.compare(swapped, want, ref)[1]
    assert (
        "columns are not right"
        in exercise_grading.compare({"columns": ["b", "a"], "rows": []}, want, ref)[1]
    )
    assert (
        "Wrong row count"
        in exercise_grading.compare({"columns": ["a", "b"], "rows": []}, want, ref)[1]
    )
    unordered = ref.model_copy(update={"order_sensitive": False})
    assert exercise_grading.compare(swapped, want, unordered)[0]


@LIVE
def test_every_reference_grades_itself_correct_on_the_real_seed():
    index, _ = exercises()
    refs = load_references()
    assert len(refs) == 39 + 9 + 9 + 37 + 11
    for eid, (_file, ref) in refs.items():
        result = grade_exercise(index, refs, ref.lesson_id, eid, ref.reference_sql)
        assert result["status"] == "correct", (eid, result)


@LIVE
def test_wrong_answers_are_incorrect_with_a_reason():
    index, _ = exercises()
    refs = load_references()
    run = lambda sql: grade_exercise(  # noqa: E731
        index, refs, "sql-basic-select-from", "sql-basic-04-ex-01", sql
    )
    assert (
        "Wrong row count"
        in run("SELECT customer_id, name FROM customers WHERE customer_id < 5")["message"]
    )
    assert "columns are not right" in run("SELECT name, customer_id FROM customers")["message"]
    assert "chưa chạy được" in run("SELECT customer_id, nme FROM customers")["message"]
    assert "chưa chạy được" in run("SELECT price FROM products")["message"]
    assert run("DELETE FROM customers")["status"] == "incorrect"
    # Spaces/case/aliasing of the same answer still match: grading is by output, not text.
    assert run("select   CUSTOMER_ID,name from customers order by name desc")["status"] == "correct"


@LIVE
def test_seed_drift_blocks_grading(monkeypatch):
    index, _ = exercises()
    refs = load_references()
    monkeypatch.setattr(exercise_grading, "_fingerprint_seen", {})
    monkeypatch.setattr(
        exercise_grading,
        "SEED_MANIFEST",
        GRADING_DIR / "missing.json",
    )
    with pytest.raises(OSError):
        grade_exercise(index, refs, "sql-basic-select-from", "sql-basic-04-ex-01", "SELECT 1")


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@LIVE
def test_quiz_and_exercise_grading_over_a_real_http_socket():
    port = free_port()
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "sqlstepper.app:app",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        env={**os.environ},
    )
    try:
        base = f"http://127.0.0.1:{port}"
        for _ in range(100):
            try:
                if httpx.get(f"{base}/api/content/quiz/grade", timeout=1).status_code:
                    break
            except httpx.HTTPError:
                time.sleep(0.1)
        quiz = {"lesson_id": "sql-basic-where", "quiz_id": "sql-basic-05-quiz-01"}
        right = httpx.post(f"{base}/api/content/quiz/grade", json={**quiz, "option_ids": ["b"]})
        wrong = httpx.post(f"{base}/api/content/quiz/grade", json={**quiz, "option_ids": ["a"]})
        assert right.json()["status"] == "correct"
        assert wrong.json()["status"] == "incorrect"
        ex = {"lesson_id": "sql-basic-select-from", "exercise_id": "sql-basic-04-ex-01"}
        ok = httpx.post(
            f"{base}/api/content/exercise/grade",
            json={**ex, "sql": "SELECT customer_id, name FROM customers"},
            timeout=20,
        )
        bad = httpx.post(
            f"{base}/api/content/exercise/grade",
            json={**ex, "sql": "SELECT customer_id, name FROM customers LIMIT 3"},
            timeout=20,
        )
        assert ok.status_code == bad.status_code == 200
        assert ok.json()["status"] == "correct"
        assert bad.json()["status"] == "incorrect"
        for text in (ok.text, bad.text, right.text, wrong.text):
            assert "reference_sql" not in text and "correct_option_id" not in text
        assert (
            httpx.post(
                f"{base}/api/content/exercise/grade", json={**ex, "sql": "x", "extra": 1}
            ).status_code
            == 422
        )
        assert (
            httpx.post(
                f"{base}/api/content/exercise/grade",
                json={**ex, "sql": "SELECT 1", "preview": True},
            ).status_code
            == 404
        )
    finally:
        server.terminate()
        server.wait(10)


# The lesson (by number) that first teaches each piece of SQL; an exercise of lesson N may use
# only what lessons 04..N teach.
TAUGHT_IN = {
    r"\bAS\b": 4,
    r"\bWHERE\b": 5,
    r"\bAND\b": 5,
    r"\bOR\b": 5,
    r"\bIS (NOT )?NULL\b": 5,
    r"\bORDER BY\b": 6,
    r"\bLIMIT\b": 6,
    r"\bOFFSET\b": 6,
    r"\bNULLS (FIRST|LAST)\b": 6,
    r"\bDISTINCT\b": 7,
    r"\b(NOT )?IN\s*\(": 8,
    r"\bBETWEEN\b": 8,
    r"\bI?LIKE\b": 8,
    r"\b(LOWER|UPPER|TRIM|LENGTH|ROUND|COALESCE)\s*\(": 9,
    r"\b(COUNT|SUM|AVG|MIN|MAX)\s*\(": 10,
    r"\bGROUP BY\b": 11,
    r"\bHAVING\b": 11,
}


def graded_exercises():
    import re

    _index, by_id = exercises()
    refs = load_references()
    for eid, (_file, ref) in refs.items():
        _lesson, exercise = by_id[eid]
        match = re.match(r"sql-(basic|intermediate)-(\d\d)-", eid)
        if not match:
            continue
        level, number = match.groups()
        # Intermediate comes after all 18 Basic lessons, so everything Basic teaches is known.
        yield eid, int(number) + (18 if level == "intermediate" else 0), exercise, ref


def test_exercises_only_ask_for_sql_already_taught():
    import re

    for eid, number, exercise, ref in graded_exercises():
        for pattern, taught in TAUGHT_IN.items():
            for label, text in (
                ("reference", ref.reference_sql),
                ("instructions", exercise["instructions"]),
                ("hints", " ".join(exercise["hints"])),
            ):
                found = re.search(pattern, text, re.I if label != "reference" else 0)
                if label == "reference":
                    assert not found or taught <= number, (eid, label, pattern)


def test_bai_05_never_requires_ordering_limiting_or_distinct():
    import re

    forbidden = r"\b(ORDER BY|LIMIT|OFFSET|DISTINCT|NULLS)\b"
    for eid, number, exercise, ref in graded_exercises():
        if number != 5:
            continue
        for text in (
            ref.reference_sql,
            exercise["instructions"],
            exercise["starter_code"],
            " ".join(exercise["hints"]),
        ):
            assert not re.search(forbidden, text, re.I), (eid, text)
        assert ref.order_sensitive is False, eid


def test_every_exercise_has_context_task_two_hints_and_a_useful_starter():
    import re

    for eid, number, exercise, _ref in graded_exercises():
        assert exercise["instructions"].startswith("Bối cảnh: "), eid
        assert "\nNhiệm vụ: " in exercise["instructions"], eid
        # Bài 03-11's rewrite asked for two hints; the content handoff allows 1-2 from Bài 12.
        assert len(exercise["hints"]) >= (2 if number <= 11 else 1), eid
        if number > 11:
            continue  # Bài 03–11's rewrite rule; later starters may narrow the rows shown.
        starter = exercise["starter_code"]
        assert re.fullmatch(r"SELECT [^;]+\nFROM \w+(\nORDER BY \w+ (ASC|DESC))?;", starter), (
            eid,
            starter,
        )


def test_bai_05_customer_starter_is_the_specified_runnable_query():
    _index, by_id = exercises()
    assert (
        by_id["sql-basic-05-ex-01"][1]["starter_code"]
        == "SELECT customer_id, name, email\nFROM customers;"
    )


@LIVE
def test_starters_run_without_error_and_are_not_already_the_answer():
    index, _ = exercises()
    refs = load_references()
    for eid, _number, exercise, ref in graded_exercises():
        result = grade_exercise(index, refs, ref.lesson_id, eid, exercise["starter_code"])
        assert result["status"] == "incorrect", (eid, "starter already correct")
        assert "chưa chạy được" not in result["message"], (eid, result)


@LIVE
def test_expected_output_shows_rows_without_the_reference_sql():
    index, _ = exercises()
    refs = load_references()
    out = exercise_grading.expected_output(index, refs, "sql-basic-where", "sql-basic-05-ex-02")
    assert out["columns"] == ["product_id", "unit_price"]
    assert out["row_count"] == 7 and len(out["rows"]) == 7 and out["ordered"] is False
    assert "SELECT" not in json.dumps(out) and "reference" not in json.dumps(out)
    with pytest.raises(GradingError) as pilot:
        exercise_grading.expected_output(index, refs, "sql-pilot-select", "sql-ex-select")
    assert pilot.value.status == 404


def test_solution_is_the_reference_sql_alone_and_only_for_real_exercises():
    index, _ = exercises()
    refs = load_references()
    out = exercise_grading.solution(index, refs, "sql-basic-where", "sql-basic-05-ex-02")
    assert set(out) == {"sql", "explanation"} and out["sql"].upper().startswith("SELECT")
    clauses = [step["clause"] for step in out["explanation"]["steps"]]
    assert (
        clauses[0] == "FROM"
        and "WHERE" in clauses
        and clauses.index("WHERE") < clauses.index("SELECT")
    )
    assert "`product_id`" in out["explanation"]["output"]
    assert out["sql"] == refs["sql-basic-05-ex-02"][1].reference_sql.strip()
    for lesson, exercise in [("sql-pilot-select", "sql-ex-select"), ("nope", "x")]:
        with pytest.raises(GradingError) as missing:
            exercise_grading.solution(index, refs, lesson, exercise)
        assert missing.value.status == 404


@LIVE
def test_errors_name_whose_fault_and_what_to_check():
    index, _ = exercises()
    refs = load_references()

    def run(sql):
        return grade_exercise(index, refs, "sql-basic-where", "sql-basic-05-ex-02", sql)["message"]

    assert "unit_price, không phải price" in run("SELECT product_id, price FROM products")
    assert "Lỗi cú pháp SQL" in run("SELECT product_id unit_price FROM products WHERE")
    assert "dấu nháy" in run("SELECT product_id, unit_price FROM products WHERE x = 'abc")
    assert "không được dùng trong bài này" in run("SELECT order_id FROM orders")
    assert "Gợi ý:" in run("SELECT nope FROM products")
    assert "Chỉ hỗ trợ đúng một câu SELECT" in run("DELETE FROM products")


@LIVE
def test_a_database_outage_is_a_system_error_not_a_wrong_answer(monkeypatch):
    index, _ = exercises()
    refs = load_references()
    monkeypatch.setenv(
        "CHALKLINE_RUNNER_DSN", "host=127.0.0.1 port=1 dbname=x user=chalkline_reader"
    )
    monkeypatch.setattr(
        exercise_grading, "_fingerprint_seen", {"sales_orders_v1": time.monotonic()}
    )
    with pytest.raises(GradingError) as outage:
        grade_exercise(index, refs, "sql-basic-where", "sql-basic-05-ex-02", "SELECT 1")
    assert outage.value.status >= 500


def test_explanation_follows_the_run_order_of_every_reference():
    from sqlstepper.solution_text import explain

    order = [
        "FROM",
        "JOIN",
        "LEFT JOIN",
        "RIGHT JOIN",
        "FULL JOIN",
        "WHERE",
        "GROUP BY",
        "HAVING",
        "SELECT",
        "ORDER BY",
        "OFFSET",
        "LIMIT",
    ]
    for exercise_id, (_file, reference) in load_references().items():
        out = explain(reference.reference_sql)
        if out is None:
            # Only a single SELECT is explained; a set operation (UNION, ...) gets none.
            assert isinstance(
                sqlglot.parse_one(reference.reference_sql, read="postgres"),
                sqlglot.exp.SetOperation,
            ), exercise_id
            continue
        clauses = [step["clause"] for step in out["steps"]]
        assert clauses == sorted(clauses, key=order.index), (exercise_id, clauses)
        assert all(step["text"] for step in out["steps"]), exercise_id
