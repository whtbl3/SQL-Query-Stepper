---
schema_version: 1
title: "Write efficient queries that answer the right question"
description: "Use an existence test when the result needs customers rather than their matching orders."
---

# Write efficient queries that preserve the result

Operations needs to send one notice to every customer who has completed at least one order. Customer 1 has two completed orders, 101 and 102. Customer 2 has draft order 103. Customer 3 has never ordered. Use these three sample customers to compare two approaches. One builds customer–order pairs and reduces them to customer IDs. The other asks directly whether each customer has a qualifying order.

## JOIN and DISTINCT

### See what the join produces before removing duplicates

Join the same customer ID and accept completed orders only. Customer 1 produces two pairs. Customer 2 has a matching ID in order 103, but the order is a draft. Customer 3 has no pair either.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id, o.order_id
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'completed'
ORDER BY c.customer_id, o.order_id;
```

| customer_id | order_id |
| ---: | ---: |
| 1 | 101 |
| 1 | 102 |

Replace the select list with `SELECT DISTINCT c.customer_id` and order by customer ID alone. The two rows for ID 1 collapse to one, giving the right mailing list. That step removes duplicates because the join represented every eligible order. Include `order_id` in the distinct select list and the pairs differ again, so customer 1 appears twice.

## EXISTS

### Ask a yes-or-no question for each customer

We do not need order details to send a notice. Order 101 is enough to answer yes for customer 1. Order 102 is still a valid order, but it does not add another customer row. Customers 2 and 3 have no order satisfying both the customer ID and the status.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id
FROM customers AS c
WHERE EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id AND o.status = 'completed'
)
ORDER BY c.customer_id;
```

| customer_id |
| ---: |
| 1 |

![EXISTS keeps a customer row at most once, even when several orders match.](/images/lessons/sql-advanced-29-efficient-queries.svg)

Read `o.customer_id = c.customer_id` when the outer row becomes customer 2. The right-hand value is now 2. Order 103 is the only one with that ID, and it is a draft. Remove the ID condition and customers 2 and 3 both receive `true` because the inner query now finds customer 1's completed orders.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id
FROM customers AS c
WHERE EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.status = 'completed'
)
ORDER BY c.customer_id;
```

| customer_id |
| ---: |
| 1 |
| 2 |
| 3 |

The subquery no longer reads anything from the customer row, so it gives the same answer for every outer row: a completed order exists. All three customers pass the filter. In both forms, the order 1, 2, 3 comes from the final `ORDER BY c.customer_id`. Neither `DISTINCT` nor `EXISTS` promises a row order.

## Read the extra work in the plan

Both `JOIN` with `DISTINCT` and `EXISTS` can answer this report correctly. With EXPLAIN, check whether the plan builds order detail rows and eliminates duplicates or uses a join that only needs to know whether a match exists, called a *semi-join*. The two plans below were measured on PostgreSQL 16.15 with the Chalkline Store `customers` table (30 customers) and `orders` table (120 orders, 36 completed). `COSTS OFF` hides the cost estimates, and `TIMING OFF` and `SUMMARY OFF` hide the timings, so the plans show only actual row counts. Read from the most indented node upward. The JOIN-then-DISTINCT form:

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT DISTINCT c.customer_id
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'completed';
```

```text
HashAggregate (actual rows=25 loops=1)
  Group Key: c.customer_id
  Batches: 1  Memory Usage: 24kB
  ->  Hash Join (actual rows=36 loops=1)
        Hash Cond: (o.customer_id = c.customer_id)
        ->  Seq Scan on orders o (actual rows=36 loops=1)
              Filter: (status = 'completed'::text)
              Rows Removed by Filter: 84
        ->  Hash (actual rows=30 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 10kB
              ->  Seq Scan on customers c (actual rows=30 loops=1)
```

