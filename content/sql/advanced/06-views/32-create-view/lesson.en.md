---
schema_version: 1
title: "CREATE VIEW as a named query"
description: "Read a view before and after its underlying rows change."
---

# CREATE VIEW as a named query

Two screens need the same list of paid orders. A view puts that definition in one place. To see what it stores, read it before and after an order changes in the source table.

## CREATE VIEW

### Read paid orders again after the source changes

We read the same view twice. On the first read, order 101 is paid and order 102 is still `placed`. Between the two reads, the `UPDATE` changes only the status in the source table. For comparison, the block also copies the view's result into a table with `CREATE TABLE AS` before the `UPDATE` runs. Write down the result of all three `SELECT` statements first.

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL,
    amount numeric(10, 2) NOT NULL
);
INSERT INTO demo_orders VALUES (101, 'paid', 30), (102, 'placed', 20);
CREATE TEMP VIEW demo_paid_orders AS
SELECT order_id, amount
FROM demo_orders
WHERE status = 'paid';
SELECT * FROM demo_paid_orders ORDER BY order_id;
CREATE TEMP TABLE demo_paid_snapshot AS
SELECT * FROM demo_paid_orders;
UPDATE demo_orders SET status = 'paid' WHERE order_id = 102;
SELECT * FROM demo_paid_orders ORDER BY order_id;
SELECT * FROM demo_paid_snapshot ORDER BY order_id;
```

```text
 order_id | amount
----------+--------
      101 |  30.00
(1 row)

 order_id | amount
----------+--------
      101 |  30.00
      102 |  20.00
(2 rows)

 order_id | amount
----------+--------
      101 |  30.00
(1 row)
```

The first read shows order 101 and amount `30.00`. After order 102 changes to `paid`, the second read shows both 101 and 102 with amount `20.00`. `CREATE VIEW` stored the rule “read the order ID and amount of `paid` rows”, not any rows. Each time the view is read, PostgreSQL applies that rule to the data visible to the query at that moment. The `demo_paid_snapshot` table is different: it stored the rows when it was created, so it still has only order 101 until it is created again.

![Order 102 starts outside the predicate. After its status changes, the same view includes it.](/images/lessons/sql-advanced-32-create-view.svg)

The block uses `CREATE TEMP VIEW` because `demo_orders` is a temporary table. A temporary view lives only in the current session and disappears when the session closes, along with the temporary table. A view that references a temporary table is always temporary. If you write `CREATE VIEW` without `TEMP`, PostgreSQL still creates a temporary view and reports `NOTICE:  view "demo_paid_orders" will be a temporary view`. Writing `TEMP` explicitly shows that intent to the reader.

Try moving order 101 out of `paid`. The next read shows only order 102. Two screens reading the view apply the same definition without copying the condition. The next step is choosing a name and a column list so that callers know exactly what they receive.

## The view's row grain

### One row per order or one row per line item

Each row of `demo_paid_orders` is one order. When a view contains a `JOIN`, its grain follows the "many" side of the join. Add a line-item table: order 101 has two items, order 102 has one. Predict the row count of the new view.

```sql
CREATE TEMP TABLE demo_order_items (
    order_id integer NOT NULL REFERENCES demo_orders,
    sku text NOT NULL,
    line_amount numeric(10, 2) NOT NULL
);
INSERT INTO demo_order_items VALUES
    (101, 'PEN', 10), (101, 'BOOK', 20), (102, 'BAG', 20);
CREATE TEMP VIEW demo_paid_order_lines AS
SELECT o.order_id, i.sku, i.line_amount
FROM demo_orders AS o
JOIN demo_order_items AS i ON i.order_id = o.order_id
WHERE o.status = 'paid';
SELECT * FROM demo_paid_order_lines ORDER BY order_id, sku;
SELECT count(*) AS line_rows, count(DISTINCT order_id) AS orders
FROM demo_paid_order_lines;
```

```text
 order_id | sku  | line_amount
----------+------+-------------
      101 | BOOK |       20.00
      101 | PEN  |       10.00
      102 | BAG  |       20.00
(3 rows)

 line_rows | orders
-----------+--------
         3 |      2
(1 row)
```

Both orders are `paid`, yet the view returns three rows: each row is one line item of a paid order. Anyone who counts `count(*)` on this view to get “number of paid orders” gets 3 instead of 2. The name `demo_paid_order_lines` states the grain. Row grain is part of the contract between a view and its callers, just like the column names.

## The column list is fixed when the view is created

### `SELECT *` in the definition does not follow the source table

List `order_id` and `amount` so that applications reading the view know exactly which columns they receive. A natural question: if the view's definition uses `SELECT *`, does a column later added to the source table appear automatically? Predict before running.

```sql
CREATE TEMP VIEW demo_orders_all AS
SELECT * FROM demo_orders;
ALTER TABLE demo_orders ADD COLUMN internal_note text;
SELECT * FROM demo_orders_all ORDER BY order_id;
```

```text
 order_id | status | amount
