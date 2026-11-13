---
schema_version: 1
title: SQL Intermediate review practice
description: 'Lesson 18: Bringing together JOINs, subqueries, CTEs, window functions and an understanding of performance.'
---

# Lesson 18. Review practice — From a business request to an SQL report

This is the last lesson of SQL Intermediate. You do not need new syntax; you need to **turn business requests into queries with the right grain and the right data, and explain what each measure means**.

## 1. Start from the question and the grain

Before writing SQL, work out:

- The subject: customers, orders, products or order lines?
- The measure: a count, a value, a percentage, a rank or a difference?
- The scope: which groups, which time range, and should unmatched rows be kept?

For example, “the top 3 products by stock value” means **each result row is one product**, not one order.

## 2. An order report with guest orders

Order 7 has a NULL customer_id. The manager wants to keep the order even when there is no customer name.

```sql runnable
SELECT o.order_id, o.status,
       CASE WHEN o.customer_id IS NULL THEN 'Guest'
            ELSE c.name END AS customer_name
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | status | customer_name |
|---:|---|---|
| 1 | completed | Alex Rivers |
| 7 | placed | Guest |

LEFT JOIN keeps every chosen order, and CASE makes a label for the guest.

## 3. A status report with a CTE and FILTER

```sql runnable
WITH selected_orders AS (
    SELECT order_id, status FROM orders WHERE order_id BETWEEN 1 AND 5
)
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       ROUND(COUNT(*) FILTER (WHERE status='completed') * 100.0
             / NULLIF(COUNT(*),0),2) AS completed_rate_pct
FROM selected_orders;
```

| total_orders | completed_orders | completed_rate_pct |
|---:|---:|---:|
| 5 | 3 | 60.00 |

This is **60% of the five chosen orders**, not the rate for the whole orders table.

## 4. The top 3 products with a window function

```sql runnable
WITH inventory_values AS (
    SELECT product_id, name,
           unit_price * stock_quantity AS inventory_value
    FROM products
    WHERE product_id BETWEEN 1 AND 5
), ranked AS (
    SELECT product_id, name, inventory_value,
           ROW_NUMBER() OVER (ORDER BY inventory_value DESC, product_id) AS position
    FROM inventory_values
)
SELECT position, product_id, name, inventory_value
FROM ranked
WHERE position <= 3
ORDER BY position;
```

| position | product_id | name | inventory_value |
|---:|---:|---|---:|
| 1 | 1 | Product 1 | 7575.00 |
| 2 | 4 | Product 4 | 5200.00 |
| 3 | 3 | Product 3 | 4120.00 |

The first CTE works out the value, the second ranks it, and the final SELECT keeps only three rows. This is how to avoid putting a window function directly in WHERE.

## 5. Scalar subqueries and the scope of a comparison

```sql runnable
SELECT product_id, name, unit_price
FROM products
WHERE product_id BETWEEN 1 AND 5
  AND unit_price > (
      SELECT AVG(unit_price) FROM products
      WHERE product_id BETWEEN 1 AND 5
  )
ORDER BY unit_price DESC, product_id;
```

| product_id | name | unit_price |
|---:|---|---:|
| 1 | Product 1 | 75.00 |
| 4 | Product 4 | 50.00 |

The average price of **these five products** is 41. If you drop the filter in the subquery, the threshold becomes the average of all 30 products (31.50), and the business question changes with it.

## 6. Counting correctly after a JOIN

```sql runnable
SELECT COUNT(*) AS item_rows,
       COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders AS o
JOIN order_items AS oi ON o.order_id = oi.order_id
WHERE o.order_id IN (1, 2);
```

| item_rows | distinct_orders |
|---:|---:|
| 4 | 2 |

Two orders, but four order lines. Do not add up `orders.total` over joined rows when one order is repeated several times; work at the right grain, or aggregate the orders table before the JOIN.

## 7. Performance comes after correctness

When a query is slow, check the JOIN logic and the grain first, then look at the row volumes and the execution plan in a suitable environment. An SQL query that runs fast but works out revenue wrongly is still a failed result.

## 8. A process for solving a new request yourself

1. Read the question; identify the output and the grain.
2. Choose the tables; identify the PK/FK and the kind of JOIN.
3. Split the calculation into steps with CTEs or subqueries if needed.
4. Choose the right aggregates, window functions and filters.
5. Check the row count, NULLs, duplicate rows and a few calculations by hand.
6. Only look at indexes and EXPLAIN once the result is correct.

## Summary

Finishing the Intermediate course is not just about remembering the names of JOINs or window functions. What matters more is turning a business question into a correct SQL query and **being able to explain every row of the result**.
