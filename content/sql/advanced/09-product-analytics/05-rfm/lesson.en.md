---
schema_version: 1
title: "Score and segment customers with RFM"
description: "Marketing wants customers who bought repeatedly but have been absent as of July 1, 2026"
---

# Score and segment customers with RFM

## From order totals to customer segments

You have used `GROUP BY` to count orders and calculate revenue by customer. When Chalkline Store plans a retention campaign, those totals tell you who has purchased often. Someone who ordered three times and then disappeared for two months needs different treatment from someone who ordered three times and was here yesterday. Add **Recency** (R), the days from the latest order to a reference date. The order count is **Frequency** (F), and combined spend is **Monetary** (M).

Marketing needs exactly one row per customer so it can build a contact list. Keep that output in mind as you read the data. The source has one row per order, so choose eligible orders before reducing them to one row per customer. The raw measures show what each customer did. Then the scores and labels make that behavior actionable.
## Orders and campaign eligibility

The marketing team wants to group customers who have purchased so it can decide whom to target for retention. This is an illustrative slice of Chalkline Store with simplified dates and amounts. The real `orders` table has one row per `order_id`, stores a timestamp in `ordered_at`, and stores the order value in `total` (USD). The dates below are the UTC calendar dates of `ordered_at`.

| order_id | customer_id | order_day | status | total (USD) |
| ---: | ---: | --- | --- | ---: |
| 101 | 1 | 2026-06-14 | completed | 20 |
| 102 | 1 | 2026-06-28 | completed | 40 |
| 103 | 1 | 2026-07-03 | cancelled | 900 |
| 104 | 2 | 2026-06-15 | completed | 25 |
| 105 | 2 | 2026-06-28 | completed | 35 |
| 106 | 3 | 2026-05-01 | completed | 10 |
| 107 | 3 | 2026-06-01 | completed | 10 |
| 108 | 3 | 2026-06-29 | completed | 10 |
| 109 | 4 | 2026-05-30 | completed | 90 |
| 110 | 5 | 2026-04-04 | completed | 10 |
| 111 | 5 | 2026-06-18 | completed | 20 |
| 112 | 5 | 2026-06-30 | completed | 70 |
| 113 | 6 | 2026-06-25 | cancelled | 200 |

Here Monetary means the sum of eligible order values from `orders.total`, before refunds. The fixed-threshold campaign at the end of the lesson sets its rule on spend after refunds. Its small dataset treats `amount` as each order's value after refunds, so the SQL there only sums `amount`. If your business uses cash actually collected, aggregate successful `payments` by `order_id`: add charges, subtract refunds, and handle unpaid orders according to the reporting policy. Join that one-row-per-order result to `orders`. Joining individual payments or item lines before counting would count an order twice when it matches two rows.

### From `ordered_at` to `order_day`

The `order_day` column in the example is already a `date`. In the real table, `ordered_at` is a `timestamptz`, an absolute point in time whose calendar day depends on the time zone used to read it. This lesson takes the UTC day with `(ordered_at AT TIME ZONE 'UTC')::date`. `AT TIME ZONE 'UTC'` returns the UTC wall-clock time as a `timestamp`, and `::date` drops the time of day. Writing `ordered_at::date` directly converts in the session's TimeZone, so the result can differ between servers or clients.

To filter a period on a timestamp column, use two half-open boundaries: `ordered_at >= TIMESTAMPTZ '2026-06-01 00:00:00+00' AND ordered_at < TIMESTAMPTZ '2026-07-01 00:00:00+00'`. The lower boundary is included and the upper one is not, so an order at exactly midnight on July 1 belongs to the next period. The `+00` places each boundary at UTC midnight. Without it, the string is read in the session's TimeZone. Writing `<= '2026-06-30 23:59:59'` misses orders in the final second that carry fractional seconds.

The three orders below sit near the boundary. Before running the query, guess the UTC day of order 202, which is written in UTC+7.

