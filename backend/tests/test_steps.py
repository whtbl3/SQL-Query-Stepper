from sqlstepper.steps import build_steps


def test_from_then_select_steps(engine):
    steps = build_steps(engine, "SELECT name FROM customers")

    assert [s.kind for s in steps] == ["from", "select"]
    assert steps[0].columns == ["customer_id", "name"]
    assert steps[0].row_status == ["added"] * 4
    assert steps[1].columns == ["name"]
    assert sorted(r[0] for r in steps[1].rows) == ["Alice", "Bob", "Carol", "Dan"]


def test_hidden_row_id_never_shown(engine):
    for sql in ["SELECT * FROM orders", "SELECT status FROM orders"]:
        for step in build_steps(engine, sql):
            assert "__rid" not in step.columns
            assert "__rid" not in step.sql


def test_null_cell_loaded_as_sql_null(engine):
    steps = build_steps(engine, "SELECT customer_id FROM orders")
    assert None in [r[0] for r in steps[-1].rows]
