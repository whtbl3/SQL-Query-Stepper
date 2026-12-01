---
schema_version: 1
title: Aggregate window functions
description: 'Lesson 12: SUM/AVG/COUNT/MIN/MAX, frames, and running and moving aggregates.'
---

# Lesson 12. Aggregate Window Functions — Read the frame before calculating a running total

In the previous lesson, order 102 kept its amount of 200 and gained customer A’s total of 1000. The reconciliation team now needs two more columns. One shows spending immediately after processing each order. The other shows spending through the end of that order’s date. They differ on June 2, which contains orders 102 and 103. Follow the rows each sum can read to see where the difference comes from.

## PARTITION BY, ORDER BY, and the window frame

### Choose the rows for one calculation

Start with order 102. It belongs to A, so orders from B never enter the sum for this row. That is what `PARTITION BY customer_id` decides. A partition here is a set of input rows for the calculation. It has no bearing on how PostgreSQL stores the table on disk.

Read A’s orders by date, then by ID so 102 comes before 103. That sets the order inside `OVER`. We know which orders come before or after, but we still need to decide **how far to read**. A total immediately after 102 uses 101 and 102. A total through the end of June 2 adds 103 and stops before 104. The rows that actually enter the sum for one current row form its **window frame**.

![Nine orders form two partitions. Choose an order to see which rows enter SUM and what their total is.](/images/lessons/sql-window-frame-explorer.svg)

The A and B groups show the partitions. The outlined order is the **current row**. The shaded rows supply the inputs for that order’s sum. Select 102 in Running ROWS. Two amounts, 100 and 200, add up to 300. Orders 104 and 105 still belong to A but lie outside the frame. Choose 103 and its 150 enters the frame, raising the total to 450. At 201, the partition changes to B. Only 100 goes into its first sum.

In Ranking, a partition and a sequence were enough to assign positions. A windowed sum also needs to know which part of that sequence to read. PostgreSQL has a default rule when we leave the frame unspecified.

## The default window frame in PostgreSQL

### OVER () on A’s five orders

Start by limiting the input to customer A with `WHERE`. At this query level, `WHERE` has finished before the windowed sum runs. A’s five rows are the complete input. `OVER ()` neither splits them further nor specifies a window order. Every row uses all five amounts: 100 + 200 + 150 + 300 + 250 = 1000.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount, SUM(amount) OVER () AS input_total
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | amount | input_total |
| --- | --- | --- |
| 101 | 100 | 1000 |
| 102 | 200 | 1000 |
| 103 | 150 | 1000 |
| 104 | 300 | 1000 |
| 105 | 250 | 1000 |

Order 101 gets 1000 even though it has the earliest date. The sum has no boundary at 101’s date. The final `ORDER BY order_id` arranges the output for display. The frame is decided inside `OVER`.

### With PARTITION BY and no ORDER BY inside OVER

Bring back all nine orders, with `PARTITION BY customer_id` this time. To predict what 203 receives, start by finding B’s partition. Add 100 + 300 + 300 + 200 before looking at the result. There is still no order inside the window, so each frame contains the entire partition. A shows 1000 on its five rows, and B shows 900 on its four rows.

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

### ORDER BY date with an implicit frame

Put `ORDER BY order_date` inside `OVER`, after the partition. We have not declared the frame, but PostgreSQL now has an order it can use to decide where to stop. In PostgreSQL 16, the default with `ORDER BY` is equivalent to:

> `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`

`BETWEEN` gives the frame two bounds. `UNBOUNDED PRECEDING` sets the starting point at the beginning of the partition. Order 101 stays in the calculation even as we move on to 104. `RANGE` reads the values of the window’s order keys. With it, the ending bound `CURRENT ROW` reaches the **last peer** of the current row. The only order key here is `order_date`. Orders 102 and 103 share June 2, so the sum includes the whole date even while evaluating either one of those orders.

Before running the query, work through A’s five rows. The amounts here are listed by ID to help you trace them. The order of equal-date rows within the group does not affect this sum.

