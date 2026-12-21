---
schema_version: 1
title: Distribution functions
description: 'Lesson 14: NTILE, PERCENT_RANK, CUME_DIST and handling ties.'
---

# Lesson 14. Distribution Functions — Read a position in a distribution

In Ranking, B’s orders 202 and 203 both received rank 1. That number alone cannot divide the orders between two reviewers. It also cannot tell us what share of the list belongs to the tied top group. These requests call for different ways of counting. We will divide the rows first, then return to rank and ties.

Keep the same nine orders. Examples using `NTILE`, `PERCENT_RANK`, and `CUME_DIST` can be run directly in PostgreSQL 16 with their included `WITH` clause. You can run the rank-and-count preparation query in Chalkline. The graded exercises still use Chalkline Store.

## NTILE

### Divide ordered rows into groups of similar size

The reviewers want the largest orders first. Within each customer, sort by descending amount. For equal amounts, put the smaller ID first so bucket assignments are repeatable. Ranking already gave us these two sequences:

| customer_id | Order IDs from largest amount to smallest |
| --- | --- |
| A | 104, 105, 102, 103, 101 |
| B | 202, 203, 204, 201 |

B’s four orders divide evenly into two groups of two. A has five orders: two for each group with one left over. `NTILE(2)` gives the extra row to the first bucket, so 104, 105, and 102 go into bucket 1, while 103 and 101 go into bucket 2. This balances the **number of rows** by position. The distances between their amounts still depend on the data.

![NTILE(2) gives A two buckets of three and two rows. B gets two buckets of two rows each.](/images/lessons/sql-window-order-buckets.svg)

Try moving to three buckets. With five rows in A, give each bucket one row first and two remain. The first two buckets receive an extra row, yielding sizes 2, 2, 1. For B, four rows become sizes 2, 1, 1. If you request six buckets for A’s five rows, the first five buckets get one order each and the sixth has no row. Apply that same reasoning to B before looking at the bucket columns.

```sql
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       NTILE(2) OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS two_buckets,
       NTILE(3) OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS three_buckets,
       NTILE(6) OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS six_buckets
FROM window_orders
ORDER BY customer_id, amount DESC, order_id;
```

| customer_id | order_id | amount | two_buckets | three_buckets | six_buckets |
| --- | --- | --- | --- | --- | --- |
| A | 104 | 300 | 1 | 1 | 1 |
| A | 105 | 250 | 1 | 1 | 2 |
| A | 102 | 200 | 1 | 2 | 3 |
| A | 103 | 150 | 2 | 2 | 4 |
| A | 101 | 100 | 2 | 3 | 5 |
| B | 202 | 300 | 1 | 1 | 1 |
| B | 203 | 300 | 1 | 1 | 2 |
| B | 204 | 200 | 2 | 2 | 3 |
| B | 201 | 100 | 2 | 3 | 4 |

Find B’s two orders at 300 in `two_buckets`. Both go into bucket 1 because it has two places. In `six_buckets`, each populated bucket has one place: 202 goes into bucket 1 and 203 into bucket 2. Equal amounts can fall on opposite sides of a boundary. The ID makes the split repeatable. When the report needs orders of equal value to share a relative position, order by amount alone and use rank.

## PERCENT_RANK

### Measure where an amount’s rank begins in the list

The sales team wants to know how far B’s order 204, with an amount of 200, sits from the highest amount. Before calculating a ratio, find two numbers: its rank and the number of rows in B’s partition. Keep `ORDER BY amount DESC` in `RANK` so the two orders at 300 share a rank. Add ID in the outer display order so the table is stable to read.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
       COUNT(*) OVER (PARTITION BY customer_id) AS partition_size
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

| order_id | amount | amount_rank | partition_size |
| --- | --- | --- | --- |
| 202 | 300 | 1 | 4 |
| 203 | 300 | 1 | 4 |
| 204 | 200 | 3 | 4 |
| 201 | 100 | 4 | 4 |

