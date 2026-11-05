"""Why each row was kept or removed by WHERE (spec 003)."""

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.steps import build_steps

LEFT_JOIN = (
    "SELECT c.name, o.status FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id"
)


def reasons(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "where").reasons


def test_comparison_true_and_false_show_the_values(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE status = 'Completed'")
    assert r[0] == "'Completed' = 'Completed' là TRUE"
    assert r[1] == "'Cancelled' = 'Completed' là FALSE"


def test_null_comparison_names_the_null_column(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE customer_id = 1")
    assert r[4] == "customer_id là NULL, nên phép so sánh là NULL, không phải TRUE"


def test_not_equal_with_null_has_its_own_note(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE customer_id <> 1")
    assert r[4] == (
        "customer_id là NULL, nên phép so sánh là NULL, không phải TRUE "
        "(NULL là chưa biết, không phải khác)"
    )


def test_rows_padded_by_an_outer_join_say_so(engine):
    step = next(
        s
        for s in build_steps(engine, f"{LEFT_JOIN} WHERE o.status = 'Completed'")
        if s.kind == "where"
    )
    dan = step.reasons[[tuple(x) for x in step.sources].index((4, None))]
    assert dan == (
        "o.status là NULL (phép nối đã điền NULL cho dòng này), "
        "nên phép so sánh là NULL, không phải TRUE"
    )


def test_unqualified_column_of_a_padded_table_is_recognised(engine):
    step = next(
        s
        for s in build_steps(engine, f"{LEFT_JOIN} WHERE status = 'Completed'")
        if s.kind == "where"
    )
    dan = step.reasons[[tuple(x) for x in step.sources].index((4, None))]
    assert "(phép nối đã điền NULL cho dòng này)" in dan


def test_not_in_with_null_is_never_true(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE order_id NOT IN (1, NULL)")
    assert set(r) == {"danh sách của NOT IN có NULL, nên NOT IN không bao giờ là TRUE"}


def test_is_null_and_other_predicates_are_generic(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE customer_id IS NULL")
    assert r[0] == "customer_id IS NULL là FALSE"
    assert r[4] == "customer_id IS NULL là TRUE"
    r = reasons(engine, "SELECT * FROM customers WHERE name LIKE 'A%'")
    assert r[1] == "name LIKE 'A%' là FALSE"


def test_compound_conditions_show_how_parts_combine(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE status = 'Completed' AND customer_id > 1")
    assert r[0] == "TRUE AND FALSE là FALSE: 1 > 1 là FALSE"
    assert r[3] == "TRUE AND TRUE là TRUE"
    assert r[4] == (
        "TRUE AND NULL là NULL: customer_id là NULL, nên phép so sánh là NULL, không phải TRUE"
    )


def test_or_and_not(engine):
    r = reasons(engine, "SELECT * FROM orders WHERE customer_id = 9 OR status = 'Nope'")
    assert r[4].startswith("NULL OR FALSE là NULL: customer_id là NULL")
    r = reasons(engine, "SELECT * FROM orders WHERE NOT status = 'Completed'")
    assert r[0] == "NOT TRUE là FALSE: 'Completed' = 'Completed' là TRUE"
    assert r[1] == "NOT FALSE là TRUE"


def test_inexact_results_are_not_guessed():
    engine = Engine()
    engine.load_tables([ParsedTable("t", ["x", "s"], [["1", "2"], ["0", "abc"]])])
    r = reasons(engine, "SELECT * FROM t WHERE x = 0 OR CAST(s AS INTEGER) = 1")
    assert r == ["điều kiện không phải TRUE (FALSE hoặc NULL)", "điều kiện là TRUE"]
