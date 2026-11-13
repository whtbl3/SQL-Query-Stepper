---
schema_version: 1
title: Subqueries — Scalar, Row and Table
description: 'Lesson 08: Subqueries that return one value, one row of several columns, or a table; IN, EXISTS and NULL.'
---

# Lesson 08. Subqueries — A query inside a query

The manager wants to find the products priced above **the average price across the store**. We do not know that threshold until AVG has been worked out. A subquery lets us put the result of one SELECT inside another SQL statement.

## 1. Scalar subqueries — One column, at most one row

```sql runnable
SELECT product_id, name, unit_price
FROM products
WHERE product_id BETWEEN 1 AND 5
  AND unit_price > (SELECT AVG(unit_price) FROM products)
ORDER BY product_id;
```

| product_id | name | unit_price |
|---:|---|---:|
| 1 | Product 1 | 75.00 |
| 3 | Product 3 | 40.00 |
| 4 | Product 4 | 50.00 |

The average price of all 30 products is 31.50 USD. The scalar subquery returns one value for the `>` comparison. If it returns no rows, the scalar subquery is NULL; if it returns more than one row where a single value is needed, PostgreSQL raises an error.

A scalar subquery can also appear in SELECT:

```sql runnable
SELECT product_id, unit_price,
       (SELECT ROUND(AVG(unit_price), 2) FROM products) AS average_price
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

Every product shows the same table-wide average of 31.50 USD.

## 2. Row subqueries — One row, several columns

We want the products with **the same category and the same price** as Product 1:

```sql
SELECT product_id, category_id, unit_price
FROM products
WHERE (category_id, unit_price) = (
    SELECT category_id, unit_price
    FROM products
    WHERE product_id = 1
)
ORDER BY product_id;
```

The part in parentheses returns one row with two columns, `(3, 75.00)`. The outer query compares the pair `(category_id, unit_price)` position by position. This is a **row subquery**, not two separate scalar subqueries. This example is for reading only: the Chalkline editor does not run row comparisons yet.

## 3. Table subqueries — A result of many rows and columns

```sql runnable
SELECT status, order_count
FROM (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
) AS status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

A subquery in FROM makes a **derived table**, which some database systems such as Oracle call an inline view. It is named `status_counts` so the outer query can use it. A table subquery can produce many rows and many columns; it need not be exactly one row.

## 4. IN — Using a list from a subquery

```sql runnable
SELECT customer_id, name
FROM customers
WHERE customer_id IN (
    SELECT customer_id FROM orders WHERE order_id BETWEEN 1 AND 3
)
ORDER BY customer_id;
```

| customer_id | name |
|---:|---|
| 2 | Alex Rivers |
| 3 | `  ALEX RIVERS  ` |
| 4 | Customer 4 |

The subquery makes the set of customer IDs 2, 3 and 4; IN keeps the customers whose ID is in that set. A subquery inside IN usually returns many rows, but each row needs only one column to compare with customer_id.

## 5. EXISTS and correlated subqueries

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
WHERE c.customer_id <= 4
  AND EXISTS (
      SELECT 1 FROM orders AS o
      WHERE o.customer_id = c.customer_id
        AND o.order_id BETWEEN 1 AND 3
  )
ORDER BY c.customer_id;
```

EXISTS only checks whether **at least one row** matches. The subquery refers to `c.customer_id` from the outer query, so it is called a **correlated subquery**. The AVG(unit_price) subquery at the start of the lesson, by contrast, needs no data from each outer row, so it is non-correlated. This is **a different way of classifying** from scalar/row/table: those describe the shape of the result, while correlated describes the dependency.

## 6. NOT EXISTS and the NULL trap of NOT IN

In `orders`, order 7 has `customer_id=NULL`. If you use `customer_id NOT IN (SELECT customer_id FROM orders WHERE order_id IN (1,7))`, the NULL can make the condition UNKNOWN, and no customer is returned at all.

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
WHERE c.customer_id <= 4
  AND NOT EXISTS (
      SELECT 1 FROM orders AS o
      WHERE o.customer_id = c.customer_id
        AND o.order_id BETWEEN 1 AND 3
  )
ORDER BY c.customer_id;
```

| customer_id | name |
|---:|---|
| 1 | Alex Rivers |

Customer 1 has no order in the range 1–3; that **does not mean they have never ordered**.

## 7. ANY and ALL — Comparing with a set of values

`> ALL (subquery)` checks that a value is greater than every value returned; `> ANY (subquery)` checks that it is greater than at least one. With an empty set, or a set containing NULL, you need the rules of three-valued logic. We introduce this syntax for reading only; the practice editor does not run it yet.

## Summary

A scalar subquery has one column and at most one row; a row subquery is one row of several columns; a table subquery is a result of many rows and columns. IN, EXISTS, NOT EXISTS and correlated subqueries meet different needs; watch out for NULL when you use NOT IN.
