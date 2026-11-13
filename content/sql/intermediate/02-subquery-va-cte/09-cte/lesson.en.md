---
schema_version: 1
title: CTEs — Writing a query in steps
description: 'Lesson 09: WITH, several CTEs, how they compare with derived tables, and their scope.'
---

# Lesson 09. CTEs — Common Table Expressions

When a query holds several nested subqueries, its logic can be hard to follow. A **CTE** lets you name intermediate results at the top of the statement with `WITH`, splitting the problem into clear steps.

## 1. From a derived table to a CTE

To see the statuses with at least 30 orders, we could write a subquery in FROM. Or we can write a CTE:

```sql runnable
WITH status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
)
SELECT status, order_count
FROM status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

`WITH status_counts AS (...)` defines a named result. The final SELECT reads from that name. A CTE does not create a lasting stored table.

## 2. Two CTEs, one built on the other

Suppose we want the stock value of the first five products, and then keep only those worth 4,000 USD or more:

```sql runnable
WITH inventory_values AS (
    SELECT product_id, name,
           unit_price * stock_quantity AS inventory_value
    FROM products
    WHERE product_id BETWEEN 1 AND 5
), high_inventory AS (
    SELECT product_id, name, inventory_value
    FROM inventory_values
    WHERE inventory_value >= 4000
)
SELECT product_id, name, inventory_value
FROM high_inventory
ORDER BY inventory_value DESC, product_id;
```

| product_id | name | inventory_value |
|---:|---|---:|
| 1 | Product 1 | 7575.00 |
| 4 | Product 4 | 5200.00 |
| 3 | Product 3 | 4120.00 |

The second CTE reads the result of the first. This lays out the two stages plainly: **calculate**, then **filter**.

## 3. CTEs with GROUP BY

```sql runnable
WITH selected_orders AS (
    SELECT order_id, status FROM orders WHERE order_id BETWEEN 1 AND 5
), status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM selected_orders GROUP BY status
)
SELECT status, order_count
FROM status_counts
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 3 |
| placed | 1 |
| shipped | 1 |

Here the scope is **the first five orders**, not all 120. A query should state its scope clearly so no one draws the wrong conclusion.

## 4. CTEs, derived tables and views

A derived table is a subquery in a query's FROM. A CTE is a temporary named result that lives within one statement. A **view** is a database object whose query definition is stored for reuse. A CTE does not exist once the statement has finished.

## 5. A CTE is not faster by default

PostgreSQL may inline or materialise a CTE, depending on its structure, how many times it is referenced, and the optimizer. A CTE is a tool for organising logic, not a performance guarantee. Put a correct, clear result first; later you can use EXPLAIN to see the execution plan.

## 6. Recursive CTEs

PostgreSQL supports `WITH RECURSIVE` for category trees or management chains of many levels. **The Chalkline editor does not run recursive CTEs yet**, so the practice exercises here use only non-recursive CTEs.

## Summary

A CTE names the steps of your processing, making a query easier to read and maintain. It does not replace every subquery, and it is not a lasting stored table.
