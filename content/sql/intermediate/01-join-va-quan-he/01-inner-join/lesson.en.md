---
schema_version: 1
title: INNER JOIN — Combining data from two tables
description: 'Lesson 01: INNER JOIN, join keys, aliases and one-to-many relationships.'
---

# Lesson 01. INNER JOIN — Combining data from two tables

In SQL Basic you queried one table at a time and learned about Primary Keys, Foreign Keys, and one-to-one, one-to-many and many-to-many relationships. Now we use those same relationships to get information from **several tables in one query**.

The Chalkline Store manager wants to see each order's ID, its status and the name of the person who placed it. The `orders` table holds the orders, while `customers` holds the customer names. The `customer_id` column links them.

## Four ways to keep rows in a JOIN

Should the report show Maya even though she has never ordered? Should it show the guest order even though it has no customer name? These questions decide which side may contribute unmatched rows. Here A is `customers` after `FROM` and B is `orders` after `JOIN`. A pair matches when both `customer_id` values are equal.

In the Venn diagrams, the overlap stands for rows with matches. The two outer regions stand for rows found only in A or only in B. INNER shades the overlap. LEFT adds A only, RIGHT adds B only, and FULL shades all three regions. Switch between the four choices and follow Maya and order 103 in the row diagram.

![The four JOIN regions and matching customer and order rows. INNER has 3 rows, LEFT has 4, RIGHT has 4, and FULL has 5.](/images/lessons/sql-join-explorer.svg)

The overlap tells you **which category of rows** to keep. To count the result, follow the individual links. Customer 1 matches two orders, so Alex appears in two separate pairs. Customer 3 supplies the third pair. Maya is unmatched on the A side, and order 103 is unmatched on the B side. Equality with its `NULL` key evaluates to `UNKNOWN`. `ON` forms a pair only when its condition is `TRUE`. LEFT adds Maya with a NULL order column. RIGHT adds order 103 with NULL in the projected customer columns. FULL keeps both added rows.

An INNER JOIN row here represents **one matching customer–order pair**, so a customer can appear more than once. `INTERSECT` compares the output rows of two queries by column position. By default, `INTERSECT` removes duplicates. Intersect the customer IDs and you get one row for ID 1 and one for ID 3.

You can check the sample in SQL. Run INNER first, then change only the JOIN type to LEFT, RIGHT, or FULL OUTER. Keep the same condition and display order.

```sql runnable
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya'), (3, 'John')
), orders(order_id, customer_id) AS (
    VALUES (101, 1), (102, 1), (103, NULL), (104, 3)
)
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
INNER JOIN orders AS o
  ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;
```

Keep INNER and replace the column list with `SELECT c.name`. PostgreSQL keeps duplicate result rows by default (`SELECT ALL`), so the three matches from two customers still give these three rows.

| name |
| --- |
| Alex |
| Alex |
| John |

## Primary and foreign keys are the bridge

| Table | Key | Role |
|---|---|---|
| `customers` | `customer_id` (PK) | Identifies each customer uniquely |
| `orders` | `customer_id` (FK) | Says which customer an order belongs to |

For example, `orders.order_id=1` is linked to `customer_id=2`, and `customers.customer_id=2` is named `Alex Rivers`. Order 7, on the other hand, has `customer_id=NULL` because it was placed by a guest.

## INNER JOIN

### Find the customer who placed each matching order

Trace order 1 first. Read its customer ID from `o`, then use that ID to find a row in `c`. The aliases tell you where each value in the result came from.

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

Order 1 points to customer 2. The matching pair gives you the order ID and status from `o` and the name Alex Rivers from `c`. Orders 2 and 3 form their own pairs. Order 7 has a `NULL` customer ID, so the equality in `ON` never evaluates to `TRUE` for it. The order still exists in `orders`. To have it appear in the report, we need a join that keeps orders even when the matching customer is missing.

## ON and WHERE have separate jobs

PostgreSQL treats plain `JOIN` as `INNER JOIN`. You can write a table alias with `AS` (`orders AS o`) or omit it (`orders o`). Below, `ON o.customer_id = c.customer_id` uses the order's customer ID from `o` to find the profile with the same ID in `c`. After matching, `WHERE o.order_id BETWEEN 1 AND 3` keeps the pairs whose order IDs are 1 through 3. When we study OUTER JOINs, where you put a condition also affects which unmatched rows are kept.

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

## Cardinality and the grain of the result

One customer can place many orders: a **one-to-many (1–N)** relationship. So a JOIN can return several rows for the same customer. That is correct, not duplicated data: each result row stands for **one order linked to its customer**.

When you read a JOIN, ask: does each row stand for a customer, an order or a product line? The answer is called the **grain**. It matters a great deal before you use COUNT and SUM.

This illustration shows orders 101 through 103. Follow the two links to Alex to see each match create its own row. John's order 104 is outside the part shown.

![Orders 101 and 102 each match Alex. Order 103 has no matching customer.](/images/lessons/sql-join-rows.svg)

## Do not join on display names

Chalkline Store has two customers both named Alex Rivers, with different keys. A name is not a unique identifier. If you join on `name`, the result can be wrong. Relationships in data are set up through keys, not through two strings that happen to look alike.

Profiles (1, Alex) and (2, Alex) represent two people. Order 101 stores customer ID 1. Matching the name Alex can produce two results for order 101, while joining on ID yields only customer 1. If the row count jumps, check whether the join columns distinguish both profiles.

### A wrong JOIN can still return rows

We want the two orders for customer 1. While typing the condition we might copy the alias `o` to both sides of `ON`. Keep three known orders and three known customers to see how many matches the mistake creates.

```sql runnable
SELECT o.order_id, COUNT(*) AS matched_customers
FROM orders AS o
JOIN customers AS c ON o.customer_id = o.customer_id
WHERE o.order_id IN (7, 8, 9)
  AND c.customer_id IN (1, 2, 3)
GROUP BY o.order_id
ORDER BY o.order_id;
```

| order_id | matched_customers |
| ---: | ---: |
| 8 | 3 |
| 9 | 3 |

Order 8 has customer ID 1 on both sides of the test, so it matches whether the right-hand row is customer 1, 2 or 3. Order 9 does the same. Order 7 compares two `NULL` values and matches no row. Change the right side to `c.customer_id`; orders 8 and 9 each return to one match. Check that the condition actually uses both sources. Also check that it compares the customer keys. An order ID and a customer ID can share a number without describing a relationship.

## Summary

INNER JOIN combines rows according to the ON condition and keeps only the matching pairs. Use the right PK/FK, give tables aliases, and work out the cardinality and grain. In the next lesson we will also keep the rows that have no related record, with LEFT JOIN.
