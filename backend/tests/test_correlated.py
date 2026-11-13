"""Correlated subqueries (spec 010): run once per outer row, shown where the query needs it."""

import pytest

from sqlstepper.errors import StepError, UnsupportedFeature
from sqlstepper.steps import build_steps

EXISTS = (
    "SELECT name FROM customers c WHERE EXISTS "
    "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)"
)
SUB = "subquery 1 (WHERE)"


def scopes(steps) -> list[str | None]:
    seen: list[str | None] = []
    for s in steps:
        if not seen or seen[-1] != s.scope:
            seen.append(s.scope)
    return seen


def group(steps, scope):
    return [s for s in steps if s.scope == scope]


def test_group_sits_before_the_step_that_uses_it(engine):
    steps = build_steps(engine, EXISTS)
    assert scopes(steps) == [None, SUB, None]
    assert [s.kind for s in steps if s.scope is None] == ["from", "where", "select"]


def test_answers_for_every_outer_row(engine):
    answers = group(build_steps(engine, EXISTS), SUB)[0]
    assert answers.kind == "per_row"
    assert answers.columns == ["customer_id", "name", "subquery 1"]
    assert [r[-1] for r in answers.rows] == [2, 1, 1, 0]
    assert answers.detail["outer_columns"] == ["customer_id"]
    assert answers.detail["outer_refs"] == ["c.customer_id"]
    assert answers.detail["chosen"] == 0
    assert answers.detail["input_count"] == 4


def test_steps_for_the_chosen_outer_row(engine):
    inner = group(build_steps(engine, EXISTS), SUB)[1:]
    assert [s.kind for s in inner] == ["from", "where", "select"]
    assert inner[1].label == "WHERE o.customer_id = 1"
    assert "c.customer_id = 1 lấy từ dòng ngoài #1" in inner[0].detail["notes"]
    chosen = group(build_steps(engine, EXISTS, outer_rows={1: 3}), SUB)
    assert chosen[0].detail["chosen"] == 3
    assert chosen[2].label == "WHERE o.customer_id = 4"


def test_reasons_use_each_rows_answer(engine):
    steps = build_steps(engine, EXISTS)
    where = next(s for s in steps if s.kind == "where" and s.scope is None)
    assert where.label == "WHERE EXISTS(subquery 1)"
    assert where.reasons[0] == "subquery 1 trả về 2 dòng với dòng này, nên EXISTS là TRUE"
    assert where.reasons[3] == "subquery 1 không trả về dòng nào với dòng này, nên EXISTS là FALSE"


def test_scalar_reasons(engine):
    steps = build_steps(
        engine,
        "SELECT order_id, amount FROM payments p WHERE amount >= "
        "(SELECT MAX(amount) FROM payments q WHERE q.order_id = p.order_id)",
    )
    where = next(s for s in steps if s.kind == "where" and s.scope is None)
    assert where.reasons[0] == "20.5 >= subquery 1 (20.5 với dòng này) là TRUE"
    assert where.reasons[1] == "5 >= subquery 1 (20.5 với dòng này) là FALSE"


def test_in_reasons(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers c WHERE 'Completed' IN "
        "(SELECT status FROM orders o WHERE o.customer_id = c.customer_id)",
    )
    where = next(s for s in steps if s.kind == "where" and s.scope is None)
    assert where.reasons[1] == (
        "'Completed' không có trong subquery 1 ('Cancelled') với dòng này, nên IN là FALSE"
    )
    assert where.reasons[3] == "subquery 1 không trả về dòng nào với dòng này, nên IN là FALSE"


def test_correlated_subquery_in_select(engine):
    steps = build_steps(
        engine,
        "SELECT name, (SELECT COUNT(*) FROM orders o WHERE o.customer_id = c.customer_id) AS n "
        "FROM customers c",
    )
    assert scopes(steps) == [None, "subquery 1 (SELECT)", None]
    assert [s.kind for s in steps if s.scope is None] == ["from", "select"]
    assert [r[1] for r in steps[-1].rows] == [2, 1, 1, 0]
    assert any("chạy một lần cho mỗi dòng" in n for n in steps[-1].detail["notes"])


def test_unqualified_outer_reference(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE EXISTS "
        "(SELECT 1 FROM payments WHERE order_id = customer_id)",
    )
    answers = group(steps, SUB)[0]
    assert answers.detail["outer_refs"] == ["customer_id"]
    assert group(steps, SUB)[2].label == "WHERE order_id = 1"


def test_correlated_inside_a_cte(engine):
    steps = build_steps(
        engine,
        "WITH active AS (SELECT * FROM customers c WHERE EXISTS "
        "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)) SELECT name FROM active",
    )
    assert scopes(steps) == ["active", SUB, "active", None]


def test_scalar_with_many_rows_names_the_outer_row(engine):
    with pytest.raises(StepError, match=r"subquery 1 trả về 2 dòng với dòng ngoài #1 \("):
        build_steps(
            engine,
            "SELECT name FROM customers c WHERE 1 = "
            "(SELECT order_id FROM orders o WHERE o.customer_id = c.customer_id)",
        )


def test_too_many_outer_inputs(engine, monkeypatch):
    from sqlstepper import correlated

    monkeypatch.setattr(correlated, "MAX_INPUTS", 2)
    with pytest.raises(StepError, match="4 giá trị ngoài khác nhau"):
        build_steps(engine, EXISTS)


def test_correlated_in_qualify_is_not_supported(engine):
    with pytest.raises(UnsupportedFeature, match="correlated subquery in QUALIFY"):
        build_steps(
            engine,
            "SELECT name, ROW_NUMBER() OVER () AS k FROM customers c QUALIFY EXISTS "
            "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)",
        )


def test_comments_do_not_leak_into_notes(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers c WHERE EXISTS (SELECT 1 FROM orders o "
        "WHERE o.customer_id = c.customer_id -- the outer row\n)",
    )
    answers = group(steps, SUB)[0]
    assert answers.detail["outer_refs"] == ["c.customer_id"]
    assert "--" not in answers.detail["notes"][0] and "/*" not in answers.detail["notes"][0]


def test_a_timestamp_from_the_outer_row_is_written_in():
    from sqlstepper.engine import Engine

    engine = Engine()
    engine.load_table(
        "events",
        ["event_id", "user_id", "created_at"],
        [
            ["1", "101", "2026-10-01 08:30:00"],
            ["2", "101", "2026-10-01 08:45:12"],
            ["3", "102", "2026-10-01 09:15:30"],
        ],
    )
    sql = (
        "SELECT e.event_id FROM events e WHERE EXISTS (SELECT 1 FROM events l "
        "WHERE l.user_id = e.user_id AND l.created_at < e.created_at)"
    )
    steps = build_steps(engine, sql)
    assert steps[-1].rows == [[2]]
    assert any("'2026-10-01 08:30:00' AS TIMESTAMP" in s.label for s in steps)