B has four rows. Rank 1 marks the beginning. Order 204’s rank 3 is two positions from that start. In a four-row partition the distance between the first and last positions is three. The relative position at 200 is therefore `(3 − 1) / (4 − 1) = 2/3`. The two orders at rank 1 both get 0. Order 201, at rank 4, gets 1.

`PERCENT_RANK()` calculates `(RANK − 1) / (partition rows − 1)` when the partition has more than one row. PostgreSQL returns 0 for a one-row partition. We are sorting in descending order, so 0 marks the first and highest amount. Changing to ascending would reverse that interpretation.

```sql
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
       ROUND(PERCENT_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC)::numeric, 2) AS relative_rank
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

| order_id | amount | amount_rank | relative_rank |
| --- | --- | --- | --- |
| 202 | 300 | 1 | 0.00 |
| 203 | 300 | 1 | 0.00 |
| 204 | 200 | 3 | 0.67 |
| 201 | 100 | 4 | 1.00 |

Order 204’s value of 0.67 comes from **where its rank starts**. The team has another question: after reading every order worth at least 200, what share of the list have they read? This time the count needs to include all rows tied at the current amount.

## CUME_DIST

### Measure how much of the list has passed, including the whole current peer group

Return to the beginning of B’s list. Orders 202 and 203 both have an amount of 300, so finishing that amount level means reading two of the four rows. At 200, we add order 204 and reach three of four. At 100, every row has been counted.

| Current amount | Orders preceding or tied in descending order | Rows over total | Share |
| ---: | --- | --- | ---: |
| 300 | 202, 203 | 2 / 4 | 0.50 |
| 200 | 202, 203, 204 | 3 / 4 | 0.75 |
| 100 | 202, 203, 204, 201 | 4 / 4 | 1.00 |

`CUME_DIST()` returns that share on each row. The two tied orders get 0.50 because both calculations reach the end of the same peer group. The count follows the `OVER` order. With descending amounts, it counts orders greater than or equal to the current one.

```sql
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       ROUND(CUME_DIST() OVER (PARTITION BY customer_id ORDER BY amount DESC)::numeric, 2) AS cumulative_share
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

| order_id | amount | cumulative_share |
| --- | --- | --- |
| 202 | 300 | 0.50 |
| 203 | 300 | 0.50 |
| 204 | 200 | 0.75 |
| 201 | 100 | 1.00 |

Put both results beside order 202. `PERCENT_RANK` uses the start of the 300 group at rank 1 and gives 0. `CUME_DIST` reaches the end of that group and counts two rows, giving 0.50. At 204 the fractions are 2/3 and 3/4. Before naming the column, decide whether the report needs the starting rank or the share of rows already read.

**Try it on the same data.** Keep all of B and add order ID after `amount DESC` **inside** the two distribution functions. Predict which values of 202 and 203 will diverge. Then change the filter so only 201 reaches the window. Write down both measures for that one-row partition.

Results to compare, with both functions ordered by `amount DESC, order_id`:

| order_id | amount | relative_rank | cumulative_share |
| --- | --- | --- | --- |
| 202 | 300 | 0.00 | 0.25 |
| 203 | 300 | 0.33 | 0.50 |
| 204 | 200 | 0.67 | 0.75 |
| 201 | 100 | 1.00 | 1.00 |

Orders 202 and 203 now differ in both columns. Adding order ID makes the sort key unique, so the two orders are no longer peers. Order 203 now has rank 2, so its `PERCENT_RANK` is `(2 − 1)/(4 − 1) ≈ 0.33`. The `CUME_DIST` of 202 counts only itself, giving 1/4. Orders 204 and 201 keep their values. With only order 201 in the partition, `PERCENT_RANK` = 0 and `CUME_DIST` = 1 (1/1). If you drop `ORDER BY` from `OVER` entirely, every row of the partition is a peer of every other, so every row gets `PERCENT_RANK` = 0 and `CUME_DIST` = 1.

