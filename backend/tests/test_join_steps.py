"""Join queries become FROM → one step per JOIN → SELECT (spec 002)."""

import pytest

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.steps import MAX_STEP_ROWS, build_steps

ON = "ON c.customer_id = o.customer_id"


def rows_by_source(step):
    return {tuple(src): row for src, row in zip(step.sources, step.rows, strict=True)}


def test_one_step_per_join_in_written_order(engine):
    steps = build_steps(
        engine,
        f"SELECT * FROM customers c JOIN orders o {ON} "
        "LEFT JOIN payments p ON o.order_id = p.order_id",
    )
    assert [s.kind for s in steps] == ["from", "join", "join", "select"]
    assert steps[0].label == "FROM customers c"
    assert steps[1].label == f"JOIN orders o {ON}"
    assert steps[2].label == "LEFT JOIN payments p ON o.order_id = p.order_id"
    assert steps[2].source_names == ["c", "o", "p"]


def test_join_steps_use_qualified_headers_and_hide_row_ids(engine):
    from_step, join_step, _ = build_steps(engine, f"SELECT * FROM customers c JOIN orders o {ON}")
    assert from_step.columns == ["c.customer_id", "c.name"]
    assert join_step.columns == [
        "c.customer_id",
        "c.name",
        "o.order_id",
        "o.customer_id",
        "o.status",
    ]
    assert not any("__rid" in c for step in (from_step, join_step) for c in step.columns)


def test_without_alias_the_table_name_qualifies(engine):
    _, join_step, _ = build_steps(
        engine, "SELECT * FROM customers JOIN orders ON customers.customer_id = orders.customer_id"
    )
    assert join_step.columns[:2] == ["customers.customer_id", "customers.name"]
    assert join_step.source_names == ["customers", "orders"]


def test_inner_join_rows_are_matched_with_sources(engine):
    _, join_step, _ = build_steps(engine, f"SELECT * FROM customers c JOIN orders o {ON}")
    assert set(join_step.row_status) == {"matched"}
    # Alice (#1) has orders #1 and #2; Bob #3; Carol #4. Dan and order 5 have no partner.
    assert sorted(map(tuple, join_step.sources)) == [(1, 1), (1, 2), (2, 3), (3, 4)]


def test_left_join_pads_unmatched_left_rows(engine):
    _, join_step, _ = build_steps(engine, f"SELECT * FROM customers c LEFT JOIN orders o {ON}")
    dan = rows_by_source(join_step)[(4, None)]
    assert dan[:2] == [4, "Dan"] and dan[2:] == [None, None, None]
    status = dict(zip(map(tuple, join_step.sources), join_step.row_status, strict=True))
    assert status[(4, None)] == "null_extended"
    assert status[(1, 1)] == "matched"


def test_right_and_full_joins_pad_the_other_side(engine):
    _, right, _ = build_steps(engine, f"SELECT * FROM customers c RIGHT JOIN orders o {ON}")
    assert (None, 5) in map(tuple, right.sources)
    _, full, _ = build_steps(engine, f"SELECT * FROM customers c FULL JOIN orders o {ON}")
    assert {(4, None), (None, 5)} <= set(map(tuple, full.sources))
    assert full.row_status.count("null_extended") == 2


def test_cross_join_has_every_pair(engine):
    _, join_step, _ = build_steps(engine, "SELECT * FROM customers CROSS JOIN orders")
    assert len(join_step.rows) == 4 * 5


def test_join_rows_are_ordered_by_source_rows(engine):
    _, join_step, _ = build_steps(engine, f"SELECT * FROM customers c FULL JOIN orders o {ON}")
    keys = [tuple(9999 if r is None else r for r in src) for src in join_step.sources]
    assert keys == sorted(keys)


def test_select_step_after_joins_hides_row_ids(engine):
    *_, select = build_steps(engine, f"SELECT c.name, o.status FROM customers c JOIN orders o {ON}")
    assert select.columns == ["name", "status"]
    assert "__rid" not in select.sql
    # Spec 006: the SELECT step links each row to the join step's row it came from.
    assert select.detail["previous_rows"] == [1, 2, 3, 4]


def test_single_table_queries_are_unchanged(engine):
    from_step, select = build_steps(engine, "SELECT name FROM customers")
    assert from_step.columns == ["customer_id", "name"]
    assert from_step.label == "FROM customers"
    assert select.columns == ["name"]


def test_huge_join_step_is_refused():
    engine = Engine()
    rows = [[str(i)] for i in range(150)]
    engine.load_tables([ParsedTable("a", ["x"], rows), ParsedTable("b", ["y"], rows)])
    with pytest.raises(ValueError, match=f"{MAX_STEP_ROWS:,}"):
        build_steps(engine, "SELECT * FROM a CROSS JOIN b")


def test_join_detail_has_the_right_input_and_match_colours(engine):
    _, join_step, _ = build_steps(engine, f"SELECT * FROM customers c LEFT JOIN orders o {ON}")
    right = join_step.detail["right"]
    assert right["columns"] == ["o.order_id", "o.customer_id", "o.status"]
    assert right["rids"] == [1, 2, 3, 4, 5]
    assert right["rows"][4] == [5, None, "Completed"]
    match = join_step.detail["match"]
    assert match["left"] == [0, 1, 2, None]  # Alice, Bob, Carol, Dan (no match)
    assert match["right"] == [0, 0, 1, 2, None]  # orders 1-2 → Alice; order 5 unmatched
    by_source = dict(zip(map(tuple, join_step.sources), match["result"], strict=True))
    assert by_source[(1, 1)] == by_source[(1, 2)] == 0
    assert by_source[(4, None)] is None
    assert join_step.detail["colorable"] is True


def test_cross_join_is_not_coloured(engine):
    _, join_step, _ = build_steps(engine, "SELECT * FROM customers CROSS JOIN orders")
    assert join_step.detail["colorable"] is False
    assert "every row pairs with every row" in join_step.detail["notes"][0]


def test_join_detail_names_the_key_columns(engine):
    _, join_step, _ = build_steps(engine, f"SELECT * FROM customers c JOIN orders o {ON}")
    assert join_step.detail["key_columns"] == ["c.customer_id", "o.customer_id"]


def test_using_and_non_equi_key_columns(engine):
    _, using, _ = build_steps(engine, "SELECT * FROM customers JOIN orders USING (customer_id)")
    assert using.detail["key_columns"] == ["customers.customer_id", "orders.customer_id"]
    _, other, _ = build_steps(
        engine, "SELECT * FROM customers c JOIN orders o ON c.customer_id > o.customer_id"
    )
    assert other.detail["key_columns"] == []
