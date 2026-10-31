"""The tables a query reads, with the columns it uses from each (spec 019)."""

from sqlstepper.sources import tables_used


def used(engine, sql):
    return [(t["name"], t["alias"], t["kind"], t["columns"]) for t in tables_used(sql, engine)]


def test_plain_table_and_columns(engine):
    assert used(engine, "SELECT name FROM customers WHERE customer_id > 1") == [
        ("customers", None, "table", ["customer_id", "name"]),
    ]


def test_aliases_and_unqualified_names_resolve(engine):
    sql = (
        "SELECT c.name, status FROM customers c "
        "JOIN orders o ON o.customer_id = c.customer_id ORDER BY order_id"
    )
    assert used(engine, sql) == [
        ("customers", "c", "table", ["customer_id", "name"]),
        ("orders", "o", "table", ["order_id", "customer_id", "status"]),
    ]


def test_star_uses_every_column(engine):
    assert used(engine, "SELECT * FROM payments") == [
        ("payments", None, "table", ["order_id", "amount"]),
    ]


def test_ctes_and_the_tables_inside_them(engine):
    sql = (
        "WITH big AS (SELECT * FROM orders WHERE order_id > 2) "
        "SELECT c.name FROM customers c JOIN big b ON b.customer_id = c.customer_id"
    )
    assert used(engine, sql) == [
        ("orders", None, "table", ["order_id", "customer_id", "status"]),
        ("customers", "c", "table", ["customer_id", "name"]),
        ("big", "b", "cte", ["customer_id"]),
    ]


def test_derived_tables_and_subqueries(engine):
    sql = (
        "SELECT t.n FROM (SELECT COUNT(*) AS n FROM orders) AS t "
        "WHERE t.n > (SELECT MIN(amount) FROM payments p)"
    )
    assert used(engine, sql) == [
        ("t", None, "subquery", ["n"]),
        ("orders", None, "table", []),
        ("payments", "p", "table", ["amount"]),
    ]


def test_self_join_lists_each_alias(engine):
    sql = "SELECT a.name FROM customers a JOIN customers b ON a.customer_id = b.customer_id + 1"
    assert used(engine, sql) == [
        ("customers", "a", "table", ["customer_id", "name"]),
        ("customers", "b", "table", ["customer_id"]),
    ]


def test_set_operations(engine):
    sql = "SELECT customer_id FROM orders UNION SELECT customer_id FROM customers"
    assert used(engine, sql) == [
        ("orders", None, "table", ["customer_id"]),
        ("customers", None, "table", ["customer_id"]),
    ]


def test_falls_back_to_tables_only(engine):
    # A column no table has: the query fails in DuckDB, the list still names the table.
    assert used(engine, "SELECT nope FROM customers") == [("customers", None, "table", [])]
    assert used(engine, "SELECT") == []
