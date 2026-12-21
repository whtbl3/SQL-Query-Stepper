---
schema_version: 1
title: "Consecutive runs and gaps"
description: "Deduplicate activity days and use a stable key to group each run."
---

# Consecutive runs and gaps

One customer is active on days 1, 2, 4, and 5. The report needs two consecutive runs, because day 3 is empty. Day 2 has two events, but the report counts activity days. We will number the days in order and then trace one subtraction. Where its result changes value is where the next run starts.

## DISTINCT and ROW_NUMBER

### Keep one row per active day

The source has five events. Two occurred on January 2. The report counts active days, so `SELECT DISTINCT customer_id, active_date` folds both events into a single row. Four days remain, January 1, 2, 4, and 5. If the source is a `timestamptz` column such as `event_at`, convert it to the reporting-zone date before `DISTINCT`, for example `SELECT DISTINCT customer_id, (event_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS active_date`. `DISTINCT` on the timestamp itself keeps 08:00 and 20:00 on the same day as two rows, so the row number would again advance twice within one day. Now use `ROW_NUMBER()` to number the days for each customer.

From January 1 to January 2, the date advances one day and the row number advances from 1 to 2. Subtract the row number as a number of days. January 1 minus one day is December 31. January 2 minus two days is also December 31. The differences are equal because both quantities increased by one.

From January 2 to January 4, the date advances two days because January 3 is missing. The position only advances from 2 to 3, so the difference changes to January 1. Trace all four rows before deciding how to group them.

| customer_id | active_date | row_num | island_key |
| ---: | --- | ---: | --- |
| 1 | 2026-01-01 | 1 | 2025-12-31 |
| 1 | 2026-01-02 | 2 | 2025-12-31 |
| 1 | 2026-01-04 | 3 | 2026-01-01 |
| 1 | 2026-01-05 | 4 | 2026-01-01 |

![When date and row number each increase by one, their difference stays the same. The missing January 3 changes it at January 4.](/images/lessons/sql-advanced-45-gaps-islands.svg)

The first run shares the key December 31. The second shares January 1. These differences are *island keys*, used to identify the groups. December 31 appears as a key because the subtraction steps back across the year boundary, even though the customer had no activity that day. The key is only a shared label for the days of one run, not a day with activity. We never print it as a start date.

### Group by the key and return the original dates

`days` keeps one row per customer and day. `numbered` calculates the key we just worked out. `ROW_NUMBER()` returns `bigint`, and PostgreSQL only has a `date - integer` operator. Without `CAST(... AS integer)`, PostgreSQL 16 reports `operator does not exist: date - bigint`, so the row number must become an `integer` before the subtraction. Group by **both** customer and key so two customers with a December 31 key stay in separate groups. For each group, `MIN(active_date)` and `MAX(active_date)` return the original dates. `COUNT(*)` counts days because the first step removed duplicate events on a day.

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), numbered AS (
    SELECT customer_id, active_date,
           active_date - CAST(ROW_NUMBER() OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS integer) AS island_key
    FROM days
)
SELECT customer_id, MIN(active_date) AS start_date,
       MAX(active_date) AS end_date, COUNT(*) AS active_days
FROM numbered
GROUP BY customer_id, island_key
ORDER BY customer_id, start_date;
```

| customer_id | start_date | end_date | active_days |
| ---: | --- | --- | ---: |
| 1 | 2026-01-01 | 2026-01-02 | 2 |
| 1 | 2026-01-04 | 2026-01-05 | 2 |

### Two customers with the same key

Add customer 2, active only on January 1. That is customer 2's first day, so its row number is 1 and its key is also December 31, the same as customer 1's first run. Predict the result before running.

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05'), (2, DATE '2026-01-01')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), numbered AS (
    SELECT customer_id, active_date,
           active_date - CAST(ROW_NUMBER() OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS integer) AS island_key
    FROM days
)
SELECT customer_id, island_key, MIN(active_date) AS start_date,
       MAX(active_date) AS end_date, COUNT(*) AS active_days
FROM numbered
GROUP BY customer_id, island_key
ORDER BY customer_id, start_date;
```

| customer_id | island_key | start_date | end_date | active_days |
| ---: | --- | --- | --- | ---: |
| 1 | 2025-12-31 | 2026-01-01 | 2026-01-02 | 2 |
| 1 | 2026-01-01 | 2026-01-04 | 2026-01-05 | 2 |
| 2 | 2025-12-31 | 2026-01-01 | 2026-01-01 | 1 |

