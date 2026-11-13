import pytest

from sqlstepper.engine import MAX_ROWS, Engine, ParsedTable, TableError


def table(name: str, *values: str, column: str = "a") -> ParsedTable:
    return ParsedTable(name, [column], [[v] for v in values])


def test_load_reports_new_and_replaced_tables():
    engine = Engine()
    first = engine.load_tables([table("t", "1"), table("u", "2")])
    assert [(r.name, r.replaced, r.row_count) for r in first] == [("t", False, 1), ("u", False, 1)]

    second = engine.load_tables([table("t", "7", "8")])
    assert [(r.name, r.replaced, r.row_count) for r in second] == [("t", True, 2)]
    assert engine.run("SELECT a FROM t ORDER BY a")[1] == [(7,), (8,)]


def test_replace_is_case_insensitive():
    engine = Engine()
    engine.load_tables([table("Orders", "1")])
    assert engine.load_tables([table("orders", "2")])[0].replaced


def test_one_bad_table_loads_nothing():
    engine = Engine()
    engine.load_tables([table("t", "old")])
    with pytest.raises(TableError, match="bad-name"):
        engine.load_tables([table("t", "new"), table("u", "1", column="bad-name")])
    assert engine.run("SELECT a FROM t")[1] == [("old",)]
    assert [t["name"] for t in engine.list_tables()] == ["t"]


def test_too_many_rows_is_rejected():
    engine = Engine()
    with pytest.raises(TableError, match=r"Table 'big'.*1,000"):
        engine.load_tables([table("big", *["1"] * (MAX_ROWS + 1))])


def test_drop_table():
    engine = Engine()
    engine.load_tables([table("t", "1")])
    engine.drop_table("t")
    assert engine.list_tables() == []
    with pytest.raises(TableError, match="No table"):
        engine.drop_table("t")


def test_list_tables_shows_types_and_rows_in_order():
    engine = Engine()
    engine.load_tables([ParsedTable("t", ["id", "ok"], [["2", "true"], ["1", None]])])
    assert engine.list_tables() == [
        {
            "name": "t",
            "columns": ["id", "ok"],
            "types": ["BIGINT", "BOOLEAN"],
            "rows": [[2, True], [1, None]],
        }
    ]


def test_duckdb_decides_whether_a_query_is_valid_and_its_error_is_duckdbs():
    """A query the Stepper's parser would accept but DuckDB rejects (HAVING before GROUP
    BY) fails with DuckDB's own message, about the query as written (spec 047)."""
    import duckdb
    import pytest

    from sqlstepper.steps import build_steps

    engine = Engine()
    engine.load_table("customers", ["city"], [["Hue"], ["Hue"], ["Hanoi"]])
    with pytest.raises(duckdb.Error, match="syntax error"):
        build_steps(
            engine, "SELECT city, COUNT(*) FROM customers HAVING COUNT(*) >= 2 GROUP BY city"
        )
    with pytest.raises(duckdb.Error) as found:
        build_steps(engine, "SELECT fullname FROM customers")
    assert "__rid" not in str(found.value)
    assert build_steps(engine, "SELECT city FROM customers;")[-1].rows