```sql runnable
WITH orders(order_id, ordered_at) AS (
  VALUES (201, TIMESTAMPTZ '2026-06-30 23:30:00+00'),
         (202, TIMESTAMPTZ '2026-07-01 06:00:00+07'),
         (203, TIMESTAMPTZ '2026-07-01 00:00:00+00')
)
SELECT order_id,
       ordered_at AT TIME ZONE 'UTC' AS utc_time,
       (ordered_at AT TIME ZONE 'UTC')::date AS order_day,
       ordered_at >= TIMESTAMPTZ '2026-06-01 00:00:00+00'
         AND ordered_at < TIMESTAMPTZ '2026-07-01 00:00:00+00' AS in_june_utc,
       DATE '2026-07-01' - (ordered_at AT TIME ZONE 'UTC')::date AS days_before_cutoff
FROM orders
ORDER BY order_id;
```

| order_id | utc_time | order_day | in_june_utc | days_before_cutoff |
| ---: | --- | --- | --- | ---: |
| 201 | 2026-06-30 23:30:00 | 2026-06-30 | true | 1 |
| 202 | 2026-06-30 23:00:00 | 2026-06-30 | true | 1 |
| 203 | 2026-07-01 00:00:00 | 2026-07-01 | false | 0 |

Order 202 is written as 06:00 on July 1 in UTC+7, which is 23:00 on June 30 in UTC, so it still belongs to June. Order 203 is at exactly UTC midnight and falls outside the period. The last column subtracts two `date` values and returns a day count of type `integer`. Subtracting two `timestamptz` values returns an `interval` such as `3 days 05:00:00`, so convert to dates before subtracting. The Practice exercise on Chalkline Store needs exactly these two steps: filter the period with two `+00` boundaries and take the UTC day of the latest order.

### Eligible orders

Keep `completed` orders with a customer ID. In the real table, walk-in orders can have `customer_id IS NULL`. They are outside this campaign because it sends offers to known customers. The result still has **one row per eligible order**. Order 103 drops out even though it is newer than order 102 for the same customer. Taking the latest date before filtering could make customer 1 look more recent or move everyone's reference date to the wrong day.

Run this short query first. You will see 11 eligible rows. Check the `order_id` values to identify the two orders that dropped out.

```sql runnable
WITH orders(order_id, customer_id, order_day, status, total) AS (
  VALUES (101, 1, DATE '2026-06-14', 'completed', 20),
         (102, 1, DATE '2026-06-28', 'completed', 40),
         (103, 1, DATE '2026-07-03', 'cancelled', 900),
         (104, 2, DATE '2026-06-15', 'completed', 25),
         (105, 2, DATE '2026-06-28', 'completed', 35),
         (106, 3, DATE '2026-05-01', 'completed', 10),
         (107, 3, DATE '2026-06-01', 'completed', 10),
         (108, 3, DATE '2026-06-29', 'completed', 10),
         (109, 4, DATE '2026-05-30', 'completed', 90),
         (110, 5, DATE '2026-04-04', 'completed', 10),
         (111, 5, DATE '2026-06-18', 'completed', 20),
         (112, 5, DATE '2026-06-30', 'completed', 70),
         (113, 6, DATE '2026-06-25', 'cancelled', 200)
)
SELECT order_id, customer_id, order_day, total
FROM orders
WHERE status = 'completed' AND customer_id IS NOT NULL
ORDER BY order_id;
```

| order_id | customer_id | order_day | total |
| ---: | ---: | --- | ---: |
| 101 | 1 | 2026-06-14 | 20 |
| 102 | 1 | 2026-06-28 | 40 |
| 104 | 2 | 2026-06-15 | 25 |
| 105 | 2 | 2026-06-28 | 35 |
| 106 | 3 | 2026-05-01 | 10 |
| 107 | 3 | 2026-06-01 | 10 |
| 108 | 3 | 2026-06-29 | 10 |
| 109 | 4 | 2026-05-30 | 90 |
| 110 | 5 | 2026-04-04 | 10 |
| 111 | 5 | 2026-06-18 | 20 |
| 112 | 5 | 2026-06-30 | 70 |

## As-of date and raw RFM

The as-of date is the day from which we measure how long ago customers purchased. A fixed date such as `DATE '2026-07-01'` lets you rerun the same reporting period. Specify the boundary: the fixed-threshold campaign later in the lesson uses dates **before** the cutoff. The dynamic date in the example below is **the day after the latest purchase date in the eligible order set**. By construction, every eligible order from this run precedes that cutoff. When a newer completed order arrives, the next run moves it.