Customer 2 has a one-day run, so `start_date` equals `end_date`. Now remove `customer_id` from `GROUP BY` and from `SELECT`, keeping only the key.

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05'), (2, DATE '2026-01-01')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), numbered AS (
    SELECT customer_id, active_date,
           active_date - CAST(ROW_NUMBER() OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS integer) AS island_key
    FROM days
)
SELECT island_key, MIN(active_date) AS start_date,
       MAX(active_date) AS end_date, COUNT(*) AS active_days
FROM numbered
GROUP BY island_key
ORDER BY start_date;
```

| island_key | start_date | end_date | active_days |
| --- | --- | --- | ---: |
| 2025-12-31 | 2026-01-01 | 2026-01-02 | 3 |
| 2026-01-01 | 2026-01-04 | 2026-01-05 | 2 |

Customer 2's January 1 has merged into customer 1's first run. A two-day run now reports 3 active days, and customer 2's one-day run has disappeared. `PARTITION BY customer_id` only restarts the row number for each customer. Keys from two customers can still match, so `GROUP BY` must include the customer ID.

### A repeated day can join two runs by mistake

Remove `DISTINCT` and the two January 2 rows receive consecutive positions. The date stays still while the row number advances. Recalculate the keys to see how far the error reaches.

| active_date | row_num | island_key |
| --- | ---: | --- |
| 2026-01-01 | 1 | 2025-12-31 |
| 2026-01-02 | 2 | 2025-12-31 |
| 2026-01-02 | 3 | 2025-12-30 |
| 2026-01-04 | 4 | 2025-12-31 |
| 2026-01-05 | 5 | 2025-12-31 |

January 1 and January 4 now share the December 31 key. Grouping would put them together even though January 3 is missing. The second January 2 row forms a separate group with the December 30 key. Start with one row per customer and day before assigning positions.

### When the store's calendar defines consecutive days

For a store closed over the weekend, Friday January 10 and Monday January 13 can be consecutive workdays even though they are three calendar days apart. If the report needs workday streaks, join to a calendar to get consecutive workday positions such as 8 and 9, then subtract the row number from that position. If a run should break at a gap threshold, use `LAG` to compare each day with the same customer's previous active day. A gap larger than 1 day starts a new run and gets flag 1. The running total of the flags numbers the runs. Run it on customer 1's data:

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), prev AS (
    SELECT customer_id, active_date,
           LAG(active_date) OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS prev_date
    FROM days
), flagged AS (
    SELECT *, CASE WHEN prev_date IS NULL OR active_date - prev_date > 1
                   THEN 1 ELSE 0 END AS starts_run
    FROM prev
)
SELECT customer_id, active_date, prev_date, starts_run,
       SUM(starts_run) OVER (
           PARTITION BY customer_id ORDER BY active_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS run_no
FROM flagged
ORDER BY customer_id, active_date;
```

| customer_id | active_date | prev_date | starts_run | run_no |
| ---: | --- | --- | ---: | ---: |
| 1 | 2026-01-01 | NULL | 1 | 1 |
| 1 | 2026-01-02 | 2026-01-01 | 0 | 1 |
| 1 | 2026-01-04 | 2026-01-02 | 1 | 2 |
| 1 | 2026-01-05 | 2026-01-04 | 0 | 2 |

The first row has no earlier day, so `prev_date` is `NULL` and it starts run 1. January 4 is two days after January 2, so it starts run 2. Grouping by `customer_id, run_no` gives back the same two runs of 2 days as the key method. The advantage of `LAG` is that the threshold lives in one condition. Change `> 1` to `> 2` and a gap of exactly 2 days no longer breaks the streak, so all four days belong to run 1. The [Sessionization lesson](/#/lesson/sql-advanced-sessions/learn) uses the same pattern with a 30-minute gap between events.

## Remember

The SQL pattern follows the definition of consecutive. Test repeated days, a single-day run, a gap exactly at the threshold, and several customers; a formula that looks right on a clean sequence does not prove the result is correct on real data.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/queries.html)

## Group order days into streaks

Open Practice and read the rows for two customers. Before using a window, count rows at customer–day grain after deduplication. Take a day immediately after a gap and compare its day-minus-position value to the previous row’s. The final result has one row per customer and streak, even when a customer has several streaks.

Once the query works, check a customer with just one day. That streak starts and ends on the same day. For [Stretches of days out of stock](/#/practice/interviews/cl-stockout-stretches), first choose the latest import per day. A missing snapshot leaves the day unknown and breaks the streak.
