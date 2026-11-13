---
schema_version: 1
title: INNER JOIN — Combining data from two tables
description: 'Lesson 01: INNER JOIN, join keys, aliases and one-to-many relationships.'
---

# Lesson 01. INNER JOIN — Combining data from two tables

In SQL Basic you queried one table at a time and learned about Primary Keys, Foreign Keys, and one-to-one, one-to-many and many-to-many relationships. Now we use those same relationships to get information from **several tables in one query**.

The Chalkline Store manager wants to see each order's ID, its status and the name of the person who placed it. The `orders` table holds the orders, while `customers` holds the customer names. The `customer_id` column links them.

## 1. Primary and foreign keys are the bridge

| Table | Key | Role |
|---|---|---|
| `customers` | `customer_id` (PK) | Identifies each customer uniquely |
| `orders` | `customer_id` (FK) | Says which customer an order belongs to |

For example, `orders.order_id=1` is linked to `customer_id=2`, and `customers.customer_id=2` is named `Alex Rivers`. Order 7, on the other hand, has `customer_id=NULL` because it was placed by a guest.

## 2. Writing your first INNER JOIN

```sql runnable
SELECT o.order_id, c.name AS customer_name, o.status
FROM orders AS o
INNER JOIN customers AS c
    ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 2, 3, 7)
ORDER BY o.order_id;
```

| order_id | customer_name | status |
|---:|---|---|
| 1 | Alex Rivers | completed |
| 2 | `  ALEX RIVERS  ` | completed |
| 3 | Customer 4 | completed |

Order 7 does not appear because the ON condition finds no matching customer. **INNER JOIN keeps only the pairs of rows that meet the join condition.** `o` and `c` are aliases: they keep the query short and make clear which table each column comes from.

## 3. ON and WHERE have separate jobs

`ON o.customer_id = c.customer_id` defines how the two tables are matched. `WHERE o.status = 'completed'` filters the rows after they have been combined. When we study OUTER JOINs, where you put a condition also affects which unmatched rows are kept.

```sql runnable
SELECT o.order_id, c.customer_id, c.name
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id BETWEEN 1 AND 3
ORDER BY o.order_id;
```

| order_id | customer_id | name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 2 | 3 | `  ALEX RIVERS  ` |
| 3 | 4 | Customer 4 |

Both tables have `customer_id`; write `o.customer_id` or `c.customer_id` instead of an ambiguous `customer_id` in SELECT.

## 4. Cardinality and the grain of the result

One customer can place many orders: a **one-to-many (1–N)** relationship. So a JOIN can return several rows for the same customer. That is correct, not duplicated data: each result row stands for **one order linked to its customer**.

When you read a JOIN, ask: does each row stand for a customer, an order or a product line? The answer is called the **grain**. It matters a great deal before you use COUNT and SUM.

## 5. Do not join on display names

Chalkline Store has two customers both named Alex Rivers, with different keys. A name is not a unique identifier. If you join on `name`, the result can be wrong. Relationships in data are set up through keys, not through two strings that happen to look alike.

## Summary

INNER JOIN combines rows according to the ON condition and keeps only the matching pairs. Use the right PK/FK, give tables aliases, and work out the cardinality and grain. In the next lesson we will also keep the rows that have no related record, with LEFT JOIN.
