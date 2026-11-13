---
schema_version: 1
title: SQL Basic review practice
description: 'Lesson 18: Bringing together SELECT, WHERE, GROUP BY, HAVING, CASE and SQL functions.'
---

# Lesson 18. SQL Basic review practice

This is the last lesson of SQL Basic. We introduce no new syntax; instead we practise turning Chalkline Store's requests into queries whose results you can trust.

## 1. What do you know already?

In Lessons 01–03 we learned about databases, tables, keys, relationships between tables, data types and NULL. In Lessons 04–08 we learned SELECT, FROM, WHERE, ORDER BY, LIMIT, DISTINCT, IN, BETWEEN and LIKE. The lessons after that added SQL functions, COUNT/SUM/AVG, GROUP BY, HAVING, arithmetic expressions, CAST and CASE.

In this review we only use techniques **on one table at a time**. JOINs across several tables begin in SQL Intermediate.

## 2. Reading a business request

For example: “For each order status, how many orders are there? Show only the statuses with 27 or more orders.”

We need to identify the `orders` table, the `status` column, the count `COUNT(*)`, the grouping level `status`, and a condition on the number of rows in each group.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

The result has three rows because only three statuses reach the threshold. It says nothing about the statuses left out, unless we look at the whole original data.

## 3. Calculating with the right business meaning

A manager wants to see the list-price value of each product's stock. From the `products` table we have `unit_price` and `stock_quantity`.

```sql runnable
SELECT
    product_id,
    unit_price,
    stock_quantity,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
|---:|---:|---:|---:|
| 1 | 75.00 | 101 | 7575.00 |
| 2 | 30.00 | 102 | 3060.00 |
| 3 | 40.00 | 103 | 4120.00 |

This is the value **at list price**, neither revenue nor cost. An arithmetically correct result can still be misread if the reader does not know how the measure is defined.

## 4. Do not confuse NULL with no rows

A customer with no email has `email IS NULL`, but it is still a customer record. A query that returns no rows does not mean the data is broken: perhaps no record meets the condition.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email IS NULL
ORDER BY customer_id;
```

| customer_id | name | email |
|---:|---|---|
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Remember to use `IS NULL` rather than `= NULL`.

## 5. A process for solving an SQL exercise

1. Identify the subject: customers, orders or products.
2. Identify the tables, columns and data types.
3. Write a simple SELECT/FROM, then add WHERE when needed.
4. For an aggregate report, choose the GROUP BY and the aggregate functions that fit the goal.
5. Sort the result with ORDER BY; add a secondary key when you need a stable order.
6. Check a few result rows, and the number of rows, against the request.

Do not try to put everything you have learned into one query. Use the tools the question actually needs.

## 6. Getting ready for SQL Intermediate

In Basic we came to understand relationships between tables and primary and foreign keys. Intermediate turns those relationships into JOINs: matching customers with orders and orders with their product lines, and seeing why a JOIN can increase the number of rows.

## Summary

Once you finish the review Quiz and Practice, you have the foundation to read basic requests on your own, and to write SQL that filters, calculates and aggregates on one table. The Intermediate course moves on to queries over several tables and more advanced analysis.
