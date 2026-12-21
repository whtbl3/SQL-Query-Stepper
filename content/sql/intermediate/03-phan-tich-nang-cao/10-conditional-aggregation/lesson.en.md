---
schema_version: 1
title: Conditional aggregation — Aggregating by condition
description: 'Lesson 10: FILTER, SUM(CASE), COUNT and percentages.'
---

# Lesson 10. Conditional aggregation — Aggregating by condition

In SQL Basic, COUNT or SUM worked out one measure per group. But the manager wants **the total orders, the completed, shipped and cancelled orders on a single row**. We can aggregate under several conditions without writing separate queries.

## SUM with CASE WHEN

Chalkline Store's data has 120 orders: completed 36, shipped 27, cancelled 26, placed 30, draft 1.

Compare a completed order with a newly placed order. Both should contribute to the total, but only one should contribute to the completed count.

```sql runnable
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders,
       SUM(CASE WHEN status = 'shipped' THEN 1 ELSE 0 END) AS shipped_orders,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders
FROM orders;
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 120 | 36 | 27 | 26 |

Every order contributes one to `COUNT(*)`. A completed order also contributes one through the first `CASE`. A placed order contributes zero to each of the three status totals displayed. This accounts for why 36, 27, and 26 do not add up to 120. A `WHERE` filter on completed orders would change the population used by every measure, including the total.

## FILTER — Choosing the input of each aggregate

### A filter for one count only

PostgreSQL supports `FILTER (WHERE condition)`:

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       COUNT(*) FILTER (WHERE status = 'shipped') AS shipped_orders,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled_orders
FROM orders;
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 120 | 36 | 27 | 26 |

The result is the same as the previous query. Unlike `WHERE` at the query level, FILTER applies only to **the aggregate function just before it**, so you can work out several measures over the same source rows.

Follow the completed order and the placed order from the previous section again. The first `COUNT(*)` has no `FILTER`, so the function receives every row of the group. The query has no `GROUP BY`, so all 120 orders form one group and both orders are counted. For `completed_orders`, PostgreSQL evaluates `status = 'completed'` on each row before passing that row to the function. The completed order gives `TRUE` and is counted. The placed order gives `FALSE`, so it does not enter this function, but it is still part of the input of the other functions on the same result row. Only rows that give `TRUE` are kept; a condition that gives `FALSE` or `NULL` skips the row, just as `WHERE` does. The `status` column in orders holds no `NULL` values, so here each order is either `TRUE` or `FALSE`.

### WHERE narrows the whole report

Keep the four functions and move the completed condition up to `WHERE`. Before you run it, predict which column still counts the placed order.

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       COUNT(*) FILTER (WHERE status = 'shipped') AS shipped_orders,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled_orders
FROM orders
WHERE status = 'completed';
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 36 | 36 | 0 | 0 |

No column counts the placed order. `WHERE` removes rows from the source before any aggregate receives them, so all four functions see only the 36 completed orders. The total drops from 120 to 36. The shipped and cancelled columns become 0 because no rows are left for their `FILTER` to keep. Put a condition in `WHERE` when the whole report is about that scope. Put it in `FILTER` when only one measure needs it.

## Working out a percentage without dividing by zero

Build the percentage from the two measures already established. Use all orders in scope as the denominator and only completed orders as the numerator.

```sql runnable
SELECT COUNT(*) AS total_orders,
       ROUND(
           COUNT(*) FILTER (WHERE status = 'completed') * 100.0
           / NULLIF(COUNT(*), 0), 2
       ) AS completed_percentage
FROM orders;
```

| total_orders | completed_percentage |
|---:|---:|
| 120 | 30.00 |

The numerator takes the 36 rows that pass `FILTER`. The denominator counts every order in the current scope, which is 120. `36 × 100.0 / 120` gives 30%. The status condition reads the status as stored. A percentage of on-time deliveries would need delivery-deadline data and a different condition for the numerator.

If the scope contains orders but none are completed, the result is 0%. If it contains no orders at all, both counts are 0 and the denominator is zero. `NULLIF` turns that zero into `NULL`, so the percentage is undefined instead of causing an error. Keep the distinction when you present the result.

## Grouping products by price threshold

```sql runnable
SELECT
    COUNT(*) FILTER (WHERE unit_price >= 50) AS high_count,
    COUNT(*) FILTER (WHERE unit_price >= 20 AND unit_price < 50) AS medium_count,
    COUNT(*) FILTER (WHERE unit_price < 20) AS low_count
