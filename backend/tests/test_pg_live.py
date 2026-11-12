"""Opt-in HOST tests: real PostgreSQL login + actual FastAPI/driver execution.

CHALKLINE_TEST_POSTGRES=1 uv run pytest -q tests/test_pg_live.py
No skips on connection failure when explicitly enabled. Does not use the owner.
"""

import asyncio
import os

import httpx
import psycopg2
import pytest

from sqlstepper.app import app
from sqlstepper.pg_runner import ROLE, connection_options

pytestmark = pytest.mark.skipif(
    os.environ.get("CHALKLINE_TEST_POSTGRES") != "1",
    reason="Requires native host PostgreSQL and provisioned reader; explicitly opt in",
)


def execute(sql, lesson="sql-pilot-select", exercise=None):
    async def call():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            return await client.post(
                "/api/sql/execute",
                json={
                    "sql": sql,
                    "dataset_id": "sales_orders_v1",
                    "lesson_id": lesson,
                    "exercise_id": exercise,
                },
            )

    return asyncio.run(call())


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT customer_id,name FROM customers ORDER BY customer_id",
        "SELECT COUNT(*) FROM customers c WHERE EXISTS(SELECT 1 FROM orders o "
        "WHERE o.customer_id=c.customer_id)",
        "WITH months(d) AS(VALUES(DATE '2024-01-01')) SELECT * FROM months",
        "SELECT c.customer_id,count(o.order_id) FROM customers c LEFT JOIN orders o "
        "USING(customer_id) GROUP BY c.customer_id ORDER BY c.customer_id",
        "WITH x AS(SELECT total FROM orders) SELECT SUM(total) FROM x",
        "SELECT order_id,ROW_NUMBER() OVER(ORDER BY order_id),SUM(total) OVER(ORDER "
        "BY order_id) FROM orders",
        "SELECT order_id,total FROM orders WHERE total>100",
        "SELECT CURRENT_USER",
    ],
)
def test_real_api_select_join_cte_aggregate_window(sql):
    result = execute(sql)
    assert result.status_code == 200, result.text
    data = result.json()
    assert (
        data["engine"] == "postgresql"
        and data["status"] == "success"
        and data["columns"]
        and data["rows"]
    )
    if "CURRENT_USER" in sql:
        assert data["rows"] == [[ROLE]]


def test_exact_decimal_dates_and_no_prefix():
    result = execute("SELECT total,ordered_at FROM orders WHERE order_id=3")
    assert result.status_code == 200, result.text
    assert result.json()["rows"][0][0] == "99.99"
    assert result.json()["rows"][0][1].startswith("2024-02-29")


def test_empty_result_still_has_columns():
    data = execute("SELECT customer_id FROM customers WHERE false").json()
    assert data["columns"] == ["customer_id"] and data["rows"] == []


def test_row_limit():
    result = execute("SELECT a.customer_id FROM customers a CROSS JOIN customers b")
    assert result.status_code == 200, result.text
    assert len(result.json()["rows"]) == 200 and result.json()["truncated"]


def test_byte_and_column_limits():
    result = execute("SELECT '" + "x" * 8000 + "' AS text FROM customers a CROSS JOIN customers b")
    assert result.status_code == 200, result.text
    assert len(result.json()["rows"]) < 200 and result.json()["truncated"]
    wide = execute("SELECT " + ",".join(f"1 AS c{n}" for n in range(65)))
    assert wide.json()["error"]["code"] == "RESULT_TOO_WIDE"


def test_syntax_and_execution_error():
    assert execute("SELECT absent_column FROM customers").json()["error"]["code"] == "42703"
    assert execute("SELECT 1/0").json()["error"]["code"] == "22012"
    assert execute("SELECT FROM").status_code == 400


def test_timeout_and_recovery():
    result = execute(
        "SELECT SUM(a.total*b.total*c.total*d.total) FROM orders a "
        "CROSS JOIN orders b CROSS JOIN orders c CROSS JOIN orders d"
    )
    assert result.status_code == 408, result.text
    assert result.json()["error"]["code"] == "QUERY_TIMEOUT"
    assert execute("SELECT 1").status_code == 200


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM customers",
        "DROP TABLE customers",
        "SELECT 1; DELETE FROM customers",
        "WITH x AS(DELETE FROM customers RETURNING *) SELECT * FROM x",
        "SELECT set_config('transaction_read_only','off',false)",
        "SELECT pg_read_file('/etc/passwd')",
        "SELECT * FROM pg_catalog.pg_authid",
        "SELECT pg_advisory_lock(1)",
    ],
)
def test_api_denies_unsafe_sql(sql):
    assert execute(sql).json()["error"]["code"] == "QUERY_REJECTED"


def test_exercise_allowlist_and_no_browser_widening():
    result = execute("SELECT * FROM orders", exercise="sql-ex-select")
    assert result.json()["error"]["code"] == "QUERY_REJECTED"


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE sales_orders_v1.customers SET name=name WHERE customer_id=1",
        "DELETE FROM sales_orders_v1.customers WHERE customer_id=-1",
        "TRUNCATE sales_orders_v1.customers",
        "CREATE TABLE sales_orders_v1.forbidden(a int)",
        "CREATE TABLE public.forbidden(a int)",
        "CREATE TEMP TABLE forbidden(a int)",
        "SELECT nextval('sales_orders_v1.customers_customer_id_seq')",
        "SET ROLE pg_read_server_files",
    ],
)
def test_acl_stops_writes_even_with_read_only_default_overridden(sql):
    connection = psycopg2.connect(**connection_options())
    try:
        # Test ACLs independently of the read-only transaction safeguard.
        connection.set_session(readonly=False)
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_user,session_user")
            assert cursor.fetchone() == (ROLE, ROLE)
            with pytest.raises(psycopg2.Error) as error:
                cursor.execute(sql)
            assert error.value.pgcode == "42501"
    finally:
        connection.rollback()
        connection.close()


def test_read_only_transaction_and_baseline_counts():
    connection = psycopg2.connect(**connection_options())
    try:
        connection.set_session(readonly=True)
        with connection.cursor() as cursor:
            cursor.execute("SHOW transaction_read_only")
            assert cursor.fetchone() == ("on",)
            cursor.execute("SELECT count(*) FROM sales_orders_v1.customers")
            assert cursor.fetchone() == (30,)
            cursor.execute("SELECT count(*) FROM sales_orders_v1.orders")
            assert cursor.fetchone() == (120,)
    finally:
        connection.rollback()
        connection.close()


def test_reader_role_connection_limit():
    connections = []
    try:
        for _ in range(4):
            connections.append(psycopg2.connect(**connection_options()))
        with pytest.raises(psycopg2.Error) as error:
            extra = psycopg2.connect(**connection_options())
            extra.close()
        assert error.value.pgcode == "53300" or "too many connections" in str(error.value).lower()
    finally:
        for connection in connections:
            connection.close()
