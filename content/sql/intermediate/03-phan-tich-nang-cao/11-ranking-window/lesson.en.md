---
schema_version: 1
title: Ranking window functions
description: 'Lesson 11: ROW_NUMBER, RANK, DENSE_RANK and Top N per group.'
---

# Lesson 11. Window Functions — Fundamentals and ranking

The sales team first needs one spending total per customer. When a team member opens the order list, they also want to see each order’s contribution to that customer’s total. The two views use the same data, but each output row represents something different. The first view needs one row per customer. The second needs one per order. We will build the first report with `GROUP BY`, then look at what must survive in the second.

All four lessons use these **nine sample orders**. A has five orders, including two on June 2. B has four orders, including two with an amount of 300. Each SQL example defines the sample `window_orders` in a `WITH` clause so you can run it on its own. The graded exercises still use the Chalkline Store tables specified in their prompts.

| order_id | customer_id | order_date | amount |
| --- | --- | --- | --- |
| 101 | A | 2026-06-01 | 100 |
| 102 | A | 2026-06-02 | 200 |
| 103 | A | 2026-06-02 | 150 |
| 104 | A | 2026-06-03 | 300 |
| 105 | A | 2026-06-04 | 250 |
| 201 | B | 2026-06-01 | 100 |
| 202 | B | 2026-06-02 | 300 |
| 203 | B | 2026-06-03 | 300 |
| 204 | B | 2026-06-04 | 200 |

## GROUP BY

### Calculate what each customer spent

Put orders with the same `customer_id` together. Write the amounts in each group before running the query. Keeping the order IDs in your working table lets you trace where each addition comes from.