Put the 11 filtered rows in `eligible_orders`. The expression below reads that set and reduces it to one row. Adding `1` to a `date` moves it to the next day.

```sql
SELECT MAX(order_day) AS latest_eligible_day,
         MAX(order_day) + 1 AS as_of_date
  FROM eligible_orders;
```

| latest_eligible_day | as_of_date |
| --- | --- |
| 2026-06-30 | 2026-07-01 |

The filtered table lost two cancelled orders and kept the order grain. Order 112 on June 30 is its latest row, so July 1 is the cutoff. The cutoff table has **one row for the entire scoring run**. Attach it to each order so every customer uses the same date. If no orders qualify, `MAX(order_day)` and the dynamic as-of date are both `NULL`, and there are no customer rows to score. For a report that must display customers who have never purchased, start from `customers` and join the per-customer result. Keep R as `NULL` and set F and M to zero if that is the reporting policy.

### Raw RFM

Every order now uses the July 1 cutoff. This is where the grain changes, since marketing needs one row per customer. `GROUP BY customer_id` collects each customer's orders. R is the as-of date minus the latest order date, a `date - date` subtraction that gives a whole number of days. F is `COUNT(*)` because each input row represents one order, and M is `SUM(total)` under the agreed definition. For customer 1, June 28 gives an R of 3 days. Count two orders and add 20 + 40 = 60. Customer 6 has no raw row because that customer's only order was excluded.

Put the reference date in `cutoff`. `CROSS JOIN` with a one-row table attaches the cutoff to every order without multiplying orders. Then `GROUP BY` collects the orders for each customer.

```sql
SELECT o.customer_id, MAX(o.order_day) AS last_order_day,
         c.as_of_date - MAX(o.order_day) AS recency_days,
         COUNT(*) AS frequency, SUM(o.total) AS monetary
  FROM eligible_orders o
  CROSS JOIN cutoff c
  GROUP BY o.customer_id, c.as_of_date;
```

| customer_id | last_order_day | recency_days | frequency | monetary |
| ---: | --- | ---: | ---: | ---: |
| 1 | 2026-06-28 | 3 | 2 | 60 |
| 2 | 2026-06-28 | 3 | 2 | 60 |
| 3 | 2026-06-29 | 2 | 3 | 30 |
| 4 | 2026-05-30 | 32 | 1 | 90 |
| 5 | 2026-06-30 | 1 | 3 | 100 |

## NTILE(3) and CASE WHEN

The raw table shows that customer 3 ordered more often than customer 1 and spent less. A single ranking would hide that difference. Keep three independent rankings so each score can explain a different aspect of behavior. The **RFM scoring** practice convention treats a higher score as better. `NTILE(3)` numbers buckets starting at 1 in the sorted order. Sort R **descending** (longest absence to most recent), and sort F and M **ascending** (fewest orders to most, lowest spend to highest). Add `customer_id ASC` to all three sorts so tied customers have a reproducible order. Five customers give buckets of 2, 2, and 1 row.

| Measure | Bucket 1 | Bucket 2 | Bucket 3 |
| --- | --- | --- | --- |
| R | 4, 1 | 2, 3 | 5 |
| F | 4, 1 | 2, 3 | 5 |
| M | 3, 1 | 2, 4 | 5 |

Customers 1 and 2 have identical raw measures but fall on either side of a bucket boundary. The customer ID gives tied rows a repeatable order. If the business requires equal raw values to receive equal scores, use value-based thresholds. Customer 3 placed three orders and spent only 30, so F and M land in different buckets. The scores still have **one row per customer**.

Read `raw_rfm` once and place the three window sorts side by side. The score table below still has the same five customers, shown by ID so you can compare their raw measures.

```sql
SELECT customer_id,
         NTILE(3) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
         NTILE(3) OVER (ORDER BY frequency ASC, customer_id ASC) AS f_score,
         NTILE(3) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
  FROM raw_rfm;
```

| customer_id | r_score | f_score | m_score |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 2 |
| 3 | 2 | 2 | 1 |
| 4 | 1 | 1 | 2 |
| 5 | 3 | 3 | 3 |

