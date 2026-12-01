---
schema_version: 1
title: GROUP BY and HAVING
description: 'Lesson 11: GROUP BY and HAVING, with examples on Chalkline Store and PostgreSQL 16.'
---

# GROUP BY and HAVING

In Lesson 10, `COUNT(*)` returned a single number for the whole set of orders. The Chalkline Store manager now needs to know **which customers have completed at least two orders**. Counting the whole table gives one number and leaves out each customer's count. Returning the orders gives too much detail. The report needs a row per qualifying customer, with that customer's completed order count.

Start with five orders from Chalkline Store. What do the three rows with customer ID 1 tell you, and which of those orders should count?

| Order ID (`order_id`) | Customer ID (`customer_id`) | Status (`status`) |
| ---: | ---: | --- |
| 1 | 2 | `completed` |
| 10 | 1 | `completed` |
| 11 | 1 | `completed` |
| 12 | 1 | `placed` |
| 51 | 2 | `cancelled` |

## WHERE

### Choose the orders that contribute to the report

`WHERE` tests each row. Order 12 is placed and has yet to complete. Order 51 was cancelled. Keep only orders with `status = 'completed'`. The `order_id IN (...)` filter restricts the query to the same five orders you can see above.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
ORDER BY order_id;
```

| Order ID | Customer ID |
| ---: | ---: |
| 1 | 2 |
| 10 | 1 |
| 11 | 1 |

Customer 1 still occupies two rows, one for order 10 and one for order 11. The manager would have to count them. We need to turn those rows into one line that says customer 1 has two completed orders.

## GROUP BY

### Group each customer's orders and count them

`GROUP BY customer_id` puts the orders with the same customer ID into a group. From the three rows that survived `WHERE`, customer 1's group contains orders 10 and 11. Customer 2's contains order 1.

| Group key | Order IDs entering that group | Rows in the group |
| ---: | --- | ---: |
| 1 | 10, 11 | 2 |
| 2 | 1 | 1 |

Leave the original `WHERE` in place. Once the rows are in groups, `COUNT(*)` measures the size of each group. `SELECT` displays the customer ID and that count in the report.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
ORDER BY customer_id;
```

| Customer ID | Completed orders (`completed_orders`) |
| ---: | ---: |
| 1 | 2 |
| 2 | 1 |

The result now tells us customer 2 has one completed order. To meet the manager's requirement, the report needs to exclude that group.

Customer 1 appears before customer 2 because the query has `ORDER BY customer_id`. `GROUP BY` forms the two groups. `ORDER BY` determines their positions in the result. Remove the ordering and PostgreSQL may return the two groups in a different order.

## HAVING

### Keep customers with at least two completed orders

`HAVING` filters groups. To see why we need it, try to apply “at least two orders” to order 1 alone. The row only tells you about that order. A count to compare with 2 exists once the orders are grouped by customer.

Add `HAVING COUNT(*) >= 2` to the previous query. Customer 1 meets the threshold and customer 2 falls below it.

Before running the query, read the three orders that passed `WHERE` on the left. Orders 10 and 11 form customer 1's group. Order 1 forms customer 2's group.

![Orders 10 and 11 form customer 1's group and pass HAVING. Customer 2 has only one completed order.](/images/lessons/sql-group-by.svg)

The middle contains one row per customer with counts of 2 and 1. `HAVING` compares each count with 2. Only the group with two orders passes. Predict one output row, then check it against the query.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY completed_orders DESC, customer_id;
```

In the logical order we use to read the query, `HAVING` checks the groups before `SELECT` names the output columns. Use `HAVING COUNT(*) >= 2` so the condition refers directly to the count. The final `ORDER BY` can use `completed_orders` because it sorts the named result.

| Customer ID | Completed orders |
| ---: | ---: |
| 1 | 2 |

**Predict the change.** If order 51 moves from cancelled to completed, which step changes first? `WHERE` now retains it. It joins order 1 in customer 2's group and lifts the count from 1 to 2, so both customers appear.

## SELECT after GROUP BY

### Add information while keeping one row per customer

The manager asks for an order ID to look up. Customer 1's group has orders 10 and 11, so adding `order_id` directly to `SELECT` leaves PostgreSQL without a rule for which value to return.

```sql
SELECT customer_id, order_id, COUNT(*) AS completed_orders
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) >= 2;
```

In this query, PostgreSQL reports that `order_id` must appear in `GROUP BY` or be used in an aggregate function. Adding it to the grouping columns can make the query run. It also creates different groups for (1, 10) and (1, 11). Each has one order, so both fail `HAVING COUNT(*) >= 2` and the report is empty.

If the manager wants the **smallest order ID** within the customer group, use `MIN(order_id)`. That gives a single value for the same group that `COUNT(*)` measures.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders, MIN(order_id) AS smallest_order_id
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
  AND status = 'completed'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY customer_id;
```

