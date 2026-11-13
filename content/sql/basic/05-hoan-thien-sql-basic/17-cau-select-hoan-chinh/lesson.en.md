---
schema_version: 1
title: The full SELECT and its logical order
description: 'Lesson 17: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT.'
---

# Lesson 17. The full SELECT statement and its logical order

Since the start of the Basic course we have learned SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, DISTINCT and LIMIT. When many of them appear in one query, understanding **the logical order they are processed in** helps you fix mistakes and read reports correctly.

## 1. A query with many parts

Suppose we need the two statuses with the most orders, considering only statuses other than draft that have at least 27 orders.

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

The `orders` table has 120 orders: completed 36, placed 30, shipped 27, cancelled 26, draft 1. The WHERE condition removes the one draft order before grouping. HAVING removes the cancelled group, since its count is below 27. ORDER BY puts completed, placed, shipped in order; LIMIT takes only the first two rows.

## 2. Written order and logical order

| Written order | Logical processing order |
|---|---|
| SELECT | FROM |
| FROM | WHERE |
| WHERE | GROUP BY |
| GROUP BY | HAVING |
| HAVING | SELECT |
| ORDER BY | DISTINCT (if any) |
| LIMIT / OFFSET | ORDER BY → LIMIT / OFFSET |

This is a **logical** model that helps you understand SQL; it does not claim PostgreSQL physically carries out each step in exactly this sequence. The optimizer may choose a different plan, but it must keep the result's meaning.

## 3. How does WHERE differ from HAVING?

`WHERE status <> 'draft'` filters **order rows** before GROUP BY. Then `GROUP BY status` makes one summary row per status group. `HAVING COUNT(*) >= 27` keeps only **the groups** that are big enough.

Do not write `WHERE COUNT(*) >= 27` at the same query level: WHERE is not for filtering aggregate results that way.

## 4. SELECT aliases and ORDER BY

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
ORDER BY order_count DESC, status
LIMIT 3;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

PostgreSQL lets `ORDER BY order_count` use the alias of a SELECT expression. But do not use that alias in WHERE or HAVING at the same level: repeat the expression instead, for example `HAVING COUNT(*) >= 27`.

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

There is no group of several rows here, so GROUP BY is not needed. Before choosing SQL clauses, ask: is the output one row per product, per order, or per group?

## 6. Checking a long query yourself

Read the question in order: which data source; which rows to filter; what to group by; whether to filter the groups; which output columns; what to sort by; how many rows to keep. When each step has a clear job, long SQL is easier to keep under control.

## Summary

A full SELECT statement is several parts working together, each with its own role. Remember to tell the **written** order apart from the **logical processing** order, and WHERE on rows apart from HAVING on groups.
