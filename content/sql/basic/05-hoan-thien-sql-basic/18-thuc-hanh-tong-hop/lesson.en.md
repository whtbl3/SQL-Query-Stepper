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

Use `IS NULL` to find customers with a missing email address. Each result row still represents a customer.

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

Customers 1 and 2 appear in the result, and both `email` cells are `NULL`. Now look up customer ID 999 in the same table.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE customer_id = 999;
```

This returns **0 rows** because Chalkline Store has no customer with ID 999. The result itself is empty. In the previous result, two rows were present and only their `email` values were missing.

## 5. A process for solving an SQL exercise

1. Identify the subject: customers, orders or products.
2. Identify the tables, columns and data types.
3. Write a simple SELECT/FROM, then add WHERE when needed.
4. For an aggregate report, choose the GROUP BY and the aggregate functions that fit the goal.
5. Sort the result with ORDER BY; add a secondary key when you need a stable order.
6. Check a few result rows, and the number of rows, against the request.

Do not try to put everything you have learned into one query. Use the tools the question actually needs.

## A report needs more than a correct formula

The manager wants the total list-price value of stock at each price. Show only prices with at least two in-stock products and rank by inventory value, descending. Write down the output grain first: one row per price. That gives us four decisions: read `products`, keep rows with positive stock, group by `unit_price`, and add the inventory values of the products in each group.

Use the diagram to place those decisions. We check stock while we still have individual products, but the two-product threshold only has an answer once the groups exist.

![In-stock products go into price groups and contribute to inventory value.](/images/lessons/sql-inventory-flow.svg)

Check the 50.00 price group by hand first. Its last product has no stock. If we omit `WHERE stock_quantity > 0`, that row changes the product count from five to six while leaving the total value unchanged. Looking only at the money column would miss the error.

```sql runnable
SELECT product_id, unit_price, stock_quantity,
       unit_price * stock_quantity AS inventory_value
FROM products
WHERE unit_price = 50
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
| ---: | ---: | ---: | ---: |
| 4 | 50.00 | 104 | 5200.00 |
| 9 | 50.00 | 109 | 5450.00 |
| 14 | 50.00 | 114 | 5700.00 |
| 19 | 50.00 | 119 | 5950.00 |
| 24 | 50.00 | 124 | 6200.00 |
| 29 | 50.00 | 0 | 0.00 |

Add the first five values to get 28,500. To build the report for the full table, replace `WHERE unit_price = 50` with `WHERE stock_quantity > 0`, then group the remaining products by `unit_price`. Product 29 stops at `WHERE`, so the 50.00 group will have five products and still total 28,500.

```sql runnable
SELECT unit_price,
       COUNT(*) AS product_count,
       SUM(unit_price * stock_quantity) AS inventory_value
FROM products
WHERE stock_quantity > 0
GROUP BY unit_price
HAVING COUNT(*) >= 2
ORDER BY inventory_value DESC, unit_price;
```

| unit_price | product_count | inventory_value |
| ---: | ---: | ---: |
| 50.00 | 5 | 28500.00 |
| 40.00 | 6 | 27720.00 |
| 30.00 | 6 | 20610.00 |
| 20.00 | 5 | 11600.00 |
| 10.00 | 5 | 5750.00 |

The 40.00 group has six products and totals `27720.00`, so it comes after the 50.00 group, which has five products and totals `28500.00`. The report sorts by total value first and uses `unit_price` to break ties between equal totals.

Product 1 costs 75 and has 101 units in stock. It is the only product at that price, so its group stops at `HAVING COUNT(*) >= 2`. If the manager asks for “at least two **units** in stock,” predict what happens to the 75.00 group, then change just that clause to `HAVING SUM(stock_quantity) >= 2`. The group appears with `product_count = 1` and `inventory_value = 7575.00` because its 101 units pass the new threshold.

## 6. Getting ready for SQL Intermediate

In Basic we came to understand relationships between tables and primary and foreign keys. Intermediate turns those relationships into JOINs: matching customers with orders and orders with their product lines, and seeing why a JOIN can increase the number of rows.

For a report of every customer’s order count, predict the row for customer 26 in Chalkline Store. ID 26 exists in `customers` and has no orders in `orders`. Grouping `orders` directly would leave that customer out. In the `LEFT JOIN` lesson, we will start from `customers`, match orders on `customer_id`, and trace how customer 26 appears with an order count of zero.

## Summary

Once you finish the review Quiz and Practice, you have the foundation to read basic requests on your own, and to write SQL that filters, calculates and aggregates on one table. The Intermediate course moves on to queries over several tables and more advanced analysis.
