import os
import tempfile

import duckdb
import pytest

# Tests cover the committed catalogue only, never a developer's local study copies.
os.environ["CHALKLINE_LOCAL_INTERVIEWS"] = "0"

from sqlstepper.csvfile import parse_csv
from sqlstepper.engine import RID, Engine, ParsedTable
from sqlstepper.markdown import parse_markdown_table

# Read when first used, so set here: sessions and accounts (spec 059) go to a file of
# the test run's own, never .local, and Google sign-in starts unset.
os.environ["CHALKLINE_ACCOUNTS_DB"] = os.path.join(
    tempfile.mkdtemp(prefix="chalkline-accounts-"), "accounts.sqlite3"
)
for _google in ("CLIENT_ID", "CLIENT_SECRET"):
    os.environ.pop(f"CHALKLINE_GOOGLE_{_google}", None)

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

PRODUCTS_CSV = """product_id,name,price,in_stock,released
1,"Pen, blue",1.5,true,2024-01-15
2,Notebook,3,false,2023-11-02
3,Stapler,,TRUE,
4,Ruler,0.75,NULL,2024-03-01
"""

PAYMENTS = """
| order_id | amount |
|----------|--------|
| 1        | 20.5   |
| 1        | 5      |
| 4        | 12     |
| 9        | 3      |
"""

FIXTURE_TABLES = {
    "customers": CUSTOMERS,
    "orders": ORDERS,
    "products": PRODUCTS_CSV,
    "payments": PAYMENTS,
}


@pytest.fixture
def engine() -> Engine:
    eng = Engine()
    eng.load_tables(
        [
            ParsedTable("customers", *parse_markdown_table(CUSTOMERS)),
            ParsedTable("orders", *parse_markdown_table(ORDERS)),
            parse_csv(PRODUCTS_CSV, "products"),
            ParsedTable("payments", *parse_markdown_table(PAYMENTS)),
        ]
    )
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


def signed_in(client):
    """Signs a test client in with a Google learner account (Google-only sign-in)."""
    from sqlstepper import auth

    uid = auth.google_user("test-google-sub", "learner@example.com", "Learner")
    token = auth.open_session("Learner", uid)
    client.cookies.set(auth.COOKIE, token)
    client.cookies.set(auth.HINT, "Learner")
    return client
