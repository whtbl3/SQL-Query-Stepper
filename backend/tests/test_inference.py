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
        # A number written with a leading zero is a code (a phone number), kept as text.
        (["0241000001", None], "VARCHAR", ["0241000001", None]),
        (["0", "0.5", "-0.25"], "DOUBLE", [0.0, 0.5, -0.25]),
        (["true", "FALSE", None], "BOOLEAN", [True, False, None]),
        (["2024-01-31", None], "DATE", [datetime.date(2024, 1, 31), None]),
        (
            ["2026-10-01 08:30:00", "2026-10-01T08:45:12", None],
            "TIMESTAMP",
            [
                datetime.datetime(2026, 10, 1, 8, 30),
                datetime.datetime(2026, 10, 1, 8, 45, 12),
                None,
            ],
        ),
        (
            ["2026-10-01T08:30:00Z", "2026-10-01T15:45:12+07:00"],
            "TIMESTAMP",
            [datetime.datetime(2026, 10, 1, 8, 30), datetime.datetime(2026, 10, 1, 8, 45, 12)],
        ),
        (
            ["2026-10-01", "2026-10-02 09:15"],
            "TIMESTAMP",
            [datetime.datetime(2026, 10, 1), datetime.datetime(2026, 10, 2, 9, 15)],
        ),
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
        ["2026-10-01 25:00:00"],  # impossible time
        ["2026-10-01 8:30"],  # not strict HH:MM
        ["yes", "no"],  # only true/false are booleans
    ],
)
def test_mixed_or_unfit_column_is_text(values):
    column_type, loaded = load_column(values)
    assert column_type == "VARCHAR"
    assert loaded == values


def test_all_null_column_is_text():
    assert load_column([None, None]) == ("VARCHAR", [None, None])