`Seq Scan on orders` keeps the 36 completed orders and removes the other 84. `Hash Join` matches them with the 30 customers and produces 36 customer–order pairs, one per order. `HashAggregate` with `Group Key: c.customer_id` is the `DISTINCT` step: it reduces the 36 pairs to 25 customers. The 11 rows removed here are extra work, created because the join represented each order while the report needs only each customer. The `EXISTS` form:

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT c.customer_id
FROM customers AS c
WHERE EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id AND o.status = 'completed'
);
```

```text
Hash Semi Join (actual rows=25 loops=1)
  Hash Cond: (c.customer_id = o.customer_id)
  ->  Seq Scan on customers c (actual rows=30 loops=1)
  ->  Hash (actual rows=36 loops=1)
        Buckets: 1024  Batches: 1  Memory Usage: 10kB
        ->  Seq Scan on orders o (actual rows=36 loops=1)
              Filter: (status = 'completed'::text)
              Rows Removed by Filter: 84
```

`Hash Semi Join` returns each customer at most once at the join itself. It emits 25 customers and needs no duplicate-removal node above it. The `Hash` node still loads all 36 completed orders, so the semi-join does not read fewer orders. What disappears is the 36 intermediate pairs and the 36 → 25 grouping step. This is a plan observed on this version and data, not a rule. PostgreSQL can transform the query. With different data, indexes or versions, both forms may get the same plan, or the JOIN form may be faster. Use measured rows and work on representative data to decide which form performs better. If the request changes to listing **each order** for inspection, the two rows from the first JOIN are what the report needs.

## LEFT JOIN when the report needs zero counts

If the manager asks for a count for every customer, use the same data and switch to `LEFT JOIN`. Keep the status test in `ON`. The join produces two real pairs for customer 1. Customers 2 and 3 each get a row with a null order ID. After `GROUP BY c.customer_id`, `COUNT(o.order_id)` returns 2, 0, and 0. Verify that output shape before choosing a faster way to read it.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id, COUNT(o.order_id) AS completed_orders
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'completed'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | completed_orders |
| ---: | ---: |
| 1 | 2 |
| 2 | 0 |
| 3 | 0 |

A common “optimization” mistake is to move the status test into `WHERE` to tidy the query or in the hope of filtering earlier. Predict the row count before running it.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id, COUNT(o.order_id) AS completed_orders
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.customer_id
WHERE o.status = 'completed'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | completed_orders |
| ---: | ---: |
| 1 | 2 |

`ON` decides which orders are matched with a customer. A customer with no matched order is still kept by `LEFT JOIN`, with NULL in the order columns. `WHERE` runs after the join and filters its result. Customer 2 is matched with draft order 103, so `o.status` is `'draft'`. Customer 3 has no order, so `o.status` is NULL, and `NULL = 'completed'` gives UNKNOWN. Both rows are removed, so the zero-count customers disappear and the `LEFT JOIN` returns what a plain `JOIN` would. A condition on the right-hand table that selects which rows to match belongs in `ON`.

## Generated Grid and NOT EXISTS

### Find missing cells without building a complete historical grid

Return to the [Generated Grid example](/#/lesson/sql-intermediate-cte/learn). This report covers two active payment methods and two selected days. Generate those four method–day pairs first, then use `NOT EXISTS` on **both keys**. Two card transactions on day 2 fill the card cell once. Neither transaction fills the card cell for day 3.

In that example, card has two successful charges on day 2 (701 and 702), and bank transfer has one charge exactly at the start of day 3 (703). The day 3 card charge (704) failed, so it fills no cell. The `NOT EXISTS` query in the CTE lesson returns exactly two missing cells:

| reconciliation_day | method |
| --- | --- |
| 2025-01-02 | bank_transfer |
| 2025-01-03 | card |

The card cell for day 2 does not appear even though it matches two transactions, because `NOT EXISTS` only asks whether a matching row exists. The card cell for day 3 is still missing because the match requires both the method and the day range, so 701 and 702 cannot fill it.

A year of dates crossed with hundreds of methods makes the intermediate result harder to check. Start with the methods and dates in the report. Read the candidate count first: 2 × 2 = 4. Then use the [Execution Plan lesson](/#/lesson/sql-intermediate-explain-plan/learn) to compare the actual row count at the grid step with what you expected. Check both the cells you asked SQL to generate and how many rows it processed to find the missing ones.

## Summary

Optimization starts by asking for exactly the work the request needs. Compact syntax, more CTEs or an index are only means; correctness and evidence decide the choice.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/using-explain.html)