FROM products
WHERE product_id BETWEEN 1 AND 5;
```

| high_count | medium_count | low_count |
|---:|---:|---:|
| 2 | 2 | 1 |

The five products cost 75, 30, 40, 50 and 10 USD; the groups hold 2, 2 and 1.

## GROUP BY, and counting correctly after a JOIN

```sql runnable
SELECT customer_id, COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY customer_id
LIMIT 5;
```

| customer_id | total_orders | completed_orders |
|---:|---:|---:|
| 1 | 9 | 3 |
| 2 | 5 | 2 |
| 3 | 5 | 2 |
| 4 | 5 | 2 |
| 5 | 5 | 1 |

Each row stands for a customer **who has orders**. To keep customers with no orders as well, LEFT JOIN from customers and count the order key with `COUNT(o.order_id)`. If you have joined order_items, the row count can grow, and COUNT(*) then counts order lines, not orders.

### A customer with no orders after a LEFT JOIN

To trace individual rows, this part uses a small sample defined inside `WITH`; it does not read the Chalkline Store tables. There are three customers, A, B and C. Customer A has four orders, customer B has one, and customer C has none.

| order_id | customer_id | status |
|---:|---|---|
| 1 | A | completed |
| 2 | A | completed |
| 3 | A | cancelled |
| 4 | A | placed |
| 5 | B | placed |

`LEFT JOIN` keeps every row of the left table. C matches no order, so C still gets one row, with `NULL` in every column that comes from orders. Predict `COUNT(*)` and `COUNT(o.order_id)` for C before you run it.

```sql runnable
WITH sample_customers(customer_id) AS (
    VALUES ('A'), ('B'), ('C')
),
sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
)
SELECT c.customer_id,
       COUNT(*) AS count_star,
       COUNT(o.order_id) AS count_order_id
FROM sample_customers c
LEFT JOIN sample_orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | count_star | count_order_id |
|---|---:|---:|
| A | 4 | 4 |
| B | 1 | 1 |
| C | 1 | 0 |

`COUNT(*)` counts rows. After the join, C has exactly one row, so it gets 1 even though C has bought nothing. `COUNT(o.order_id)` counts only non-`NULL` values. C's row has `NULL` in `o.order_id`, so C gets 0. For A and B the two counts agree, because each order sits on exactly one row.

### One order with two order lines

Now join each order's lines. Order 1 has two products, 10 and 11. Every other order has one line. After the second join, each row is an order line, no longer an order:

| customer_id | order_id | status | product_id |
|---|---:|---|---:|
| A | 1 | completed | 10 |
| A | 1 | completed | 11 |
| A | 2 | completed | 10 |
| A | 3 | cancelled | 12 |
| A | 4 | placed | 10 |
| B | 5 | placed | 11 |
| C | NULL | NULL | NULL |

Order 1 now appears on two rows. Predict A's columns before you run it.