| customer_id | Order IDs in the group | Calculation |
| --- | --- | --- |
| A | 101, 102, 103, 104, 105 | 100 + 200 + 150 + 300 + 250 = 1000 |
| B | 201, 202, 203, 204 | 100 + 300 + 300 + 200 = 900 |

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, SUM(amount) AS customer_total
FROM window_orders
GROUP BY customer_id
ORDER BY customer_id;
```

| customer_id | customer_total |
| --- | --- |
| A | 1000 |
| B | 900 |

`GROUP BY customer_id` makes two groups, and `SUM(amount)` gives one result for each. Nine input rows become two output rows. We know how much A and B spent, but order 102 and its amount of 200 no longer appear. The row `A | 1000` alone cannot tell us what any particular order contributed.

You can solve this with tools you already know: calculate the totals in a CTE, then `JOIN` them back to the order list on `customer_id`. When the job is to attach a calculation over related rows to each existing order, `OVER` expresses it directly.

## OVER ()

### Attach an overall total to each order

Keep `order_id` and `amount` in the `SELECT` list and put `SUM(amount) OVER ()` beside them. `OVER` makes the sum a window calculation. PostgreSQL calculates a value for the **current row**, then supplies a value for every other detail row in the result.

The empty parentheses specify neither customer partitions nor a window order. All nine input orders form one partition, and the sum uses the whole partition. Before running the query, add the two totals you already have and predict what the new column will show for orders 101 and 201.

![GROUP BY reduces nine orders to two totals. OVER keeps nine rows and attaches a calculation to each.](/images/lessons/sql-window-group-vs-detail.svg)

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       SUM(amount) OVER () AS all_orders_total
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | all_orders_total |
| --- | --- | --- | --- |
| A | 101 | 100 | 1900 |
| A | 102 | 200 | 1900 |
| A | 103 | 150 | 1900 |
| A | 104 | 300 | 1900 |
| A | 105 | 250 | 1900 |
| B | 201 | 100 | 1900 |
| B | 202 | 300 | 1900 |
| B | 203 | 300 | 1900 |
| B | 204 | 200 | 1900 |

Both orders receive **1900**, as do the other seven rows. When the current row changes from 101 to 201, the set used by the sum is still all nine orders. The inputs to the calculation stay the same. The final `ORDER BY` arranges the displayed table by customer and order ID; `OVER ()` stays empty.

The report calls for the total of **the customer who placed the order**. For order 102, dividing 200 by 1900 would measure its contribution across both customers. To use 1000 as the denominator, we need to narrow the set of rows related to order 102.

## PARTITION BY

### Calculate the total for the customer who placed each order

Add `PARTITION BY customer_id` to `OVER`. When the current row is 102, PostgreSQL uses A’s partition, orders 101–105. There is still no window order, so all five orders participate, including those on or after 102’s date. At order 202, the partition switches to B and the calculation uses orders 201–204. Each sum reads one set of rows from the same query result.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       SUM(amount) OVER (PARTITION BY customer_id) AS customer_total
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | customer_total |
| --- | --- | --- | --- |
| A | 101 | 100 | 1000 |
| A | 102 | 200 | 1000 |
| A | 103 | 150 | 1000 |
| A | 104 | 300 | 1000 |
| A | 105 | 250 | 1000 |
| B | 201 | 100 | 900 |
| B | 202 | 300 | 900 |
| B | 203 | 300 | 900 |
| B | 204 | 200 | 900 |

`customer_total` shows 1000 beside five orders and 900 beside four. The result still has nine rows. `PARTITION BY` changes the scope of the calculation for each detail row. Earlier, `GROUP BY` changed the output grain to one row per customer.

Now that we have both parts of the fraction, read `customer_total` from a CTE and calculate the percentage. Predict 20% for order 102. Order 202 divides 300 by 900, giving 33.33% after rounding. `NULLIF` leaves the share NULL if the total is zero.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), shares AS (
    SELECT customer_id, order_id, amount,
           SUM(amount) OVER (PARTITION BY customer_id) AS customer_total
    FROM window_orders
)
SELECT customer_id, order_id, amount, customer_total,
       ROUND(100.0 * amount / NULLIF(customer_total, 0), 2) AS share_pct
FROM shares
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | customer_total | share_pct |
| --- | --- | --- | --- | --- |
| A | 101 | 100 | 1000 | 10.00 |
| A | 102 | 200 | 1000 | 20.00 |
| A | 103 | 150 | 1000 | 15.00 |
| A | 104 | 300 | 1000 | 30.00 |
| A | 105 | 250 | 1000 | 25.00 |
| B | 201 | 100 | 900 | 11.11 |
| B | 202 | 300 | 900 | 33.33 |
| B | 203 | 300 | 900 | 33.33 |
| B | 204 | 200 | 900 | 22.22 |

An amount of 300 can represent a different share for each customer. To find the largest orders, we will still compare an order only with others from the same customer. A total, however, gives us no order within that partition.

## ORDER BY inside OVER and ROW_NUMBER

### Assign a position to each order by amount

Keep `PARTITION BY customer_id` and put `ORDER BY amount DESC` **inside** `OVER`. We want to read the amounts from largest to smallest separately for each customer. A’s order IDs will appear in the sequence 104, 105, 102, 103, 101. B has two orders at 300, IDs 202 and 203. If the display can give only one order first position, we need a tie-breaker. Use the smaller order ID first by adding `order_id` after `amount DESC`.

`ROW_NUMBER()` assigns 1 to the first row in that sequence, 2 to the next, and continues to the end of the partition. Numbering starts again at 1 for B. The query deliberately displays the result in ID order so you can see the difference between the order used for numbering and the order used for reading the table.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS row_num
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | row_num |
| --- | --- | --- | --- |
| A | 101 | 100 | 5 |
| A | 102 | 200 | 3 |
| A | 103 | 150 | 4 |
| A | 104 | 300 | 1 |
| A | 105 | 250 | 2 |
| B | 201 | 100 | 4 |
| B | 202 | 300 | 1 |
| B | 203 | 300 | 2 |
| B | 204 | 200 | 3 |

Look at order 101 at the top of the table. Its `row_num` is 5 because it is A’s smallest order. Order 104 appears farther down the display with number 1. The ordering inside `OVER` calculates the sequence. The final `ORDER BY customer_id, order_id` arranges the display. PostgreSQL makes no promise about result order without that final sort.

Now try removing `order_id` from `OVER` and keeping only `ORDER BY amount DESC`. Under that sort key, 202 and 203 are both 300, so PostgreSQL makes no promise about which one gets number 1. The answer can change when the input order or the way the query is executed changes. On PostgreSQL 16.15, when `VALUES` lists 202 before 203, order 202 gets 1. Swap those two rows in `VALUES` and 203 gets 1. So one run that gives 202 = 1 does not prove the tie-breaker is unnecessary. Adding `order_id` turns this sequence into a fixed rule.

Now the reporting rule changes: orders with equal amounts should receive equal ranks. We still need distinct positions for a stable display, along with a separate column that preserves ties.

## RANK and DENSE_RANK

### Follow B’s two orders at 300

For amount-based ranks, put only `amount DESC` in the order used by `RANK` and `DENSE_RANK`. Rows with equal values across **every expression in that window order** are peers. By this rule, 202 and 203 are peers. The `ROW_NUMBER` window still assigns them positions 1 and 2 because it also orders by ID.

![For B, the order is 202, 203, 204, 201. The two orders at 300 share rank 1; the order at 200 has RANK 3 and DENSE_RANK 2.](/images/lessons/sql-window-order-ranks.svg)

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS row_num,
           RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
           DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_level
    FROM window_orders
ORDER BY customer_id, row_num;
```

