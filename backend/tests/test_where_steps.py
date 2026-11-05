"""The WHERE step: every previous row with its result; only TRUE rows are kept (spec 003)."""

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.steps import build_steps

LEFT_JOIN = (
    "SELECT c.name, o.status FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id"
)


def where_step(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "where")


def test_single_table_order_and_statuses(engine):
    steps = build_steps(engine, "SELECT order_id FROM orders WHERE status = 'Completed'")
    assert [s.kind for s in steps] == ["from", "where", "select"]
    where = steps[1]
    assert where.label == "WHERE status = 'Completed'"
    assert len(where.rows) == 5  # every row of the previous step
    assert where.columns == ["order_id", "customer_id", "status"]
    assert where.row_status == ["kept", "removed", "removed", "kept", "kept"]
    assert where.detail["results"] == [True, False, False, True, True]
    assert len(steps[2].rows) == 3


def test_join_query_puts_where_after_the_last_join(engine):
    steps = build_steps(engine, f"{LEFT_JOIN} WHERE o.status = 'Completed'")
    assert [s.kind for s in steps] == ["from", "join", "where", "select"]
    where = steps[2]
    assert len(where.rows) == len(steps[1].rows) == 5
    assert where.columns == steps[1].columns
    assert where.source_names == ["c", "o"]
    status = dict(zip(map(tuple, where.sources), where.row_status, strict=True))
    assert status[(4, None)] == "removed"  # Dan, padded by the LEFT JOIN
    assert status[(1, 1)] == "kept"


def test_null_comparison_is_null_and_removed(engine):
    where = where_step(engine, "SELECT * FROM orders WHERE customer_id = 1")
    assert where.detail["results"][4] is None
    assert where.row_status[4] == "removed"


def test_is_null_is_never_null(engine):
    where = where_step(engine, "SELECT * FROM orders WHERE customer_id IS NULL")
    assert where.detail["results"] == [False, False, False, False, True]


def test_compound_condition_has_a_value_per_part(engine):
    where = where_step(
        engine, "SELECT * FROM orders WHERE status = 'Completed' AND customer_id > 1"
    )
    assert where.detail["combinator"] == "AND"
    assert where.detail["parts"] == ["status = 'Completed'", "customer_id > 1"]
    assert where.detail["part_values"][0] == [True, False]  # order 1: Completed, customer 1
    assert where.detail["part_values"][4] == [True, None]  # order 5: customer NULL
    assert where.detail["results"][4] is None


def test_select_alias_in_where_is_noted(engine):
    steps = build_steps(engine, "SELECT customer_id * 10 AS score FROM customers WHERE score > 20")
    where = steps[1]
    assert where.detail["notes"] == ["score là customer_id * 10 lấy từ SELECT"]
    assert where.row_status == ["removed", "removed", "kept", "kept"]
    assert [r[0] for r in steps[2].rows] == [30, 40]


def test_hidden_columns_never_shown(engine):
    where = where_step(engine, "SELECT * FROM orders WHERE status = 'x' OR order_id > 3")
    assert not any(c.startswith("__") for c in where.columns)


def test_part_that_fails_alone_falls_back_to_the_whole_condition():
    engine = Engine()
    engine.load_tables([ParsedTable("t", ["x", "s"], [["1", "1"], ["0", "abc"]])])
    where = where_step(engine, "SELECT * FROM t WHERE x = 0 OR CAST(s AS INTEGER) = 1")
    assert where.detail["results"] == [True, True]
    assert where.detail["part_values"] is None


def test_unknown_results_are_not_guessed():
    engine = Engine()
    engine.load_tables([ParsedTable("t", ["x", "s"], [["1", "2"], ["0", "abc"]])])
    where = where_step(engine, "SELECT * FROM t WHERE x = 0 OR CAST(s AS INTEGER) = 1")
    # Row 1 is removed, but DuckDB cannot tell us whether it was FALSE or NULL.
    assert where.row_status == ["removed", "kept"]
    assert where.detail["exact"] is False
    assert where.detail["results"] == [None, True]
