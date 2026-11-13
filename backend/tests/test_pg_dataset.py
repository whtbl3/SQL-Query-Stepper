"""The PostgreSQL dataset copied into DuckDB for the Stepper: types and cells read faithfully."""

import datetime as dt
from decimal import Decimal

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.pg_dataset import _kind, _text


def test_postgres_types_map_to_the_grid_types():
    assert [_kind(t) for t in ["integer", "bigint", "numeric(10,2)", "text", "varchar(80)"]] == [
        "integer",
        "integer",
        "decimal",
        "text",
        "text",
    ]
    assert [_kind(t) for t in ["boolean", "date", "timestamp with time zone"]] == [
        "boolean",
        "date",
        "timestamp",
    ]


def test_cells_keep_their_value_and_null():
    utc = dt.datetime(2024, 6, 7, 9, 30, tzinfo=dt.UTC)
    assert [_text(v) for v in [None, True, Decimal("30.00"), dt.date(2024, 6, 7), utc, 5]] == [
        None,
        "true",
        "30.00",
        "2024-06-07",
        "2024-06-07 09:30:00",
        "5",
    ]


def test_a_copied_table_loads_with_its_types():
    engine = Engine()
    engine.load_tables(
        [
            ParsedTable(
                "products",
                ["product_id", "unit_price", "is_active", "joined_on"],
                [["1", "30.00", "true", "2024-06-07"], ["2", None, "false", None]],
                ["integer", "decimal", "boolean", "date"],
            )
        ]
    )
    rows = engine.con.execute(
        "SELECT product_id, unit_price, is_active, joined_on FROM products ORDER BY product_id"
    ).fetchall()
    assert rows[0][:4] == (1, 30.0, True, dt.date(2024, 6, 7))
    assert rows[1][1] is None and rows[1][3] is None
