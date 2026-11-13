---
schema_version: 1
title: LEFT JOIN — Keeping the rows that do not match
description: 'Lesson 02: LEFT JOIN, ON versus WHERE, and COUNT after an outer join.'
---

# Lesson 02. LEFT JOIN — Keeping the rows that do not match

INNER JOIN drops the rows that have no matching record on the other side. But a manager often wants **a complete list**, for example every customer together with their orders, if any. For that we use LEFT JOIN.

## 1. Which table must be kept in full?

In `FROM customers c LEFT JOIN orders o`, the left table is `customers`. Every customer is kept; the `orders` columns get NULL when a customer has no orders yet.

```sql runnable
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE c.customer_id IN (1, 2, 4)
ORDER BY c.customer_id, o.order_id
LIMIT 15;
```

The result can have several rows for one customer, because each order makes one row after the JOIN. NULL in the `o.order_id` column only appears for customers with no matching order. Each row of this report is **one customer–order pair**, or the row kept for a customer with no orders yet.

## 2. Keeping every order, guest orders included

Make `orders` the left table to keep all the orders:

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 7 | NULL | NULL |

Order 7 has NULL in the customer columns but is still kept.

## 3. ON is not WHERE in an OUTER JOIN

The manager wants to keep **every customer** and attach only their completed orders. The status condition must go in ON:

```sql runnable
SELECT c.customer_id, o.order_id, o.status
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
WHERE c.customer_id BETWEEN 1 AND 3
ORDER BY c.customer_id, o.order_id;
```

If you move `o.status = 'completed'` down to WHERE, the customers with no completed order are dropped: the WHERE condition does not accept NULL in the status column. **This common mistake turns a LEFT JOIN into something close to an INNER JOIN.**

## 4. Finding records with no link

To find customers who have never placed an order, use LEFT JOIN and then check the primary key of the right-hand table:

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

`o.order_id` can never be NULL on a real order, so a NULL here tells us no matching order was found.

## 5. COUNT(*) and COUNT(column) after a LEFT JOIN

```sql runnable
SELECT c.customer_id, COUNT(o.order_id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY c.customer_id
LIMIT 5;
```

`COUNT(*)` also counts the row kept for a customer with no orders, so it can give 1. `COUNT(o.order_id)` counts only **non-NULL** order IDs, so a customer with no orders gets 0. Before you count, you need to know what the JOIN is doing to the number of rows.

## Summary

LEFT JOIN keeps every row of the left table. Choose the left table from the request, tell ON apart from WHERE, and be careful with COUNT after an OUTER JOIN. In the next lesson we move on to several tables and many-to-many relationships.
