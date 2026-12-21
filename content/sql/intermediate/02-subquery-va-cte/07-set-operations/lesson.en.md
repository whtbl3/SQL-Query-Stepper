---
schema_version: 1
title: UNION, INTERSECT and EXCEPT
description: 'Lesson 07: Combining SELECT result sets and handling duplicate rows.'
---

# Lesson 07. UNION, INTERSECT and EXCEPT

You have a list of statuses from each of two groups of orders. Your manager wants to know which statuses occur in either group, which occur in both, and which occur only in the first group. These are **set operations** on the rows returned by two `SELECT` queries. Pick one status in both groups and follow it through all three results.

## Two groups of statuses to compare

Group A holds the statuses of orders 1 and 4: `completed`, `shipped`. Group B holds the statuses of orders 4 and 5: `shipped`, `placed`.

| Group A | Group B |
|---|---|
| completed | shipped |
| shipped | placed |

## UNION and UNION ALL

Both branches select only `status`. Mark the value `shipped` in each input, then predict the result if the report wants each observed status once.

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
UNION
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |
| placed |
| shipped |

The two `shipped` rows match in every selected column, so `UNION` returns just one of them. `UNION ALL` adds the number of occurrences from the two branches. With the same `ORDER BY`, the four result rows are `completed`, `placed`, `shipped`, `shipped`.

### The selected columns determine which rows are duplicates

Take order 1 in the left branch and order 2 in the right. Both are `completed`. Predict the row count when each branch selects only `status`.

```sql runnable
SELECT status FROM orders WHERE order_id = 1
UNION
SELECT status FROM orders WHERE order_id = 2;
```

| status |
| --- |
| completed |

Now add `order_id` to both branches. `UNION` compares each whole selected row for duplicates. The rows share a status, but their IDs differ, so both appear in the result.

```sql runnable
SELECT order_id, status FROM orders WHERE order_id = 1
UNION
SELECT order_id, status FROM orders WHERE order_id = 2
ORDER BY order_id;
```

| order_id | status |
| ---: | --- |
| 1 | completed |
| 2 | completed |

## INTERSECT — What both share

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
INTERSECT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| shipped |

`completed` from A is absent from B. `shipped` appears in both groups and goes into the result. `placed` appears only in B. Swapping the branches still gives `shipped`. The position of each branch matters when the question changes to “what appears only in the first group?”

## EXCEPT — What differs

Read the expression in order. Start with the rows of the first query and cross out any row you can also find in the second.

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
EXCEPT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |

The first set contains `completed` and `shipped`. The second contains `shipped` and `placed`. Cross out `shipped` and keep `completed`. Swapping the branches makes `placed` the surviving row. This matters when a reconciliation report asks which records are missing from a particular source.

Follow `shipped` across the three results. It starts in both A and B.

![UNION returns three statuses. INTERSECT returns shipped, and A EXCEPT B returns completed.](/images/lessons/sql-set-operations.svg)

## Rules for columns and data types

The SELECTs being combined must have **the same number of columns**, and the types in the same positions must be compatible. SQL matches columns **by position**; it does not pair them by name or meaning. Two SELECTs of `(customer_id, name)` can be combined with UNION, but a two-column SELECT with a one-column SELECT is not valid.

If the first query selects `order_id`, amount and the second selects amount, `order_id`, matching column names do not rearrange values. Row (25, 102) from the second query can be read as order 25 with amount 102. Use the same column order and inspect a sample row from each side.

## EXCEPT ALL

### Reconcile repeated records across two sources

A delivery file has two rows for `PEN` and one for `BOOK`. The receiving log has one `PEN`. To find SKU values entirely absent from the log, `EXCEPT` gives `BOOK`. To reconcile **record counts**, one `PEN` is still missing because the delivery lists two and receiving lists one. `EXCEPT ALL` keeps each value `max(left count − right count, 0)` times.

```sql runnable
WITH shipped(sku) AS (VALUES ('PEN'), ('PEN'), ('BOOK')),
received(sku) AS (VALUES ('PEN'))
SELECT sku FROM shipped
EXCEPT ALL
SELECT sku FROM received
ORDER BY sku;
```

| sku |
| --- |
| BOOK |
| PEN |

Removing `ALL` leaves only `BOOK`. If the receiving log has three `PEN` rows, `EXCEPT ALL` keeps `max(2 − 3, 0) = 0` rows for `PEN` and still keeps one `BOOK`. `INTERSECT ALL` keeps the smaller count from the two sides. In the original example this gives one shared `PEN` and no `BOOK`. If the file has a unique shipment-line ID, reconciling by that ID identifies the specific missing record.

## NULL and the order of the result

`UNION`, `INTERSECT`, and `EXCEPT` remove duplicates by default. For example, `SELECT NULL::int UNION SELECT NULL::int` returns one `NULL` row because the duplicate check treats those rows as identical. `UNION ALL` keeps both.

When combining IDs 2 and 1, the order of the branches gives no guarantee about the result order. `SELECT 2 AS order_id UNION SELECT 1 ORDER BY order_id` sorts the full result and returns 1 followed by 2.

Without parentheses, PostgreSQL groups `UNION` and `EXCEPT` from left to right. `INTERSECT` binds more tightly than either. Keep groups A and B from the start of the lesson and add group C, containing only `shipped` from order 4. Use parentheses to see how grouping changes which statuses survive. [PostgreSQL 16 — Combining queries](https://www.postgresql.org/docs/16/queries-union.html)

| Expression | Equivalent grouping | Remaining statuses |
| --- | --- | --- |
| `A UNION B EXCEPT C` | `(A UNION B) EXCEPT C` | `completed`, `placed` |
| `A UNION B INTERSECT C` | `A UNION (B INTERSECT C)` | `completed`, `shipped` |

Try `A UNION (B EXCEPT C)`. The expression in parentheses leaves `placed`, then `UNION` adds both statuses from A. This time `shipped` appears in the result.

## Can identical rows represent separate events?

Suppose the online shop records two sales of product A, and the physical store records one sale of A and one of B. If each row is a transaction, `UNION ALL` keeps all three sales of A. `UNION` keeps one A when you select just the product code, losing the number of sales.

```sql
WITH web(product_code) AS (VALUES ('A'), ('A')),
     store(product_code) AS (VALUES ('A'), ('B'))
SELECT product_code FROM web
UNION ALL
SELECT product_code FROM store
ORDER BY product_code;
```

The result is A, A, A, B. With `UNION`, it is A, B. Choose according to what a row represents, either **a sale** or **a product code that occurred**.

### Read the direction of EXCEPT

“Registered without paying” uses registrations `EXCEPT` payments. Swapping the branches asks which payers have no registration. `INTERSECT` gives the customers in both groups.

Keep the meaning of each column aligned across the two branches. A city and a product code can both be text, but they describe different things. To preserve the source, add a source label column to both branches. That label also participates in the duplicate check for `UNION`.

## Summary

UNION stacks rows without duplicates, UNION ALL keeps duplicates, INTERSECT takes what both share, and EXCEPT takes what only the first query has. Unlike JOIN, these operations work on **the sets of rows that SELECTs return**.