----------+--------+--------
      101 | paid   |  30.00
      102 | paid   |  20.00
(2 rows)
```

There is no `internal_note`. PostgreSQL expands `*` into a column list at `CREATE VIEW` time and stores that list (`order_id, status, amount`). So whether the definition uses `*` or names the columns, a column added to the source does not appear in the view. The real risk lies with callers that write `SELECT * FROM view`: when the view is replaced by a definition with extra columns, their result changes shape without a single character of their query changing.

### Replacing the definition and dependencies

`CREATE OR REPLACE VIEW` may only add new columns at the end of the list. It cannot drop, rename, or change the type of an existing column. In the other direction, the source table is held too: PostgreSQL records that the view depends on the table and the columns it uses (a dependency). The psql transcript below shows four changes rejected on PostgreSQL 16. Each message sits directly under its statement.

```text
CREATE OR REPLACE TEMP VIEW demo_paid_orders AS
SELECT order_id
FROM demo_orders
WHERE status = 'paid';
ERROR:  cannot drop columns from view
CREATE OR REPLACE TEMP VIEW demo_paid_orders AS
SELECT order_id, amount AS total
FROM demo_orders
WHERE status = 'paid';
ERROR:  cannot change name of view column "amount" to "total"
HINT:  Use ALTER VIEW ... RENAME COLUMN ... to change name of view column instead.
ALTER TABLE demo_orders DROP COLUMN status;
ERROR:  cannot drop column status of table demo_orders because other objects depend on it
DETAIL:  view demo_paid_orders depends on column status of table demo_orders
view demo_paid_order_lines depends on column status of table demo_orders
view demo_orders_all depends on column status of table demo_orders
HINT:  Use DROP ... CASCADE to drop the dependent objects too.
DROP TABLE demo_orders;
ERROR:  cannot drop table demo_orders because other objects depend on it
DETAIL:  view demo_paid_orders depends on table demo_orders
constraint demo_order_items_order_id_fkey on table demo_order_items depends on table demo_orders
view demo_paid_order_lines depends on table demo_orders
view demo_orders_all depends on table demo_orders
HINT:  Use DROP ... CASCADE to drop the dependent objects too.
```

`CASCADE` also drops the dependent views, so use it only when you know who reads them. To drop or retype a view column, you must `DROP VIEW` and create it again, and other views built on it are affected too.

Column names are not the whole contract. The report runs `SELECT order_id, amount FROM demo_paid_orders`, and `SUM(amount)` over the view changes from `30.00` to `50.00` after order 102 is paid. If the team changes amount from 30 in item value to 33 including fees, the report still runs but the measure changes meaning. View users rely on the column names, the row grain, the `paid` rule, and what the amount measures.

## A view does not make a query faster

### The view is replaced by its definition

A view precomputes nothing. When a query mentions a view, PostgreSQL's rewriter replaces the view name with its stored definition, and the planner then plans the combined query. `SELECT * FROM demo_paid_orders WHERE order_id = 101` is planned like `SELECT order_id, amount FROM demo_orders WHERE status = 'paid' AND order_id = 101`. Both predicates, one from the view and one from the caller, can be pushed down into the table scan.

```sql
EXPLAIN (COSTS OFF)
SELECT * FROM demo_paid_orders WHERE order_id = 101;
```

```text
 Index Scan using demo_orders_pkey on demo_orders
   Index Cond: (order_id = 101)
   Filter: (status = 'paid'::text)
```

Plan measured on PostgreSQL 16.15, a two-row temporary table without `ANALYZE`, default settings, `COSTS OFF`. No node in the plan carries the view's name. The caller's predicate becomes the `Index Cond` on the primary key, and the view's `paid` predicate becomes a `Filter` on the same scan. The consequence: a view is exactly as fast or slow as the combined query. If the definition contains a heavy join or aggregate, every read runs that work again. To diagnose a slow read, inspect `EXPLAIN` for the query on the view as you would for any query.

For precomputed results, a materialized view is a different option. It stores the result like the snapshot table above and changes only when you run `REFRESH MATERIALIZED VIEW`, so it adds storage cost, refresh cost, and data delay.

## Key takeaways

- An ordinary view stores a query, not data. Each read runs again on the currently visible data, unlike a `CREATE TABLE AS` snapshot.
- The column list is fixed when the view is created, even with `*`. `CREATE OR REPLACE VIEW` can only add columns at the end. Dependencies block dropping a source column or table that the view uses.
- Row grain, the filter rule, and column meaning form the contract with callers.
- A view is replaced by its definition before planning. It does not make the query faster, so measure separately when performance is the goal.

## Further reading

[PostgreSQL 16: Views](https://www.postgresql.org/docs/16/tutorial-views.html) · [CREATE VIEW](https://www.postgresql.org/docs/16/sql-createview.html)