| order_id | amount | Amounts included | SUM |
| ---:| ---:| --- | ---:|
| 101 | 100 | 100 | 100 |
| 102 | 200 | 100 + 200 + 150 | 450 |
| 103 | 150 | 100 + 200 + 150 | 450 |
| 104 | 300 | 100 + 200 + 150 + 300 | 750 |
| 105 | 250 | 100 + 200 + 150 + 300 + 250 | 1000 |

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS through_date
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | through_date |
| --- | --- | --- | --- |
| A | 101 | 100 | 100 |
| A | 102 | 200 | 450 |
| A | 103 | 150 | 450 |
| A | 104 | 300 | 750 |
| A | 105 | 250 | 1000 |
| B | 201 | 100 | 100 |
| B | 202 | 300 | 400 |
| B | 203 | 300 | 700 |
| B | 204 | 200 | 900 |

Order 102’s value of 450 includes the 150 from 103. The ending bound reads the **date** of order 102. At 104 on June 3, the bound advances to the next date and the total grows to 750. Two totals of 450 work for a day-end report. If we need the total right after each order, the two orders on June 2 need separate positions.

## Peer rows

### Compare the full window order key

Peer rows are in the same partition and tie on **every** expression in that window’s `ORDER BY`. Orders 102 and 103 share a date. They become two groups when we add order ID to the key:

| Window order | Key for 102 | Key for 103 | Peer groups |
| --- | --- | --- | --- |
| `ORDER BY order_date` | 2026-06-02 | 2026-06-02 | One group containing both orders |
| `ORDER BY order_date, order_id` | (2026-06-02, 102) | (2026-06-02, 103) | Two one-order groups |

These are the same nine orders with a different comparison key. Order 202 also has date June 2, but it belongs to B, so it is outside A’s peer group. In the explorer, start at 102 and find both June 2 rows shaded under date-only RANGE. Switch to Running ROWS and order 103 waits for its own turn. That switch changes **both the ordering and the boundary rule**. We need to compare the calculations separately to see the effect of each change.

## ROWS and RANGE

### Separate the order keys from the type of frame

`ROWS` uses positions in the window order. In `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, the frame ends at the exact position being evaluated. Sorting by date and ID places 102 after 101 and before 103, so the sum at 102 is 100 + 200 = 300.

Read the next table in **two pairs**. First keep the default frame and change the order from date alone to date and ID. Then keep date and ID and change from the default frame to explicit ROWS. Predict which comparison changes the amount shown at 102.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       SUM(amount) OVER (PARTITION BY customer_id) AS no_order,
       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS range_by_date,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS rows_by_date_and_id,
       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS range_by_date_and_id
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | no_order | range_by_date | rows_by_date_and_id | range_by_date_and_id |
| --- | --- | --- | --- | --- |
| 101 | 1000 | 100 | 100 | 100 |
| 102 | 1000 | 450 | 300 | 300 |
| 103 | 1000 | 450 | 450 | 450 |
| 104 | 1000 | 750 | 750 | 750 |
| 105 | 1000 | 1000 | 1000 | 1000 |

`range_by_date` and `range_by_date_and_id` differ at 102: adding the ID leaves it in a peer group of one. The last two columns agree because date and ID give each order a unique position. Under RANGE the frame ends at the end of a one-row peer group. Under ROWS it ends at the current position. The key happens to make those boundaries coincide.

Keep `ROWS` and remove the ID from the window order to see the remaining problem:

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

PostgreSQL may process 102 before or after 103 within their shared date. With 102 first, the totals for IDs 102 and 103 are 300 and 450. With 103 first, order 103 gets 250 and order 102 gets 450. The final `ORDER BY order_id` only arranges the display. It cannot choose the calculation order of tied rows. For a total immediately after each order, put the tie-breaker inside `OVER`.

## Frame boundaries

### Keep order 103 current and move each endpoint

Write A’s sequence before changing the frame: 101, 102, **103**, 104, 105. Keep that partition and order fixed. In ROWS, `1 PRECEDING` at order 103 means the immediately preceding position (102); `1 FOLLOWING` means the immediately following position (104). `CURRENT ROW` means 103. Use `UNBOUNDED PRECEDING` or `UNBOUNDED FOLLOWING` to reach the beginning or end of the partition.

| Clause after `ROWS BETWEEN` | A’s orders in the frame at 103 | Calculation |
| --- | --- | --- |
| `UNBOUNDED PRECEDING AND CURRENT ROW` | 101, 102, 103 | 100 + 200 + 150 = 450 |
| `1 PRECEDING AND CURRENT ROW` | 102, 103 | 200 + 150 = 350 |
| `1 PRECEDING AND 1 FOLLOWING` | 102, 103, 104 | 200 + 150 + 300 = 650 |
| `CURRENT ROW AND UNBOUNDED FOLLOWING` | 103, 104, 105 | 150 + 300 + 250 = 700 |
| `UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | 101, 102, 103, 104, 105 | 100 + 200 + 150 + 300 + 250 = 1000 |

