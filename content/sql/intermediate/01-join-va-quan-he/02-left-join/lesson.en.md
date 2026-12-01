---
schema_version: 1
title: LEFT JOIN — Keeping the rows that do not match
description: 'Lesson 02: LEFT JOIN, ON versus WHERE, and COUNT after an outer join.'
---

# Lesson 02. LEFT JOIN — Keeping the rows that do not match

INNER JOIN drops the rows that have no matching record on the other side. But a manager often wants **a complete list**, for example every customer together with their orders, if any. For that we use LEFT JOIN.

## LEFT JOIN on the Venn diagram

Begin with `FROM customers AS c LEFT JOIN orders AS o`. Customers are A and orders are B. As in the INNER JOIN lesson, equality on `c.customer_id = o.customer_id` links the rows. This report also needs Maya, even without a match.

![LEFT JOIN shades A and the overlap. Alex's two links yield two rows, while Maya is retained with a NULL order_id.](/images/lessons/sql-join-explorer.svg)

Look at A only, then find Maya on the side with no link. Her output row has `order_id = NULL`. Order 103 is in B only and is dropped. Alex contributes two rows and John contributes one. The three customer rows produce **four output rows**. Each stands for a matching pair or an unmatched customer kept on its own. Switch the input order when the report needs to keep every order.

## LEFT JOIN

### Keep customers who have no orders yet

In `FROM customers c LEFT JOIN orders o`, the left table is `customers`. `LEFT JOIN` is short for `LEFT OUTER JOIN`. Each customer contributes one row per matching order, or exactly one row with `NULL` in the order columns if there is no match. In Chalkline Store, customer 4 has five orders, while customer 26 has none yet.

```sql runnable
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE c.customer_id IN (4, 26)
ORDER BY c.customer_id, o.order_id;
```

| customer_id | name | order_id |
| ---: | --- | ---: |
| 4 | Customer 4 | 3 |
| 4 | Customer 4 | 28 |
| 4 | Customer 4 | 53 |
| 4 | Customer 4 | 78 |
| 4 | Customer 4 | 103 |
| 26 | Customer 26 | NULL |

Customer 4 has five rows because each order makes one row after the JOIN. Customer 26 has no matching order, so it gets exactly one row, with `NULL` in the `o.order_id` column. Each row of this report is **one customer–order pair**, or the row kept for a customer with no orders yet.

### Keep guest orders in the report

Make `orders` the left table to keep all the orders, then read from `FROM orders` to identify the preserved side. Keeping every order is decided before the customer's name is looked up. After `ON` finds the pairs, try the `WHERE` condition on both order 1 and order 7.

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

Order 1 finds customer 2. Order 7 has no matching customer, so PostgreSQL keeps its order ID and fills the columns from `customers` with `NULL`. Both rows pass the final filter because it reads `o.order_id`, which belongs to the preserved side. A filter on the customer's name would discard order 7 at that later stage. Where you place a condition depends on whether it is meant to decide which rows match or which results remain.

## ON and WHERE

### Keep customers while matching only completed orders

The manager wants a completed-order count for each customer, including customers whose count is zero. Use the separate status example from the diagram. Here order 102 belongs to Maya, while it belongs to Alex in the Explorer above. Alex has completed order 101. Maya has cancelled order 102. Both need to appear in the report.

![Filtering completed in ON keeps Maya with a count of zero. Filtering in WHERE removes her row.](/images/lessons/sql-left-filter.svg)

Follow the `ON` branch. `LEFT JOIN` looks for pairs that satisfy **both** conditions in `ON`. Alex matches order 101. Order 102 has Maya's customer ID, but its status fails the second condition. With no pair satisfying the whole join condition for Maya, the left join produces a row for her with `NULL` in the order columns.

```sql runnable
WITH shoppers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya')
), purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 2, 'cancelled')
)
SELECT c.customer_id, c.name, o.order_id, o.status
FROM shoppers AS c
LEFT JOIN purchases AS o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
ORDER BY c.customer_id;
```

| customer_id | name | order_id | status |
| ---: | --- | ---: | --- |
| 1 | Alex | 101 | completed |
| 2 | Maya | NULL | NULL |

Now move just `AND o.status = 'completed'` to `WHERE o.status = 'completed'`. The `ON` clause only checks customer IDs, so Maya matches real order 102 with status `cancelled`. The later `WHERE` keeps only rows for which its condition is `TRUE`. Testing `cancelled = completed` gives `FALSE`, so Maya's row is discarded. The join has already finished and will not create a replacement row for Maya. Adding `OR o.order_id IS NULL` to `WHERE` still discards her because her joined row contains order ID 102.

| Where is the status condition? | Maya's row after JOIN | Maya's row after WHERE |
| --- | --- | --- |
| In `ON` | (2, Maya, NULL, NULL) | Still present |
| In `WHERE` | (2, Maya, 102, cancelled) | Removed |

## COUNT(*) and COUNT(column) after a LEFT JOIN

Keep the status condition in `ON` and count the rows from the two-customer sample. Group by customer so that the report gives one row per person.

```sql runnable
WITH shoppers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya')
), purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 2, 'cancelled')
)
SELECT c.name,
       COUNT(*) AS joined_rows,
       COUNT(o.order_id) AS completed_orders
FROM shoppers AS c
LEFT JOIN purchases AS o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
```

| name | joined_rows | completed_orders |
| --- | ---: | ---: |
| Alex | 1 | 1 |
| Maya | 1 | 0 |

`COUNT(*)` counts Maya's preserved row. `COUNT(o.order_id)` counts only non-NULL order IDs, so that same row contributes zero to her completed-order count.

## Finding records with no link

To find customers who have never placed an order, use LEFT JOIN and then check the primary key of the right-hand table:

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

| customer_id | name |
| ---: | --- |
| 26 | Customer 26 |
| 27 | Customer 27 |
| 28 | Customer 28 |
| 29 | Customer 29 |
| 30 | Customer 30 |

Customers 26–30 match no order, so their preserved rows have `NULL` in `o.order_id`. `o.order_id` is the primary key, so every real order has an ID. In the status sample, add `WHERE o.order_id IS NULL` to the detail query with `completed` in `ON` to find Maya. She has no completed orders. Remove the status condition from `ON` and order 102 matches, so Maya no longer passes the same `WHERE` test for customers who have never ordered.

## Summary

LEFT JOIN keeps every row of the left table. Choose the left table from the request, tell ON apart from WHERE, and be careful with COUNT after an OUTER JOIN. In the next lesson we move on to several tables and many-to-many relationships.