A common mistake starts with “lower R is better,” then sorts R ascending while still treating a higher bucket as better. Run these orders on the same `raw_rfm` input and the resulting scores differ. Read the check, then compare customers 4 and 5.

```sql
SELECT customer_id, recency_days,
       NTILE(3) OVER (ORDER BY recency_days ASC, customer_id ASC) AS wrong_score,
       NTILE(3) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score
FROM raw_rfm
ORDER BY customer_id;
```

| customer_id | recency_days | wrong_score | r_score |
| ---: | ---: | ---: | ---: |
| 1 | 3 | 2 | 1 |
| 2 | 3 | 2 | 2 |
| 3 | 2 | 1 | 2 |
| 4 | 32 | 3 | 1 |
| 5 | 1 | 1 | 3 |

Customer 5 (R = 1 day) drops from the correct score of 3 to 1. Customer 4 (R = 32 days) incorrectly gets 3. Put the longest absences first so bucket 1 represents lower recency scores.

With one customer, all three scores are 1. Two customers occupy buckets 1 and 2. Bucket 3 has no rows in either case. The first buckets get the extra rows, so `4 - NTILE(3)` with the opposite sort can give different results. For five distinct values, scoring directly from worst to best gives `1, 1, 2, 2, 3`. Scoring from best to worst and subtracting the bucket number from 4 gives `1, 2, 2, 3, 3` when read back from worst to best. Reversing the bucket labels puts an extra customer in score 3. Write the sort order to match the convention of the problem you are solving.

### CASE WHEN

The three scores let us compare each measure. The campaign team needs exactly one label per customer so no one is placed on two mailing lists. The marketing team wants `Champions` when both R and F are 3, `Loyal` when both are 2 or higher, `New` for R = 3 and F = 1, `At Risk` for R = 1 and F of at least 2, and `Lost` otherwise. This example uses that segmentation policy and still returns M to compare spend. Try customer 5 with R = 3 and F = 3. Both of the first two rules are true, so check `Champions` before `Loyal`. Switching the order gives the same customer the label `Loyal`.

Read the R score by row and the F score by column. Their intersection gives the one label the `CASE` expression should return.

![R is on the rows and F is on the columns. R = 3, F = 3 is Champions. R = 2, F = 3 is Loyal.](/images/lessons/sql-rfm-segment-matrix.svg)

Customer 5 lands at the bottom-right cell, `Champions`. The cell above has F of 3 but R of 2, so it is `Loyal`. M is still available to compare spend. This particular segmentation rule uses the R and F axes.

Run the two `CASE` orders on the row for customer 5. The wider rule first yields `Loyal`. The more specific rule first yields `Champions`. Compare the second label with the segmentation table below.

```sql runnable
WITH scored(customer_id, r_score, f_score) AS (
  VALUES (5, 3, 3)
)
SELECT customer_id,
       CASE WHEN r_score >= 2 AND f_score >= 2 THEN 'Loyal'
            WHEN r_score = 3 AND f_score = 3 THEN 'Champions'
            ELSE 'Other'
       END AS broad_rule_first,
       CASE WHEN r_score = 3 AND f_score = 3 THEN 'Champions'
            WHEN r_score >= 2 AND f_score >= 2 THEN 'Loyal'
            ELSE 'Other'
       END AS specific_rule_first
FROM scored;
```

| customer_id | broad_rule_first | specific_rule_first |
| ---: | --- | --- |
| 5 | Loyal | Champions |

Apply the specific rule first for all five customers to obtain the segment table below.

| customer_id | r_score | f_score | m_score | segment |
| ---: | ---: | ---: | ---: | --- |
| 1 | 1 | 1 | 1 | Lost |
| 2 | 2 | 2 | 2 | Loyal |
| 3 | 2 | 2 | 1 | Loyal |
| 4 | 1 | 1 | 2 | Lost |
| 5 | 3 | 3 | 3 | Champions |

The result has **one row per eligible customer**, with scores and exactly one label. Marketing can choose a retention offer for `Champions` and a reactivation offer for `At Risk`. When tracking segment changes across periods, use the same order-eligibility rule and window length, then join the snapshots by `customer_id`. A customer’s relative score can move when other customers change their purchasing behavior. If the label should change only when a customer crosses a business threshold, reuse the same fixed thresholds across both periods.