```sql runnable
WITH sample_customers(customer_id) AS (
    VALUES ('A'), ('B'), ('C')
),
sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
),
sample_items(order_id, product_id) AS (
    VALUES (1, 10), (1, 11), (2, 10), (3, 12), (4, 10), (5, 11)
)
SELECT c.customer_id,
       COUNT(*) AS count_star,
       COUNT(o.order_id) AS count_order_id,
       COUNT(DISTINCT o.order_id) AS distinct_orders,
       COUNT(*) FILTER (WHERE o.status = 'completed') AS completed_rows,
       COUNT(DISTINCT o.order_id) FILTER (WHERE o.status = 'completed') AS completed_orders
FROM sample_customers c
LEFT JOIN sample_orders o ON o.customer_id = c.customer_id
LEFT JOIN sample_items i ON i.order_id = o.order_id
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | count_star | count_order_id | distinct_orders | completed_rows | completed_orders |
|---|---:|---:|---:|---:|---:|
| A | 5 | 5 | 4 | 3 | 2 |
| B | 1 | 1 | 1 | 0 | 0 |
| C | 1 | 0 | 0 | 0 | 0 |

For A, `COUNT(*)` is 5 and `COUNT(o.order_id)` is also 5. Both count order 1 twice, because both of its lines carry `order_id = 1`, a non-`NULL` value. `COUNT(o.order_id)` only fixes the customer with no orders; it does not fix row multiplication. The conditional count is multiplied too: `completed_rows` gives 3 although A has only two completed orders. `COUNT(DISTINCT o.order_id)` counts each order ID once, so it returns 4 and 2. C still gets 0 in every column that counts order IDs. When the unit of the report is the order, aggregate at order level before joining the lines, or count distinct order IDs as above.

## COUNT, NULL and the empty set

### COUNT(CASE …) with and without ELSE

`COUNT(expression)` counts the rows where the expression is not `NULL`. It does not care whether the value is 1 or 0. Put three ways of writing it side by side on the five sample orders from the previous section.

```sql runnable
WITH sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
)
SELECT COUNT(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS count_with_else,
       COUNT(CASE WHEN status = 'completed' THEN 1 END) AS count_without_else,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS sum_with_else,
       COUNT(*) FILTER (WHERE status = 'completed') AS count_filter
FROM sample_orders;
```

| count_with_else | count_without_else | sum_with_else | count_filter |
|---:|---:|---:|---:|
| 5 | 2 | 2 | 2 |

Follow order 3, a cancelled order. With `ELSE 0`, `CASE` returns 0 for it. Zero is not `NULL`, so `COUNT` still counts order 3, and the first column becomes 5, the number of rows. Without `ELSE`, a `CASE` whose `WHEN` branches all miss returns `NULL` by default. `COUNT` skips the `NULL` of orders 3, 4 and 5, leaving 2. `SUM` with `ELSE 0` adds 1 + 1 + 0 + 0 + 0 = 2. `COUNT(*) FILTER` gives the same result without any `CASE`.

With SUM(CASE...), ELSE 0 makes the rows that fail the condition contribute 0. Do not switch to COUNT(CASE WHEN ... THEN 1 ELSE 0 END): COUNT still counts the zeros, because they are not NULL.

### The empty set

COUNT(*) returns 0 when there are no rows. SUM on an empty set usually returns NULL, even when you wrote ELSE 0 in the CASE, because there is no row to evaluate. This matters for reports with dynamic filters.

Suppose all order IDs are positive and we filter for `order_id` = -1. `COUNT`(*) returns 0. SUM(`CASE` `WHEN` status = 'completed' THEN 1 `ELSE` 0 END) returns `NULL` because no row reaches `CASE`. If the report should show zero, put COALESCE around the aggregate.

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_filter,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_sum,
       COALESCE(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0) AS completed_sum_or_zero
FROM orders
WHERE order_id = -1;
```

| total_orders | completed_filter | completed_sum | completed_sum_or_zero |
|---:|---:|---:|---:|
| 0 | 0 | NULL | 0 |

No row gets through `WHERE`. Both counts, including the one with `FILTER`, return 0. `SUM` returns `NULL` despite `ELSE 0`, because `ELSE` only runs when there is a row to evaluate. `COALESCE(..., 0)` replaces exactly that `NULL` with 0.

## A correct calculation for the wrong question

Suppose a customer has four orders: two completed, one cancelled and one placed. “The completed share of all orders” is 2/4 = 50%. “The completed share of finished orders, meaning completed and cancelled” is 2/3. Agree on the denominator before you choose the syntax.

That is customer A in the sample. Customer B has one placed order and no finished orders yet. The query below works out both percentages for each customer, plus one column with integer division to show where the fraction is lost.

```sql runnable
WITH sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
)
SELECT customer_id,
       COUNT(*) AS all_orders,
       COUNT(*) FILTER (WHERE status IN ('completed', 'cancelled')) AS closed_orders,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'completed')
             / NULLIF(COUNT(*), 0), 2) AS pct_of_all,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'completed')
             / NULLIF(COUNT(*) FILTER (WHERE status IN ('completed', 'cancelled')), 0), 2) AS pct_of_closed,
       100 * COUNT(*) FILTER (WHERE status = 'completed')
           / NULLIF(COUNT(*) FILTER (WHERE status IN ('completed', 'cancelled')), 0) AS int_pct_of_closed
FROM sample_orders
GROUP BY customer_id
ORDER BY customer_id;
```

| customer_id | all_orders | closed_orders | pct_of_all | pct_of_closed | int_pct_of_closed |
|---|---:|---:|---:|---:|---:|
| A | 4 | 3 | 50.00 | 66.67 | 66 |
| B | 1 | 0 | 0.00 | NULL | NULL |

For A, both percentages have the numerator 2. Only the denominator changes: 4 over all orders, 3 over finished orders. `200.0 / 4` gives 50.00. `200.0 / 3` gives 66.666…, rounded to 66.67. The `int_pct_of_closed` column uses `100` instead of `100.0`. Then 100 × 2 = 200 is an integer, and PostgreSQL divides two integers by dropping the fraction, so 200 / 3 gives 66. Multiplying by `100.0` moves the calculation to the `numeric` type before the division, so the fraction survives until `ROUND`. The order matters too: if you divide the completed count by the finished count first and multiply by `100.0` afterwards, the integer division 2 / 3 runs first and gives 0.

B has an order but a numerator of 0, so `pct_of_all` is 0.00, a defined percentage. The denominator of `pct_of_closed` is 0 because B has no finished orders. `NULLIF` turns that 0 into `NULL`, and dividing by `NULL` returns `NULL` instead of a division-by-zero error.

Apply the “all orders” denominator to each customer in Chalkline Store:

```sql runnable
SELECT customer_id,
       COUNT(*) AS all_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'completed')
             / NULLIF(COUNT(*), 0), 2) AS completed_pct
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY customer_id;
```

WHERE keeps the scope to orders placed by registered customers. FILTER limits only the input of the count it is attached to; it does not remove orders from the other counts. If you put `status = 'completed'` in WHERE, both the numerator and the denominator keep only completed orders, and the percentage becomes 100% for every remaining group.

### Choosing a policy for a zero denominator

NULLIF turns a zero denominator into NULL so that nothing is divided by zero. That is only the technical expression, though; the report still has to decide whether to show “no orders yet” or 0%. The two labels mean different things. The query above creates no group for customers without orders; to keep them, start from customers and LEFT JOIN.

## PIVOT and UNPIVOT

### Move between one column per period and one row per period

The preceding example turned multiple statuses into separate count columns on one row. That is a pivot. Suppose sales sends the reverse layout. Each row represents a store, with q1 and q2 in separate columns. Store 1 has 12 and 18. Store 2 has 7 and `NULL`. The reporting pipeline needs one row per (store_id, quarter) so it can append quarter 3 or compare periods with a window function.

Before writing SQL, write four result rows: (1, Q1, 12), (1, Q2, 18), (2, Q1, 7), and (2, Q2, `NULL`). Each source row produces two distinct quarter labels. Store 2’s `NULL` records a period with a missing value. Filter it only if the specification asks for known values exclusively. `VALUES` with LATERAL expands each store’s two columns into two rows while preserving store_id.

Trace both paths from store 2. Each takes a quarter label and one cell from that same input row.

![Each store row produces two quarter rows. Store 2 produces Q1 with 7 and Q2 with NULL.](/images/lessons/sql-unpivot-rows.svg)

The Q2 cell still creates a row because `VALUES` supplies a Q2 pair for every store. Keep it when the report needs to distinguish a quarter with missing revenue from a quarter omitted entirely.

```sql
WITH store_revenue(store_id, q1, q2) AS (
  VALUES (1, 12, 18), (2, 7, NULL)
)
SELECT s.store_id, v.quarter, v.revenue
FROM store_revenue s
CROSS JOIN LATERAL (VALUES ('Q1', s.q1), ('Q2', s.q2)) AS v(quarter, revenue)
ORDER BY s.store_id, v.quarter;
```

To pivot back, group by store_id and aggregate each quarter separately, for example `SUM`(revenue) `FILTER` (`WHERE` quarter = 'Q1'). If a store has several rows for the same quarter, that aggregation combines them. Verify the (store_id, quarter) key before pivoting to distinguish intended sums from accidental duplicates. Keep missing observations as `NULL` unless the business treats them as zero.

## Summary

Conditional aggregation builds several measures with CASE or FILTER. Check the grain and the denominator of any percentage, and tell the query's WHERE apart from each function's FILTER.