| Customer ID | Completed orders | Smallest order ID |
| ---: | ---: | ---: |
| 1 | 2 | 10 |

The smallest ID is an identifier. Use an order timestamp if the business wants the earliest order in time.

## GROUP BY with several columns

### Change the grouping key when the question changes

The manager now wants to see counts **for every status per customer**. Keep all five original orders, including placed and cancelled ones. Add `status` to the grouping key because the new report calls for a separate count for each customer and status.

```sql runnable
SELECT customer_id, status, COUNT(*) AS order_count
FROM orders
WHERE order_id IN (1, 10, 11, 12, 51)
GROUP BY customer_id, status
ORDER BY customer_id, status;
```

| Customer ID | Status | Order count |
| ---: | --- | ---: |
| 1 | `completed` | 2 |
| 1 | `placed` | 1 |
| 2 | `cancelled` | 1 |
| 2 | `completed` | 1 |

Orders 10 and 11 agree on both grouping columns. Order 12 has the same customer ID but a different status, and gets its own group. The same reasoning applies to a different task such as spotting customer records that share both name and email.

```sql runnable
SELECT name, email, COUNT(*) AS customer_count
FROM customers
WHERE customer_id IN (1, 2, 4)
GROUP BY name, email
ORDER BY name, email NULLS LAST;
```

| name | email | customer_count |
| --- | --- | ---: |
| Alex Rivers | NULL | 2 |
| Customer 4 | customer4@example.test | 1 |

Records 1 and 2 share the name Alex Rivers and have `NULL` emails. `GROUP BY` puts the missing email values together for that name, giving the group a count of 2. The group identifies two records to check. The missing emails leave the customers’ identities unresolved.

## WHERE and NULL

### Extend the report to the whole store

The customer records above show how `GROUP BY` handles a missing key. In the current Chalkline Store data, order 7 is the only order with a `NULL` customer ID. Its status is `placed`, so `WHERE status = 'completed'` already filters it out.

For a test, keep the three orders that passed the status filter, 1, 10 and 11. Add three hypothetical completed orders, 901, 902 and 903, all without a customer ID. The `VALUES` here only contains completed orders, so we can go straight to grouping. Before running the query, predict whether the new group will pass `HAVING COUNT(*) >= 2`.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM (VALUES (1, 2), (10, 1), (11, 1), (901, NULL), (902, NULL), (903, NULL))
    AS sample(order_id, customer_id)
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY completed_orders DESC, customer_id NULLS LAST;
```

| customer_id | completed_orders |
| ---: | ---: |
| NULL | 3 |
| 1 | 2 |

The three hypothetical orders form one `NULL` group. Its count is 3 because three orders lack a customer ID. We do not know how many shoppers placed them. The group appears first because 3 sorts ahead of 2 by `completed_orders DESC`. The second sort key, `customer_id NULLS LAST`, only applies when counts tie. If order 903 is removed, both groups have two orders and customer 1 comes first. In PostgreSQL, ascending order already puts `NULL` last by default. The explicit option makes the rule visible.

Now predict what `WHERE customer_id IS NOT NULL` would change in the example. It would discard orders 901, 902 and 903 before grouping, leaving only customer 1 after `HAVING`. Use that condition in the full store report when each row needs to identify a customer.

```sql runnable
SELECT customer_id, COUNT(*) AS completed_orders
FROM orders
WHERE status = 'completed'
  AND customer_id IS NOT NULL
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY completed_orders DESC, customer_id;
```

### Apply the same reasoning

Find the **prices shared by at least two products** in `products`. Before writing SQL, finish the sentence “A row in the report represents one …”. Use your answer to decide which column to group by and where the “at least two” test belongs.

Each row represents a price, so group by `unit_price`, count products in each group and keep groups with `HAVING COUNT(*) >= 2`. If the report only counts products in stock, write a `WHERE` condition that checks that rule on each product before counting.
