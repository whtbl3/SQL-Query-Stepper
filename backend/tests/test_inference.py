import datetime

import pytest

from sqlstepper.engine import Engine


def load_column(values: list[str | None]) -> tuple[str, list]:
    engine = Engine()
    engine.load_table("t", ["c"], [[v] for v in values])
    column_type = engine.run("DESCRIBE t")[1][1][1]
    _, rows = engine.run("SELECT c FROM t ORDER BY __rid")
    return column_type, [r[0] for r in rows]


@pytest.mark.parametrize(
    ("values", "expected_type", "expected_values"),
    [
        (["1", "-2", None], "BIGINT", [1, -2, None]),
        (["1", "2.5"], "DOUBLE", [1.0, 2.5]),
        (["true", "FALSE", None], "BOOLEAN", [True, False, None]),
        (["2024-01-31", None], "DATE", [datetime.date(2024, 1, 31), None]),
        (["Alice", "Bob"], "VARCHAR", ["Alice", "Bob"]),
    ],
)
def test_column_types(values, expected_type, expected_values):
    assert load_column(values) == (expected_type, expected_values)


@pytest.mark.parametrize(
    "values",
    [
        ["1", "x"],  # number + text
        ["true", "1"],  # boolean + number
        ["2024-01-31", "2024-02-30"],  # impossible date
        ["2024-1-5"],  # not strict YYYY-MM-DD
        ["yes", "no"],  # only true/false are booleans
    ],
)
def test_mixed_or_unfit_column_is_text(values):
    column_type, loaded = load_column(values)
    assert column_type == "VARCHAR"
    assert loaded == values


def test_all_null_column_is_text():
    assert load_column([None, None]) == ("VARCHAR", [None, None])
