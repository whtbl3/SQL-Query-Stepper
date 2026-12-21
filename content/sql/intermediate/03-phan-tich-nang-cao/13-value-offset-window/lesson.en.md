---
schema_version: 1
title: Value and offset functions
description: 'Lesson 13: LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE.'
---

# Lesson 13. Value and Offset Functions — Read a value from another row

A running total puts one additional amount beside each order. Now the sales team only wants to compare neighboring orders: is the order they are viewing larger or smaller than this customer’s previous order? At order 103, both 102 and 104 are neighbors. We need to choose one row and read the amount on it.

Keep the nine orders and the date-and-ID order from the previous lesson. The date gives the processing sequence. The ID settles the tie between 102 and 103 on the same date. B still has its own partition.

## LAG and LEAD

### Find the previous and next order

Put the current row at 103. In A’s sequence, one position back is 102, with an amount of 200. One position ahead is 104, with an amount of 300. Order 103 itself is 150, which is 50 less than the previous order. The diagram marks the two directions.

![At order 103 with amount 150, LAG points back to order 102 at 200, and LEAD points ahead to order 104 at 300.](/images/lessons/sql-window-order-neighbors.svg)

`LAG(amount)` reads `amount` on the preceding row and brings it beside the current one. `PARTITION BY customer_id` supplies the list it can search. At the start of A, order 101 has no predecessor, so the new column is NULL. At 201, predict why that column is NULL again even though the display puts it immediately after 105.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       LAG(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_amount
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | previous_amount |
| --- | --- | --- | --- |
| A | 101 | 100 | NULL |
| A | 102 | 200 | 100 |
| A | 103 | 150 | 200 |
| A | 104 | 300 | 150 |
| A | 105 | 250 | 300 |
| B | 201 | 100 | NULL |
| B | 202 | 300 | 100 |
| B | 203 | 300 | 300 |
| B | 204 | 200 | 300 |

The lookup at 201 begins in B. A’s order 105 is outside that partition and cannot supply a previous value. The extra ID in the window order matters too. If we sort by date alone, PostgreSQL can place 103 before 102. That changes which amount `LAG` brings to each row.

After comparing each order with its predecessor, the sales team asks to see the amount of the following order. Keep the order and use `LEAD(amount)`. At 103 it reads 300. At 105 it reaches the end of A. Predict the new value at 105 before running the query.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       LEAD(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS next_amount
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | next_amount |
| --- | --- | --- | --- |
| A | 101 | 100 | 200 |
| A | 102 | 200 | 150 |
| A | 103 | 150 | 300 |
| A | 104 | 300 | 250 |
| A | 105 | 250 | NULL |
| B | 201 | 100 | 300 |
| B | 202 | 300 | 300 |
| B | 203 | 300 | 200 |
| B | 204 | 200 | NULL |

Order 105 gets NULL. `LEAD` reached the edge of the partition in the opposite direction from `LAG`. With dated records, “previous row” still means the preceding record in the declared order. For 103, that record is on the same date, June 2. A request to compare with yesterday first needs one row per calendar day and a rule for days without orders.

## Offsets and default values

### Separate a missing position from a missing amount at that position

`LAG(amount)` and `LEAD(amount)` move one row by default. Supply a second argument to change the distance. At order 103, `LAG(amount, 2)` steps past 102 to 101. When the target position does not exist, PostgreSQL returns NULL, or returns the third argument if you supply one.

Consider an import check. Use the same five rows of A but set order 102’s amount to NULL in a derived CTE to simulate a missing value. Keep the IDs, dates and sequence. The previous lookup at 101 and the lookup at 103 can both involve NULL, for different reasons:

| Current row | One position back | Result with a fallback of 0 |
| --- | --- | --- |
| 101 | No preceding position | 0 |
| 102 | Order 101 exists and its amount is 100 | 100 |
| 103 | Order 102 exists but its amount is unknown | NULL |

The second calculation in the query goes back two positions. Before running it, identify which row will get NULL because its lookup lands on 102.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), check_input AS (
    SELECT customer_id, order_date, order_id,
           CASE WHEN order_id = 102 THEN NULL ELSE amount END AS amount_for_check
    FROM window_orders
    WHERE customer_id = 'A'
)
SELECT order_id, amount_for_check,
       LAG(amount_for_check, 1, 0) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_or_zero,
       LAG(amount_for_check, 2, 0) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS two_back_or_zero
FROM check_input
ORDER BY order_id;
```

| order_id | amount_for_check | previous_or_zero | two_back_or_zero |
| --- | --- | --- | --- |
| 101 | 100 | 0 | 0 |
| 102 | NULL | 100 | 0 |
| 103 | 150 | NULL | 100 |
| 104 | 300 | 150 | NULL |
| 105 | 250 | 300 | 150 |

Order 104 steps back twice to 102 and still gets NULL. The same lookup at 102 goes beyond the start of the partition and gets 0. The default substitutes for **a position that does not exist**. It leaves a missing value at an existing position alone. If a report should treat unknown amounts as zero, that is a further business decision that can be expressed with `COALESCE`.

## LAG and LEAD can read outside the frame

In the previous lesson, a frame determined which rows could participate in a sum. Take the smallest frame here: `ROWS BETWEEN CURRENT ROW AND CURRENT ROW`. At 103 it contains only the amount 150. If `LAG` were restricted to that frame, it could not see 102. Compare `LAG` and `SUM` with the same partition, order and frame.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       LAG(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN CURRENT ROW AND CURRENT ROW
       ) AS previous_amount,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN CURRENT ROW AND CURRENT ROW
       ) AS current_only_sum
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | previous_amount | current_only_sum |
| --- | --- | --- |
| 101 | NULL | 100 |
| 102 | 100 | 200 |
| 103 | 200 | 150 |
| 104 | 150 | 300 |
| 105 | 300 | 250 |

`SUM` at 103 reads only 150. `LAG` still reads 200 from 102. `LAG` and `LEAD` move by position in the **ordered partition**, so the frame does not limit their lookup. To read the last value in a particular range, we need a group of functions that uses that range.

## FIRST_VALUE and LAST_VALUE

### Read either end of the current frame

The sales team wants to attach the first and last order amounts to every order in A for comparison. The order is still date then ID. At 103, the PostgreSQL default frame starts at the beginning of A and ends at the last peer of 103. The date-and-ID key is unique, so 103 is its only peer. This frame contains 101, 102 and 103.

`FIRST_VALUE(amount)` reads the first row in the frame: 100 from order 101. `LAST_VALUE(amount)` reads its last row: 150 from order 103. With the frame ending at 103, the function cannot see the 250 from 105. To read the last amount in the partition from every row, set the ending boundary to `UNBOUNDED FOLLOWING` and keep the starting boundary at `UNBOUNDED PRECEDING`.

![At order 103, the default frame contains 101–103 and LAST_VALUE is 150. A full-partition frame adds 104 and 105 and LAST_VALUE is 250.](/images/lessons/sql-window-order-last-value.svg)

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       FIRST_VALUE(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS first_default,
       LAST_VALUE(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS last_default,
       LAST_VALUE(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS last_full
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | amount | first_default | last_default | last_full |
| --- | --- | --- | --- | --- |
| 101 | 100 | 100 | 100 | 250 |
| 102 | 200 | 100 | 200 | 250 |
| 103 | 150 | 100 | 150 | 250 |
| 104 | 300 | 100 | 300 | 250 |
| 105 | 250 | 100 | 250 | 250 |

Read down `last_default`: 101 ends its frame at 101 and gives 100, 102 ends at 102 and gives 200, 103 gives 150, and 104 gives 300. Only 105 reaches 250. `last_full` gives 250 on all five rows, because its ending boundary stays at the partition’s end. The data and ordering are identical in those two columns. Only the scope read by `LAST_VALUE` changed.

Predict what happens if you remove `order_id` from the window order for the default `LAST_VALUE`. The frames of 102 and 103 will both include all of June 2. Without the tie-breaker, the query has not settled which same-date order appears last. Define the full order before relying on a “last” value in a report.

## NTH_VALUE

### Take the third position from the beginning of the frame

Suppose the report uses A’s third order as a comparison point. `NTH_VALUE(amount, 3)` counts from the beginning of the current frame. At 101 there is only one available row in the default frame. At 102 there are two. The third position first exists at 103, when its amount of 150 enters the frame. To attach the comparison point to all five orders, let each of them read the entire partition.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       NTH_VALUE(amount, 3) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS third_to_date,
       NTH_VALUE(amount, 3) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS third_full
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | third_to_date | third_full |
| --- | --- | --- |
| 101 | NULL | 150 |
| 102 | NULL | 150 |
| 103 | 150 | 150 |
| 104 | 150 | 150 |
| 105 | 150 | 150 |

The two early NULLs in `third_to_date` mean their frames do not yet have three positions. They say nothing about whether the third order’s amount is missing. Now predict the effect of asking for position six: even A’s full frame has only five rows.

So far we have used order to locate a row and to find a range of rows for reading values. In the final lesson, the team wants to know where an order sits in a customer’s distribution, including when several orders have the same amount.