## Which functions read the window frame?

When you see `OVER`, work out the partition and the order first. Then identify whether the function reads a frame. At order 103, a current-row-only frame is enough for `SUM` to return 150. With the same frame, `LAG` still steps back to 102 and reads 200. The two functions use different inputs.

| Functions | Depend on the window frame? | What they read in this chapter |
| --- | --- | --- |
| `SUM`, `AVG`, `COUNT`, `MIN`, `MAX` with `OVER` | Yes | The rows in the frame for the current row |
| `FIRST_VALUE`, `LAST_VALUE`, `NTH_VALUE` | Yes | A value at a position within the frame |
| `ROW_NUMBER`, `RANK`, `DENSE_RANK` | No | A position or peer group in the ordered partition |
| `LAG`, `LEAD` | No | A position relative to the current row in the ordered partition |
| `NTILE`, `PERCENT_RANK`, `CUME_DIST` | No | Positions, peer groups, and row counts in the partition |

**Explain it before taking the quiz.** Choose one row from each customer. Identify its partition, which orders could be its peers, and which rows would feed its day-end sum. Then select the top orders under two rules: exactly two slots, and every order at the two highest distinct amounts. You can check every decision against the data before translating it into SQL.

## Practice three ways of dividing and measuring position

The sales team wants a report on B's four orders. For each order, report three numbers. First, which group gets the order when the list is split into two groups of similar size? Second, where does this amount's rank fall relative to the start of the list? Third, after counting all orders at this amount or higher, what fraction of the list have we counted?

Use `NTILE(2)` for the first question. Break ties by ascending order ID so assignment to groups is deterministic. The other two calculations should treat equal amounts as peers, so use `PERCENT_RANK()` and `CUME_DIST()` with just `amount DESC`. Replace the three `NULL` placeholders below, then run the query in PostgreSQL. The `WHERE` clause keeps only B before the windows run, so each calculation sees four rows.

```sql
WITH window_orders(order_id, customer_id, amount) AS (
    VALUES (101, 'A', 100), (102, 'A', 200), (103, 'A', 150),
           (104, 'A', 300), (105, 'A', 250), (201, 'B', 100),
           (202, 'B', 300), (203, 'B', 300), (204, 'B', 200)
)
SELECT order_id, amount,
       NULL AS bucket,
       NULL AS relative_rank,
       NULL AS cumulative_share
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

For a hint, trace order 204 at 200. It is third in the list and belongs to group 2. The two orders at 300 occupy positions 1 and 2, so the rank of 200 is 3. That rank starts at relative position `(3 − 1)/(4 − 1)`, and the list is `3/4` complete after reading through that amount. Compare all four orders against the table, rounding the last two columns to two decimal places.

| order_id | amount | bucket | relative_rank | cumulative_share |
| ---: | ---: | ---: | ---: | ---: |
| 202 | 300 | 1 | 0.00 | 0.50 |
| 203 | 300 | 1 | 0.00 | 0.50 |
| 204 | 200 | 2 | 0.67 | 0.75 |
| 201 | 100 | 2 | 1.00 | 1.00 |

Change just `NTILE(2)` to `NTILE(4)` to try another assignment. Orders 202 and 203 now belong to different buckets, while both position measures still tie. Bucket assignment counts slots. The other two measures keep orders with equal amounts together.

The functions in this lesson attach a position to each row. When you need the value at a percentile itself, such as B's median amount, PostgreSQL uses the aggregates `percentile_cont` or `percentile_disc` with `WITHIN GROUP (ORDER BY ...)`. They return one value for the whole group.

[PostgreSQL 16 — Window functions](https://www.postgresql.org/docs/16/functions-window.html) · [Ordered-set aggregates](https://www.postgresql.org/docs/16/functions-aggregate.html#FUNCTIONS-ORDEREDSET-TABLE)
