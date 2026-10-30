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


def test_one_step_per_window_function_before_select(engine_s):
    steps = build_steps(
        engine_s,
        "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run, "
        "RANK() OVER (PARTITION BY g ORDER BY x) AS r FROM s",
    )
    assert [s.kind for s in steps] == ["from", "window", "window", "select"]
    assert steps[1].label == "SUM(x) OVER (PARTITION BY g ORDER BY x)"


def test_rows_grouped_by_partition_and_sorted_inside(engine_s):
    (step,) = window_steps(
        engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) AS run FROM s"
    )
    assert ids(step) == [4, 1, 2, 3, 5, 6]
    assert step.columns == ["id", "g", "x", "run"]
    assert step.detail["result_column"] == 3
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
    assert step.detail["partitions"] == [{"label": "all rows", "rows": list(range(6))}]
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
