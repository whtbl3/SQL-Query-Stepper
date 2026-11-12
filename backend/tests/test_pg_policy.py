import pytest

from sqlstepper.pg_policy import TABLES, QueryRejected, compile_query


@pytest.mark.parametrize(
    "query",
    [
        "SELECT customer_id,name FROM customers",
        "SELECT * FROM customers c WHERE EXISTS(SELECT 1 FROM orders o "
        "WHERE o.customer_id=c.customer_id)",
        "WITH months(d) AS(VALUES(DATE '2024-01-01')) SELECT * FROM months",
        "SELECT * FROM CUSTOMERS",
        "SELECT c.name,count(*) FROM customers c JOIN orders o USING(customer_id) GROUP BY c.name",
        "WITH x AS (SELECT total FROM orders) SELECT total,ROW_NUMBER() OVER(ORDER "
        "BY total) FROM x",
        "SELECT ROUND(AVG(total),2), EXTRACT(MONTH FROM ordered_at) FROM orders GROUP BY 2",
        "SELECT * FROM customers WHERE customer_id IN(SELECT customer_id FROM orders)",
        "SELECT name FROM customers UNION ALL SELECT name FROM vendors",
        "SELECT * FROM customers WHERE name ILIKE '%alex%' ORDER BY customer_id LIMIT 10",
        "SELECT CAST(total AS numeric(18,2)),COALESCE(notes,'none') FROM orders",
        "SELECT total, SUM(total) OVER(ORDER BY order_id ROWS BETWEEN UNBOUNDED "
        "PRECEDING AND CURRENT ROW) FROM orders",
        "SELECT COUNT(*) FILTER(WHERE total>100) FROM orders",
    ],
)
def test_supported_read_queries(query):
    result = compile_query(query, set(TABLES))
    assert result
    if "customers" in query.lower():
        assert '"sales_orders_v1"."customers"' in result


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM customers",
        "WITH RECURSIVE x(n) AS(SELECT 1 UNION ALL SELECT n+1 FROM x WHERE n<10) "
        "SELECT SUM(n) FROM x",
        "SELECT REPLACE(REPLACE(name,'a','aa'),'a','aa') FROM customers",
        "UPDATE products SET unit_price=0",
        "DROP TABLE customers",
        "CREATE TEMP TABLE x(a int)",
        "SELECT 1; SELECT 2",
        "SELECT 1; COMMIT; DELETE FROM orders",
        "WITH x AS (DELETE FROM customers RETURNING *) SELECT * FROM x",
        "SELECT * INTO copied FROM customers",
        "SELECT * FROM customers FOR UPDATE",
        "COPY customers TO PROGRAM 'id'",
        "SET ROLE postgres",
        "COMMIT",
        "SELECT * FROM pg_catalog.pg_authid",
        "WITH pg_authid AS(SELECT 1) SELECT * FROM pg_catalog.pg_authid",
        "WITH payments AS(SELECT 1) SELECT * FROM public.payments",
        "SELECT * FROM public.customers",
        "SELECT * FROM other.sales_orders_v1.customers",
        "SELECT * FROM generate_series(1,100)",
        "SELECT pg_read_file('/etc/passwd')",
        "SELECT pg_sleep(1)",
        "SELECT set_config('transaction_read_only','off',false)",
        "SELECT pg_notify('x','y')",
        "SELECT pg_advisory_lock(1)",
        "SELECT nextval('orders_order_id_seq')",
        "SELECT lo_import('/etc/passwd')",
        "SELECT 'pg_authid'::regclass",
        "SELECT public.lower(name) FROM customers",
        "SELECT array_agg(name) FROM customers",
        "EXPLAIN ANALYZE SELECT * FROM customers",
        "SELECT query_to_xml('DELETE FROM orders',true,true,'')",
    ],
)
def test_non_read_or_unsafe_queries_rejected(query):
    with pytest.raises(QueryRejected):
        compile_query(query, set(TABLES))


def test_comments_and_semicolon_inside_string_are_not_a_regex_boundary():
    assert compile_query("SELECT '; DELETE FROM x' AS text -- pg_sleep(5)", set())
    assert compile_query("/* safe comment */ SELECT * FROM customers;", {"customers"})


def test_client_cannot_widen_table_scope():
    with pytest.raises(QueryRejected):
        compile_query("SELECT * FROM orders", {"customers"})
    with pytest.raises(QueryRejected):
        compile_query(
            "WITH customers AS(SELECT * FROM payments) SELECT * FROM customers", {"customers"}
        )


def test_bounded_input():
    with pytest.raises(QueryRejected):
        compile_query("SELECT '" + "x" * 17000 + "'", set())