| customer_id | order_id | amount | row_num | amount_rank | amount_level |
| --- | --- | --- | --- | --- | --- |
| A | 104 | 300 | 1 | 1 | 1 |
| A | 105 | 250 | 2 | 2 | 2 |
| A | 102 | 200 | 3 | 3 | 3 |
| A | 103 | 150 | 4 | 4 | 4 |
| A | 101 | 100 | 5 | 5 | 5 |
| B | 202 | 300 | 1 | 1 | 1 |
| B | 203 | 300 | 2 | 1 | 1 |
| B | 204 | 200 | 3 | 3 | 2 |
| B | 201 | 100 | 4 | 4 | 3 |

`RANK` uses the starting position of each peer group. The two orders at 300 occupy positions 1 and 2, so they both have rank 1. When we reach 204 at 200, two rows already precede it and its rank is 3. `DENSE_RANK` instead counts distinct amount levels seen so far. The 300 level is 1, the 200 level is 2 and the 100 level is 3. A has no equal amounts, so its three sequences agree.

Predict what happens if you add `order_id` to the `ORDER BY` used by `RANK`. The keys of 202 and 203 then differ as `(300, 202)` and `(300, 203)`, giving them separate ranks 1 and 2. To preserve amount ties, put the ID in `ROW_NUMBER` or in the final display order.

## Top N per Group

### Apply the filter after each order has a position

The sales team needs at most two of the largest orders per customer. From the ranked table, take each customer’s first two rows by `row_num`. Putting `ROW_NUMBER() OVER (...) <= 2` directly in the same query level’s `WHERE` raises an error in PostgreSQL: `ERROR: window functions are not allowed in WHERE`. `WHERE` determines the input **before** the window assigns positions. Compute those positions in the `ranked` CTE, then filter the resulting column in the outer query.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), ranked AS (
    SELECT customer_id, order_id, amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS row_num,
           RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
           DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_level
    FROM window_orders
)
SELECT customer_id, order_id, amount, row_num
FROM ranked
WHERE row_num <= 2
ORDER BY customer_id, row_num;
```

| customer_id | order_id | amount | row_num |
| --- | --- | --- | --- |
| A | 104 | 300 | 1 |
| A | 105 | 250 | 2 |
| B | 202 | 300 | 1 |
| B | 203 | 300 | 2 |

This report takes two rows whenever a customer has at least two orders. Keep the same `ranked` CTE and change only the outer filter to test the other business rules:

| Outer condition | Business rule | A keeps | B keeps |
| --- | --- | --- | --- |
| `row_num <= 2` | At most two slots, breaking ties by ID | 104, 105 | 202, 203 |
| `amount_rank <= 2` | Include ranks through 2, keeping ties | 104, 105 | 202, 203 |
| `amount_level <= 2` | Include the two highest distinct amounts and every order at those levels | 104, 105 | 202, 203, 204 |

The first two rules give the same list **on this data**, because B’s tie for first already occupies two slots. Try a cutoff of 1 for B: `row_num` keeps only 202, while the two tie-preserving rules keep both 202 and 203. Predict the counts before changing the query.

In the `ranked` CTE, `RANK` and `DENSE_RANK` repeat the same window, `PARTITION BY customer_id ORDER BY amount DESC`. The `WINDOW` clause lets you name a window once and reuse it: add `WINDOW by_amount AS (PARTITION BY customer_id ORDER BY amount DESC)` right after `FROM window_orders`, then write `RANK() OVER by_amount` and `DENSE_RANK() OVER by_amount`. The result does not change. `ROW_NUMBER` keeps its own `OVER` because its order also includes `order_id`. Some other database systems have a `QUALIFY` clause that filters on window results at the same query level. PostgreSQL 16 has no such clause and reports a `syntax error`, so we still filter through the CTE as above.

### A tie right at the cutoff

Keep the nine orders and change just one value. Raise A's order 102 from 200 to 250. Order 104 still leads at 300. Now orders 102 and 105 both have an amount of 250 and compete for the second place.

| order_id | amount | row_num | amount_rank | amount_level |
| ---: | ---: | ---: | ---: | ---: |
| 104 | 300 | 1 | 1 | 1 |
| 102 | 250 | 2 | 2 | 2 |
| 105 | 250 | 3 | 2 | 2 |

In the SQL above, change the amount for order 102 in `VALUES` to 250. With `WHERE row_num <= 2`, order 102 takes the last slot because its ID comes before 105. With `WHERE amount_rank <= 2`, both orders clear the cutoff. A has three result rows even though we asked for orders through rank two. `amount_level <= 2` also keeps three for A because 300 and 250 are the top two distinct amounts. For B, the two rank-based rules still differ as shown in the preceding table, because B's tie is at the highest amount.

This lesson selected orders by position within a partition. In the next lesson the job is to sum spending **through the current order**. The same partition can contribute fewer or more rows as the current row and the boundaries move. That is where the window frame comes in.