## Put the steps together in PostgreSQL

Assemble the queries we wrote as four CTEs, with each one available to the step that consumes it. `eligible_orders` and `cutoff` put the same period behind every result. `raw_rfm` changes the grain from orders to customers. The last two steps keep the same five customers and add the three scores and a label. The full query uses PostgreSQL 16. The lesson runner uses an allowlist of window functions, so the blocks with `NTILE` are shown for inspection.

```sql
WITH orders(order_id, customer_id, order_day, status, total) AS (
  VALUES (101, 1, DATE '2026-06-14', 'completed', 20),
         (102, 1, DATE '2026-06-28', 'completed', 40),
         (103, 1, DATE '2026-07-03', 'cancelled', 900),
         (104, 2, DATE '2026-06-15', 'completed', 25),
         (105, 2, DATE '2026-06-28', 'completed', 35),
         (106, 3, DATE '2026-05-01', 'completed', 10),
         (107, 3, DATE '2026-06-01', 'completed', 10),
         (108, 3, DATE '2026-06-29', 'completed', 10),
         (109, 4, DATE '2026-05-30', 'completed', 90),
         (110, 5, DATE '2026-04-04', 'completed', 10),
         (111, 5, DATE '2026-06-18', 'completed', 20),
         (112, 5, DATE '2026-06-30', 'completed', 70),
         (113, 6, DATE '2026-06-25', 'cancelled', 200)
), eligible_orders AS (
  SELECT order_id, customer_id, order_day, total
  FROM orders
  WHERE status = 'completed' AND customer_id IS NOT NULL
), cutoff AS (
  SELECT MAX(order_day) AS latest_eligible_day,
         MAX(order_day) + 1 AS as_of_date
  FROM eligible_orders
), raw_rfm AS (
  SELECT o.customer_id, MAX(o.order_day) AS last_order_day,
         c.as_of_date - MAX(o.order_day) AS recency_days,
         COUNT(*) AS frequency, SUM(o.total) AS monetary
  FROM eligible_orders o
  CROSS JOIN cutoff c
  GROUP BY o.customer_id, c.as_of_date
), scored AS (
  SELECT customer_id,
         NTILE(3) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
         NTILE(3) OVER (ORDER BY frequency ASC, customer_id ASC) AS f_score,
         NTILE(3) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
  FROM raw_rfm
)
SELECT customer_id, r_score, f_score, m_score,
       CASE WHEN r_score = 3 AND f_score = 3 THEN 'Champions'
            WHEN r_score >= 2 AND f_score >= 2 THEN 'Loyal'
            WHEN r_score = 3 AND f_score = 1 THEN 'New'
            WHEN r_score = 1 AND f_score >= 2 THEN 'At Risk'
            ELSE 'Lost'
       END AS segment
FROM scored
ORDER BY customer_id;
```

### Test a customer pool that cannot fill three buckets

In the full query, keep the completed-order test and add `AND customer_id IN (...)` inside `eligible_orders`. Run it for ID 6, ID 1, then IDs 1 and 5. Inspect the dynamic date in `cutoff` and count the result rows before interpreting any score. The dash in the first run marks the absence of a scored row.

| eligible_customer_ids | as_of_date | returned_customer | recency_days | frequency | monetary | r_score | f_score | m_score |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 only | NULL | — | — | — | — | — | — | — |
| 1 only | 2026-06-29 | 1 | 1 | 2 | 60 | 1 | 1 | 1 |
| 1, 5 | 2026-07-01 | 1 | 3 | 2 | 60 | 1 | 1 | 1 |
| 1, 5 | 2026-07-01 | 5 | 1 | 3 | 100 | 2 | 2 | 2 |

Customer 6 has only a cancelled order. The cutoff contains one row with a `NULL` date and `raw_rfm` is empty. Keeping only customer 1 moves the cutoff to June 29 because the latest purchase in the **scored population** is June 28. With two customers, 2 is the highest bucket populated. If the campaign supplies July 1 externally, the same two orders for customer 1 still give `recency_days = 3`. Choose whether to restrict customers before computing the cutoff or to filter the finished scores, depending on the question.

## When a campaign needs fixed thresholds

