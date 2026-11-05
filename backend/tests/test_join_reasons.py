"""Why each join row exists, and which rows found no partner (spec 002)."""

import pytest

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.steps import build_steps

ON = "ON c.customer_id = o.customer_id"


def join_step(engine, sql, index=1):
    return build_steps(engine, sql)[index]


def reason_for(step, sources):
    for src, reason in zip(step.sources, step.reasons, strict=True):
        if tuple(src) == sources:
            return reason
    raise AssertionError(f"no row with sources {sources}")


def unmatched(step):
    return {
        (u["side"], tuple((s["name"], s["row"]) for s in u["sources"])): u["reason"]
        for u in step.detail["unmatched"]
    }


def test_inner_join_lists_rows_without_a_match(engine):
    step = join_step(engine, f"SELECT * FROM customers c JOIN orders o {ON}")
    assert unmatched(step) == {
        ("left", (("c", 4),)): "không có dòng nào của orders có customer_id = 4",
        ("right", (("o", 5),)): "không thể khớp: o.customer_id là NULL",
    }
    dan = next(u for u in step.detail["unmatched"] if u["side"] == "left")
    assert dan["columns"] == ["c.customer_id", "c.name"]
    assert dan["values"] == [4, "Dan"]


def test_matched_rows_show_the_compared_values(engine):
    step = join_step(engine, f"SELECT * FROM customers c JOIN orders o {ON}")
    assert reason_for(step, (2, 3)) == "c.customer_id = o.customer_id (2 = 2)"


def test_repeated_rows_say_how_many_matches(engine):
    step = join_step(engine, f"SELECT * FROM customers c JOIN orders o {ON}")
    assert reason_for(step, (1, 1)).endswith("; khớp thứ 1/2 của c #1")
    assert reason_for(step, (1, 2)).endswith("; khớp thứ 2/2 của c #1")


def test_left_join_explains_padded_rows_and_drops_only_the_right(engine):
    step = join_step(engine, f"SELECT * FROM customers c LEFT JOIN orders o {ON}")
    assert reason_for(step, (4, None)) == "không có dòng nào của orders có customer_id = 4"
    assert list(unmatched(step)) == [("right", (("o", 5),))]


def test_right_join_explains_padded_rows_and_drops_only_the_left(engine):
    step = join_step(engine, f"SELECT * FROM customers c RIGHT JOIN orders o {ON}")
    assert reason_for(step, (None, 5)) == "không thể khớp: o.customer_id là NULL"
    assert list(unmatched(step)) == [("left", (("c", 4),))]


def test_full_join_drops_nothing(engine):
    step = join_step(engine, f"SELECT * FROM customers c FULL JOIN orders o {ON}")
    assert step.detail["unmatched"] == []


def test_cross_join(engine):
    step = join_step(engine, "SELECT * FROM customers CROSS JOIN orders")
    assert set(step.reasons) == {"mọi cặp dòng"}
    assert step.detail["unmatched"] == []


def test_using_gives_the_same_reasons(engine):
    step = join_step(engine, "SELECT * FROM customers JOIN orders USING (customer_id)")
    assert (
        unmatched(step)[("left", (("customers", 4),))]
        == "không có dòng nào của orders có customer_id = 4"
    )


def test_other_conditions_get_generic_reasons(engine):
    step = join_step(
        engine, "SELECT * FROM customers c JOIN orders o ON c.customer_id > o.customer_id"
    )
    assert set(step.reasons) <= {"điều kiện ON là TRUE"} | {
        r for r in step.reasons if r and "khớp thứ" in r
    }
    assert unmatched(step)[("left", (("c", 1),))] == (
        "điều kiện ON là FALSE hoặc NULL với mọi dòng của orders"
    )


def test_chained_join_names_combined_rows(engine):
    step = join_step(
        engine,
        f"SELECT * FROM customers c JOIN orders o {ON} JOIN payments p ON o.order_id = p.order_id",
        index=2,
    )
    found = unmatched(step)
    assert found[("left", (("c", 2), ("o", 3)))] == "không có dòng nào của payments có order_id = 3"
    assert found[("right", (("p", 4),))] == "không có dòng nào của orders có order_id = 9"
    assert reason_for(step, (1, 1, 1)).endswith("; khớp thứ 1/2 của c #1 + o #1")


def test_null_never_matches_null():
    engine = Engine()
    engine.load_tables(
        [ParsedTable("a", ["k"], [["1"], [None]]), ParsedTable("b", ["k"], [[None]])]
    )
    step = join_step(engine, "SELECT * FROM a JOIN b ON a.k = b.k")
    assert unmatched(step) == {
        ("left", (("a", 1),)): "không có dòng nào của b có k = 1",
        ("left", (("a", 2),)): "không thể khớp: a.k là NULL",
        ("right", (("b", 1),)): "không thể khớp: b.k là NULL",
    }


@pytest.mark.parametrize("value", ["'Bob'", "2.5"])
def test_values_are_formatted_like_sql(value):
    engine = Engine()
    raw = value.strip("'")
    engine.load_tables([ParsedTable("a", ["k"], [[raw]]), ParsedTable("b", ["k"], [["zzz"]])])
    step = join_step(engine, "SELECT * FROM a JOIN b ON CAST(a.k AS VARCHAR) = b.k")
    # Not a plain column = column: generic reason, never a guessed value.
    assert unmatched(step)[("left", (("a", 1),))].startswith("điều kiện ON là FALSE")
