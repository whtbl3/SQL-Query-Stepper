import duckdb
import pytest

from sqlstepper.engine import RID, Engine
from sqlstepper.markdown import parse_markdown_table

CUSTOMERS = """
| customer_id | name  |
|-------------|-------|
| 1           | Alice |
| 2           | Bob   |
| 3           | Carol |
| 4           | Dan   |
"""

ORDERS = """
| order_id | customer_id | status    |
|----------|-------------|-----------|
| 1        | 1           | Completed |
| 2        | 1           | Cancelled |
| 3        | 2           | Cancelled |
| 4        | 3           | Completed |
| 5        | NULL        | Completed |
"""

FIXTURE_TABLES = {"customers": CUSTOMERS, "orders": ORDERS}


@pytest.fixture
def engine() -> Engine:
    eng = Engine()
    for name, markdown in FIXTURE_TABLES.items():
        eng.load_table(name, *parse_markdown_table(markdown))
    return eng


@pytest.fixture
def reference(engine: Engine) -> duckdb.DuckDBPyConnection:
    """Plain DuckDB with the same tables but no hidden row ids: the source of truth."""
    con = duckdb.connect()
    for name in FIXTURE_TABLES:
        schema = engine.con.execute(f'DESCRIBE "{name}"').fetchall()
        columns = [(col, typ) for col, typ, *_ in schema if col != RID]
        con.execute(f'CREATE TABLE "{name}" ({", ".join(f"{c} {t}" for c, t in columns)})')
        _, rows = engine.run(f'SELECT * EXCLUDE ({RID}) FROM "{name}"')
        if rows:
            con.executemany(f'INSERT INTO "{name}" VALUES ({", ".join("?" * len(columns))})', rows)
    return con
