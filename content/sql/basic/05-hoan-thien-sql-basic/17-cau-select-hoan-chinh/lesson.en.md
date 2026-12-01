---
schema_version: 1
title: The full SELECT and its logical order
description: 'Lesson 17: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT.'
---

# Lesson 17. The full SELECT statement and its logical order

The manager wants the two statuses with the most orders. Draft orders are excluded and each status needs at least 27 orders. Follow each stage to see where the status counts come from and why only two rows reach the manager.

## 1. A query with many parts

In the GROUP BY and HAVING lesson, we grouped each customer's orders and kept customers with at least two completed orders. Here each output row represents a **status**, so we group by `status`. Order 120 is the only draft. `WHERE` removes it, then `GROUP BY` groups the other 119 orders into four statuses. Read their counts before applying the threshold of 27.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
ORDER BY status;
```

| status | order_count |
| --- | ---: |
| cancelled | 26 |
| completed | 36 |
| placed | 30 |
| shipped | 27 |

`HAVING` drops the `cancelled` group with 26 orders. The `shipped` group qualifies with exactly 27. The report has space for two groups, so sort the three qualifying groups by order count and apply `LIMIT 2`.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status
LIMIT 2;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

Order 4 counts towards the 27 orders in `shipped`. That group sorts third and stops at `LIMIT`. Order 13 counts towards the 26 orders in `cancelled`. That group stops earlier, at `HAVING`.

## 2. Written order and logical order

| Written order | Logical processing order |
|---|---|
| `SELECT` (write `DISTINCT` right after `SELECT` when needed) | `FROM` |
| `FROM` | `WHERE` |
| `WHERE` | `GROUP BY` |
| `GROUP BY` | `HAVING` |
| `HAVING` | `SELECT` |
| `ORDER BY` | `DISTINCT` (if present) |
| `LIMIT` / `OFFSET` | `ORDER BY` |
| | `OFFSET` skips rows, then `LIMIT` takes the requested number |

Trace one order from `orders` into its status group. If its status is `draft`, it stops at `WHERE`. The remaining orders count towards their respective groups. `HAVING` checks each count, then `LIMIT` takes the first two groups after sorting.

![The orders report filters out drafts, groups orders by status, keeps groups of at least 27, then sorts and takes two rows.](/images/lessons/sql-query-flow.svg)

The diagram shows the logical order for reading the query. PostgreSQL may choose a different execution plan and produce the same result. For example, it can evaluate an output expression after sorting and limiting if the expression is unused by `DISTINCT`, `ORDER BY`, and `GROUP BY`. In the EXPLAIN lesson, we will read plan nodes and their `loops` counts to see how PostgreSQL executed a particular query.

### Choose the columns, then check for duplicate rows

Look at the prices of products 1, 4, and 9. Each product contributes a row. Two products share the price 50, and PostgreSQL defaults to `SELECT ALL`, so both rows with that price remain.

```sql runnable
SELECT unit_price
FROM products
WHERE product_id IN (1, 4, 9)
ORDER BY unit_price;
```

| unit_price |
|---:|
| 50.00 |
| 50.00 |
| 75.00 |

Add `DISTINCT` immediately after `SELECT` to list each price once. PostgreSQL checks for duplicate result rows after selecting the columns. Each row here has just one price cell, so the two `50.00` rows collapse into one. If you also include `product_id` in `SELECT DISTINCT`, those two rows still have different IDs and both survive.

```sql runnable
SELECT DISTINCT unit_price
FROM products
WHERE product_id IN (1, 4, 9)
ORDER BY unit_price;
```

| unit_price |
|---:|
| 50.00 |
| 75.00 |

## 3. How does WHERE differ from HAVING?

`WHERE status <> 'draft'` filters **order rows** before GROUP BY. Then `GROUP BY status` makes one summary row per status group. `HAVING COUNT(*) >= 27` keeps only **the groups** that are big enough.

Do not write `WHERE COUNT(*) >= 27` at the same query level: WHERE is not for filtering aggregate results that way.

Return to the five orders in the GROUP BY and HAVING lesson. `WHERE status = 'completed'` removes placed order 12 and cancelled order 51. Three orders remain. Group by customer ID and the counts are 2 and 1. `HAVING COUNT(*) >= 2` drops customer 2's group. Changing the report from customers to statuses changes the grouping key, but the two filters still act in the same order.

## 4. SELECT aliases and ORDER BY

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

This is the opening report with just `LIMIT 2` removed. `HAVING` keeps three groups, so `shipped` now appears in third place. Go back to the opening query, remove only `HAVING`, and keep `LIMIT 2`. All four groups then reach the sort. `cancelled` has 26 orders and comes fourth, so the final rows are still `completed` and `placed`. Checking the groups at each stage shows what each clause did.

PostgreSQL lets `ORDER BY order_count` use an **alias**, the name given to a result column with `AS`. `GROUP BY` can also use a simple column alias when it names an expression that works as a grouping key. For example, write `SELECT status AS order_status, COUNT(*)` and then `GROUP BY order_status`. `WHERE` and `HAVING` at the same query level look up input columns in their respective scopes. To filter groups by order count, write the `COUNT(*)` expression again in `HAVING`.

### Use logical order to diagnose an error

A common mistake is to read the statement in the order it is written. Since `AS order_count` appears on the first line, it is tempting to assume that `HAVING` can use that name.

```sql
SELECT status, COUNT(*) AS order_count
FROM orders
WHERE status <> 'draft'
GROUP BY status
HAVING order_count >= 27;
```

PostgreSQL reports `column "order_count" does not exist`. `HAVING` looks for `order_count` among its input columns, and `orders` has no column by that name. Use `HAVING COUNT(*) >= 27` to calculate the count from the rows in each group. With `ORDER BY order_count DESC, status` and `LIMIT 2` from the opening example, the result is again `completed = 36` and `placed = 30`.

## 5. Not every query needs GROUP BY

To rank the three products with the highest stock value among the first five, we calculate directly on each row:

```sql runnable
SELECT
    product_id,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY inventory_value DESC, product_id
LIMIT 3;
```

| product_id | inventory_value |
|---:|---:|
| 1 | 7575.00 |
| 4 | 5200.00 |
| 3 | 4120.00 |

The multiplication happens on each row, so `SELECT` works directly at the product level. Remove just `LIMIT 3` and the result keeps all five products in the order `1, 4, 3, 2, 5`. Keep `LIMIT 3` and remove only `ORDER BY`, and PostgreSQL can return any three of the five rows that pass `WHERE`. To get the three highest values, you need both the ranking rule and the limit.

## 6. Checking a long query yourself

Read the question in order: which data source; which rows to filter; what to group by; whether to filter the groups; which output columns; what to sort by; how many rows to keep. When each step has a clear job, long SQL is easier to keep under control.

## Build a long query in small versions

Find price points shared by at least two in-stock products and list the largest groups first. Start by reading `product_id`, `unit_price`, and `stock_quantity` to see a source row. Filter to `stock_quantity > 0`, check which products remain, then group by price and count the rows.

```sql runnable
SELECT unit_price, COUNT(*) AS product_count
FROM products
WHERE stock_quantity > 0
GROUP BY unit_price
HAVING COUNT(*) >= 2
ORDER BY product_count DESC, unit_price;
```

Before `GROUP BY`, each row is a product. Afterwards each row is a price. `HAVING` checks the number of products in each group, and the final sort uses price to break ties.

## Summary

A full SELECT statement is several parts working together, each with its own role. Remember to tell the **written** order apart from the **logical processing** order, and WHERE on rows apart from HAVING on groups.