All five sums get the same input inside `calculations`. The outer query only **displays** order 103. Putting `WHERE order_id = 103` inside the CTE would remove the other orders before any frame is calculated.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), calculations AS (
    SELECT order_id,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS from_start,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
           ) AS previous_one,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING
           ) AS around_one,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING
           ) AS through_end,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
           ) AS whole_partition
    FROM window_orders
)
SELECT *
FROM calculations
WHERE order_id = 103;
```

| order_id | from_start | previous_one | around_one | through_end | whole_partition |
| --- | --- | --- | --- | --- | --- |
| 103 | 450 | 350 | 650 | 700 | 1000 |

Move the current row to 101 in the third case. Only 101 and 102 can contribute, totaling 300, because there is no preceding position in A. PostgreSQL uses the rows that exist within the partition. It adds neither blank rows nor zero values at the edge.

## Running total

### Record spending immediately after each order

The first pair of bounds gives us the transaction report. Start at each customer’s first order and stop at the exact order being processed. Use date and ID so same-date orders have separate, definite positions. A starts with 100 at 101, grows to 300 at 102 and reaches 450 at 103. B starts its own total at 100 for order 201, even though A just ended at 1000.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, order_date, amount,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | order_date | amount | running_total |
| --- | --- | --- | --- | --- |
| A | 101 | 2026-06-01 | 100 | 100 |
| A | 102 | 2026-06-02 | 200 | 300 |
| A | 103 | 2026-06-02 | 150 | 450 |
| A | 104 | 2026-06-03 | 300 | 750 |
| A | 105 | 2026-06-04 | 250 | 1000 |
| B | 201 | 2026-06-01 | 100 | 100 |
| B | 202 | 2026-06-02 | 300 | 400 |
| B | 203 | 2026-06-03 | 300 | 700 |
| B | 204 | 2026-06-04 | 200 | 900 |

Check the last order for each customer. At that point the running frame has reached the end, so the total agrees with the `GROUP BY` report from the previous lesson. Earlier orders keep their own partial totals.

## Moving average

### Average the three most recent orders

A running total measures everything spent so far. To see typical recent order amounts, the sales team wants an average of **the latest three orders, including the current order**. We can reuse the calculation order. The starting boundary now goes back at most two positions and moves with the current row. Include the current order and `2 PRECEDING` gives at most three rows. `3 PRECEDING` would allow four.

At 101, the only amount is 100, so the AVG denominator is 1. At 102, it is 2 because the amounts are 100 and 200. At 103, three rows are available. When we move to 104, order 101 leaves the frame and 104 enters: the calculation becomes (200 + 150 + 300) / 3. Use the explorer’s three-row mode at 104 to find the inputs before checking the average.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, order_date, amount,
       ROUND(AVG(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | order_date | amount | moving_avg |
| --- | --- | --- | --- | --- |
| A | 101 | 2026-06-01 | 100 | 100.00 |
| A | 102 | 2026-06-02 | 200 | 150.00 |
| A | 103 | 2026-06-02 | 150 | 150.00 |
| A | 104 | 2026-06-03 | 300 | 216.67 |
| A | 105 | 2026-06-04 | 250 | 233.33 |
| B | 201 | 2026-06-01 | 100 | 100.00 |
| B | 202 | 2026-06-02 | 300 | 200.00 |
| B | 203 | 2026-06-03 | 300 | 233.33 |
| B | 204 | 2026-06-04 | 200 | 266.67 |

The three rows at 104 span just two dates, June 2 and June 3. A report for the latest three calendar days needs a date range and a decision about days with no orders. Counting three positions, as this frame does, does not supply any missing dates.

For a calendar range, use `RANGE` with an `INTERVAL` offset on the date column. `SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date RANGE BETWEEN INTERVAL '1 day' PRECEDING AND CURRENT ROW)` adds the orders from the current day and the day before. At 104 (June 3), the frame holds 102, 103 and 104, for a total of 650. At 105 (June 4), only 104 and 105 remain, for 550. A day with no orders simply contributes no rows to the frame. PostgreSQL 16 also has the `GROUPS` unit, which counts peer groups instead of rows, and the `EXCLUDE` option, which removes the current row or its peer group from the frame. The PostgreSQL documentation linked at the end describes both.

### When the frame contains a NULL

The denominators above are 1, 2 and 3 because every order has an amount. Suppose order 102 has no amount recorded yet, so its `amount` is `NULL`. Row 102 is still in the frame, because the frame picks rows by position. However, `AVG`, `SUM` and `COUNT(amount)` skip `NULL` values, just like `COUNT(o.order_id)` in the Conditional Aggregation lesson. Only `COUNT(*)` counts every row in the frame. The query below uses only A's five orders. A `WINDOW` clause (seen in the Ranking lesson) names the frame `last_three` once so the four columns read the same frame.

Before running it, predict row 103: the frame holds 101, 102 and 103, but only two values, 100 and 150.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', NULL),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250)
)
SELECT order_id, amount,
       ROUND(AVG(amount) OVER last_three, 2) AS moving_avg,
       SUM(amount) OVER last_three AS amount_sum,
       COUNT(amount) OVER last_three AS amount_count,
       COUNT(*) OVER last_three AS row_count
FROM window_orders
WINDOW last_three AS (
    PARTITION BY customer_id ORDER BY order_date, order_id
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
)
ORDER BY order_id;
```