Relative scores compare customers within a period. A different Chalkline Store campaign asks an absolute question. On July 1, 2026, who has placed at least two orders, spent at least 100 after refunds, and gone more than 30 days without ordering? The smaller dataset below gives A and C identical F and M values, so R alone decides who qualifies. The `amount` column holds each order's value after refunds.

Start at July 1 in the figure, then trace back to the most recent purchase for A and C. Compare those two distances with the 30-day rule before reading the SQL.

![R uses July 1 as the as-of date. A and C have equal frequency and spend, but C last purchased 60 days earlier.](/images/lessons/sql-advanced-rfm.svg)

A is 3 days away from the cutoff and C is 60 days away. Only C crosses the 30-day threshold. Averaging days since every order would make A appear less recent even after a June 28 purchase. Use the latest eligible date before the cutoff. If the source is item lines, first produce one row per order so F counts orders. This campaign requires at least two orders, spend of at least 100, and R above 30 days. Pick the qualifying customer before reading the query.

### GROUP BY and CASE

```sql
WITH orders(customer_id, order_id, order_day, amount) AS (
  VALUES ('A', 101, DATE '2026-05-20', 40), ('A', 102, DATE '2026-06-28', 60),
         ('B', 103, DATE '2026-06-30', 25), ('C', 104, DATE '2026-05-01', 90),
         ('C', 105, DATE '2026-05-02', 10)
), measures AS (
  SELECT customer_id, DATE '2026-07-01' - MAX(order_day) AS recency_days,
         COUNT(*) AS frequency, SUM(amount) AS monetary
  FROM orders WHERE order_day < DATE '2026-07-01' GROUP BY customer_id
)
SELECT *, CASE WHEN recency_days > 30 AND frequency >= 2 AND monetary >= 100
               THEN 'win_back' ELSE 'other' END AS segment
FROM measures ORDER BY customer_id;
```

| customer_id | recency_days | frequency | monetary | segment |
| --- | ---: | ---: | ---: | --- |
| A | 3 | 2 | 100 | other |
| B | 1 | 1 | 25 | other |
| C | 60 | 2 | 100 | win_back |

Only C gets `win_back`. This campaign uses **fixed thresholds**. Spend of 100 means the same thing whether the group has three customers or three thousand. When the goal is to compare customers within a period, we can turn the same raw measures into relative scores. The earlier sections of this lesson did exactly that, going from orders to scores before assigning a label.

## Practice

### Try one small change first

Starting from the Raw RFM table, suppose customer 3 completes one more order on June 29 worth USD 85. Does the as-of date change? Recompute that customer's three measures, then form the three lists of buckets again. Finally, check who still belongs to `Champions` and why. You can try each step separately before assembling one query.

1. **Grain hint.** Add exactly one row at the order grain. There are still five customers to divide into buckets.
2. **Calculation hint.** Compare the new order date with June 30 in the cutoff table. Then update customer 3's F and M, and sort the customers separately by each measure.
3. **SQL hint.** To check which metric moves customer 3 or 5 to a different bucket, select from `scored` and sort by the measure you are checking. Read the `CASE` from top to bottom once you have the new scores.

### Solve independently on Chalkline Store data

In the **Practice** tab for this lesson, assign scores using fixed thresholds for orders completed in the 2024 order-date window. Use the same filtering and aggregation sequence to get raw measures, then assign scores with `CASE`. If the additional problems are available in the Interview library, search for **RFM scoring** (`sp-cohort-02`) and **RFM segment labels** (`sp-cohort-05`) to write a version with `NTILE(3)`. **Raw R, F, M metrics** (`sp-rfm-01`) includes orders on the as-of date and gives R = 0 in that case. **RFM with fixed thresholds** (`sp-cohort-06`) keeps customers who have never purchased. **Revenue share by RFM segment** (`sp-cohort-07`) and **RFM segment migration between two snapshots** (`sp-cohort-08`) extend the output to segments and to per-customer changes across snapshots. Read each problem's rules before choosing its cutoff and output grain.

[PostgreSQL 16 window functions](https://www.postgresql.org/docs/16/functions-window.html) · [PostgreSQL 16 CASE expressions](https://www.postgresql.org/docs/16/functions-conditional.html)
