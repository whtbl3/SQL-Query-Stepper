---
schema_version: 1
title: Conditional aggregation — Aggregating by condition
description: 'Lesson 10: FILTER, SUM(CASE), COUNT and percentages.'
---

# Lesson 10. Conditional aggregation — Aggregating by condition

In SQL Basic, COUNT or SUM worked out one measure per group. But the manager wants **the total orders, the completed, shipped and cancelled orders on a single row**. We can aggregate under several conditions without writing separate queries.

## 1. SUM with CASE WHEN

Chalkline Store's data has 120 orders: completed 36, shipped 27, cancelled 26, placed 30, draft 1.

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

Each completed row gives 1 and every other row 0; SUM adds the values up. The same goes for the other statuses. Do not add the three measures and expect 120: placed and draft are still left.

## 2. FILTER — Choosing the input of each aggregate

PostgreSQL supports `FILTER (WHERE condition)`:

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       COUNT(*) FILTER (WHERE status = 'shipped') AS shipped_orders,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled_orders
FROM orders;
```

The result is the same as the previous query. Unlike `WHERE` at the query level, FILTER applies only to **the aggregate function just before it**, so you can work out several measures over the same source rows.

## 3. Working out a percentage without dividing by zero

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

This is **the share of orders whose current status is completed**, not an on-time delivery rate. `NULLIF` keeps the denominator from being 0; `100.0` keeps the division decimal.

## 4. Grouping products by price threshold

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

## 5. GROUP BY, and counting correctly after a JOIN

```sql runnable
SELECT customer_id, COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY customer_id
LIMIT 5;
```

Each row stands for a customer **who has orders**. To keep customers with no orders as well, LEFT JOIN from customers and count the order key with `COUNT(o.order_id)`. If you have joined order_items, the row count can grow, and COUNT(*) then counts order lines, not orders.

## 6. COUNT and SUM(CASE) on an empty set

COUNT(*) returns 0 when there are no rows. SUM on an empty set usually returns NULL, even when you wrote ELSE 0 in the CASE, because there is no row to evaluate. This matters for reports with dynamic filters.

## Summary

Conditional aggregation builds several measures with CASE or FILTER. Check the grain and the denominator of any percentage, and tell the query's WHERE apart from each function's FILTER.
