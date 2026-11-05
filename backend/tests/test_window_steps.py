"""Window steps (spec 007): partitions, order inside them, frames, ties."""

import pytest

from sqlstepper.engine import Engine
from sqlstepper.markdown import parse_markdown_tables
from sqlstepper.steps import build_steps

S = """s
| id | g | x |
|----|---|---|
| 1 | a | 10 |
| 2 | a | 20 |
| 3 | a | 20 |
| 4 | a | 5 |
| 5 | b | 7 |
| 6 | b | NULL |
"""


@pytest.fixture
def engine_s() -> Engine:
    engine = Engine()
    engine.load_tables(parse_markdown_tables(S, ""))
    return engine


def window_steps(engine, sql):
    return [s for s in build_steps(engine, sql) if s.kind == "window"]


def ids(step):
    return [row[0] for row in step.rows]


def test_one_step_per_window_before_select(engine_s):
    # User review: functions over the same window are one step, as DuckDB runs them.
    steps = build_steps(
        engine_s,
        "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run, "
        "RANK() OVER (PARTITION BY g ORDER BY x) AS r FROM s",
    )
    assert [s.kind for s in steps] == ["from", "window", "select"]
    window = steps[1]
    assert window.label == "OVER (PARTITION BY g ORDER BY x)"
    assert window.columns == ["id", "g", "x", "SUM(x)", "RANK()"]
    assert window.detail["result_columns"] == [3, 4]
    assert window.sql == ""


def test_different_windows_are_different_steps(engine_s):
    steps = build_steps(
        engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g), COUNT(*) OVER () FROM s"
    )
    assert [s.label for s in steps if s.kind == "window"] == ["OVER (PARTITION BY g)", "OVER ()"]


def test_explanations_name_each_function(engine_s):
    (step,) = window_steps(
        engine_s, "SELECT id, SUM(x) OVER w, ROW_NUMBER() OVER w FROM s WINDOW w AS (ORDER BY id)"
    )
    assert step.detail["explanations"][1] == [
        "SUM(x) = 10 + 20 = 30",
        "ROW_NUMBER(): dòng 2/6 trong phân vùng của nó",
    ]
    assert any("frame không áp dụng cho ROW_NUMBER" in n for n in step.detail["notes"])


def test_rows_grouped_by_partition_and_sorted_inside(engine_s):
    (step,) = window_steps(
        engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run FROM s"
    )
    assert ids(step) == [4, 1, 2, 3, 5, 6]
    assert step.columns == ["id", "g", "x", "SUM(x)"]
    assert step.detail["result_columns"] == [3]
    assert step.detail["partition_columns"] == [1]
    assert step.detail["partitions"] == [
        {"label": "g = 'a'", "rows": [0, 1, 2, 3]},
        {"label": "g = 'b'", "rows": [4, 5]},
    ]
    assert [row[3] for row in step.rows] == [5, 15, 55, 55, 7, 7]


def test_frames_come_from_duckdb(engine_s):
    (step,) = window_steps(
        engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run FROM s"
    )
    # Default RANGE frame: id 2 (row index 2) sees ids 4, 1, 2 and its tie 3.
    assert step.detail["frames"][2] == [0, 1, 2, 3]
    assert step.detail["frames"][1] == [0, 1]
    assert step.detail["ties"] == [False, False, True, True, False, False]


def test_explicit_rows_frame(engine_s):
    (step,) = window_steps(
        engine_s,
        "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x "
        "ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) AS s2 FROM s",
    )
    assert step.detail["frames"][2] == [1, 2]
    assert [row[3] for row in step.rows] == [5, 15, 30, 40, 7, 7]


def test_no_partition_and_no_order(engine_s):
    (step,) = window_steps(engine_s, "SELECT id, SUM(x) OVER () AS total FROM s")
    assert step.detail["partitions"] == [{"label": "mọi dòng", "rows": list(range(6))}]
    assert step.detail["frames"][0] == list(range(6))
    assert step.detail["ties"] == [False] * 6


def test_ranking_functions_have_no_frames(engine_s):
    (step,) = window_steps(engine_s, "SELECT id, ROW_NUMBER() OVER (ORDER BY id) FROM s")
    assert step.detail["frames"] is None


def test_after_a_join_and_where(engine):
    steps = build_steps(
        engine,
        "SELECT c.name, o.order_id, COUNT(*) OVER (PARTITION BY c.customer_id) AS n "
        "FROM customers c JOIN orders o ON c.customer_id = o.customer_id "
        "WHERE o.status = 'Completed'",
    )
    assert [s.kind for s in steps] == ["from", "join", "where", "window", "select"]
    window = steps[3]
    assert len(window.rows) == 2  # orders 1 and 4 are Completed with a customer
    assert steps[4].detail["previous_rows"] is not None


def test_grouped_queries_get_no_window_step_yet(engine):
    steps = build_steps(
        engine, "SELECT customer_id, RANK() OVER (ORDER BY COUNT(*) DESC) FROM orders GROUP BY 1"
    )
    assert "window" not in [s.kind for s in steps]


def test_hidden_columns_never_shown(engine_s):
    (step,) = window_steps(engine_s, "SELECT id, LAG(x) OVER (ORDER BY id) FROM s")
    assert not any(c.startswith("__") for c in step.columns)


EMPLOYEES = """employees
| name | department | salary |
|---|---|---|
| Ann | IT | 5000 |
| Bob | IT | 7000 |
| Dee | HR | 4000 |
"""
LINKED = """SELECT name,
 ROUND(AVG(salary) OVER (PARTITION BY department), 1) AS dept_avg,
 ROUND(salary - AVG(salary) OVER (PARTITION BY department), 1) AS diff_from_avg,
 COUNT(*) OVER (PARTITION BY department) AS dept_headcount
FROM employees"""


@pytest.fixture
def engine_e() -> Engine:
    engine = Engine()
    engine.load_tables(parse_markdown_tables(EMPLOYEES, ""))
    return engine


def test_window_columns_say_where_the_query_uses_them(engine_e):
    window = next(s for s in build_steps(engine_e, LINKED) if s.kind == "window")
    assert window.columns[-2:] == ["AVG(salary)", "COUNT(*)"]
    assert window.detail["uses"] == [
        [{"kind": "column", "name": "dept_avg"}, {"kind": "column", "name": "diff_from_avg"}],
        [{"kind": "column", "name": "dept_headcount"}],
    ]


def test_select_step_reads_window_results_as_columns(engine_e):
    select = next(s for s in build_steps(engine_e, LINKED) if s.kind == "select")
    assert select.label == "SELECT name, dept_avg, diff_from_avg, dept_headcount"
    assert select.detail["expressions"] == [
        None,
        "dept_avg ← ROUND(AVG(salary), 1)",
        "diff_from_avg ← ROUND(salary - AVG(salary), 1)",
        "dept_headcount ← COUNT(*)",
    ]