| order_id | amount | moving_avg | amount_sum | amount_count | row_count |
| --- | --- | --- | --- | --- | --- |
| 101 | 100 | 100.00 | 100 | 1 | 1 |
| 102 | NULL | 100.00 | 100 | 1 | 2 |
| 103 | 150 | 125.00 | 250 | 2 | 3 |
| 104 | 300 | 225.00 | 450 | 2 | 3 |
| 105 | 250 | 233.33 | 700 | 3 | 3 |

At 103, `row_count` is 3 but `amount_count` is 2, so `AVG` is 250 / 2 = 125, not 250 / 3. At 102, the frame has two rows but only one value, so `AVG` stays at 100. At 104, order 101 leaves the frame; what remains is `NULL`, 150 and 300, so `AVG` is 450 / 2 = 225. By 105 the `NULL` row has left the frame and the denominator is back to 3. If the report should treat a missing amount as 0, write `COALESCE(amount, 0)` inside `AVG`. The denominator then equals the number of rows in the frame.

## Review the frame before choosing the function

| Window definition | How to find the scope |
| --- | --- |
| No `PARTITION BY` | One partition with all input rows at the current query level |
| With or without `PARTITION BY`, but no `ORDER BY` in `OVER` | The default frame is the entire partition |
| `ORDER BY` in `OVER` with no explicit frame | Default RANGE from the partition start through the current peer group |
| Explicit frame | Use the declared unit and boundaries, within the partition |

`SUM`, `AVG`, `COUNT`, `MIN`, and `MAX` read rows in the frame when used as window functions. This table describes the frame rules; some functions with `OVER` read a different set. In the next lesson, we will keep the same order and compare `LAG`, which reads one position back, with `LAST_VALUE`, which looks at the end of its frame.

[PostgreSQL 16 — Window function calls](https://www.postgresql.org/docs/16/sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS)
