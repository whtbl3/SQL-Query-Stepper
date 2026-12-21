---
schema_version: 1
title: "Signup cohort retention"
description: "Fix the signup cohorts, compute activity offsets, and measure how many users return across years"
---

# Signup cohort retention

## Cohort membership

### Keep the original group fixed while measuring returns

Chalkline Store wants to know whether people who signed up at the end of the year returned after the holiday. There are orders and visits from both old and new users in January. Counting them as one group would hide whether December signups came back. Each user belongs to a single cohort. Assign them to the signup month once, then count how many people **in that same group** were active in each later month.

The signup month is `cohort_month`. The month when an event happens is `event_month`. January is **offset 1** for someone who signed up in December and **offset 0** for a January signup. Each report cell is one row per `(cohort_month, month_offset)`. The numerator counts distinct people active in that cell. The denominator remains the original signup count for the cohort, including people with no activity.

![The December cohort has denominator 3 at both offsets and goes from 1 to 2 active users. The January cohort has denominator 1, and its offset 1 is unobserved.](/images/lessons/sql-advanced-cohort-retention.svg)

### Choose the event that assigns group membership

A **signup cohort** takes the signup month from the user record. C signed up in December and has no events, so C still belongs to December. A **first activity cohort** asks when someone started using the product. If B's first qualifying activity was in January, this definition puts B in January and leaves C without a cohort. The business decides whether to use the first purchase, first play, or another event.

## Input

### 1. users — one row per signup

The example uses four signups and eight illustrative store events. The query defines both tables with `VALUES` so you can run the example in the Sandbox. They represent a small product report. The independent exercise later uses the Chalkline Store `orders` table.

| user_id | signup_date |
| --- | --- |
| A | 2025-12-04 |
| B | 2025-12-09 |
| C | 2025-12-20 |
| D | 2026-01-15 |

### 2. events — one row per event

One user can appear several times. A has two events in January. B has an event on December 1, earlier than the December 9 signup but in the same month. A visit like this might come from pre-signup activity associated with the same profile later.

| event_id | user_id | event_date |
| ---: | --- | --- |
| 1 | A | 2025-11-30 |
| 2 | B | 2025-12-01 |
| 3 | A | 2025-12-05 |
| 4 | B | 2026-01-02 |
| 5 | A | 2026-01-07 |
| 6 | D | 2026-01-14 |
| 7 | D | 2026-01-17 |
| 8 | A | 2026-01-21 |

## cohort_members and cohort_sizes

### 3. Fix the signup month before looking at events

Use `DATE_TRUNC('month', signup_date)::date` to get the first day of the signup month. PostgreSQL has no separate `DATE_TRUNC` for `date`. It converts the date to midnight in the session's TimeZone and returns `timestamptz`, for example `2025-12-01 00:00:00+00` when the session uses UTC. `::date` turns the value back into a date. Both conversions use the same zone, so for a `date` column the result is `2025-12-01` in every session. Carry the original signup date forward so the date filter can still use it. `cohort_members` remains one row per person.

| user_id | signup_date | cohort_month |
| --- | --- | --- |
| A | 2025-12-04 | 2025-12-01 |
| B | 2025-12-09 | 2025-12-01 |
| C | 2025-12-20 | 2025-12-01 |
| D | 2026-01-15 | 2026-01-01 |

### 4. Count the denominator before joining events

Use `COUNT(*)` on `cohort_members` and `GROUP BY cohort_month`. `cohort_sizes` has one row per signup month and will supply the denominator for every offset of that group. An `INNER JOIN` to `events` before counting drops C. Using `COUNT(DISTINCT user_id)` on the join can remove repeated A rows, but C is already gone.

| cohort_month | cohort_size |
| --- | ---: |
| 2025-12-01 | 3 |
| 2026-01-01 | 1 |

## user_events

### 5. Decide which events count toward retention

Set the business rule before computing offsets. This example uses **Rule A**: accept events from the **signup day** onward, so `e.event_date >= m.signup_date`. A different report may use **Rule B**: accept events from the **start of the signup month**, so `e.event_date >= m.cohort_month`. Cohort membership and the denominator are the same in both reports. The month 0 numerator can differ.

| event_id | Relative to signup day and month | Rule A | Rule B |
| ---: | --- | --- | --- |
| 1 | November 30, before A's signup month | Drop | Drop |
| 2 | December 1, before B's December 9 signup | Drop | Keep |
| 6 | January 14, before D's January 15 signup | Drop | Keep |
| 7 | January 17, after D's signup | Keep | Keep |

Join on the user and apply Rule A. `user_events` now has one row per eligible event. Find A in the table: events 5 and 8 are both still present. They contribute to the same person when we count active users.

| cohort_month | user_id | event_id | event_date | event_month |
| --- | --- | ---: | --- | --- |
| 2025-12-01 | A | 3 | 2025-12-05 | 2025-12-01 |
| 2025-12-01 | B | 4 | 2026-01-02 | 2026-01-01 |
| 2025-12-01 | A | 5 | 2026-01-07 | 2026-01-01 |
| 2026-01-01 | D | 7 | 2026-01-17 | 2026-01-01 |
| 2025-12-01 | A | 8 | 2026-01-21 | 2026-01-01 |

## month_offset

### 6. Measure the distance in months across years

January 2026 is one month after December 2025. Subtracting only the month numbers gives `1 - 12 = -11`. Each difference of one year contributes 12 months, so the formula gives `(2026 - 2025) * 12 + (1 - 12) = 1`. It also gives 12 from December to December the following year. The offset assigns the event to a report cell, and `offsets` still has one row per eligible event.

| cohort_month | user_id | event_id | event_month | month_offset |
| --- | --- | ---: | --- | ---: |
| 2025-12-01 | A | 3 | 2025-12-01 | 0 |
| 2025-12-01 | B | 4 | 2026-01-01 | 1 |
| 2025-12-01 | A | 5 | 2026-01-01 | 1 |
| 2026-01-01 | D | 7 | 2026-01-01 | 0 |
| 2025-12-01 | A | 8 | 2026-01-01 | 1 |

## COUNT(DISTINCT user_id)

### 7. Count active people in each cell

This is the change in grain from events to one row per active `(cohort_month, month_offset)`. The December cohort at offset 1 has three events but two users, A and B. `COUNT(DISTINCT user_id)` returns 2. D was active in January too, but D belongs to a different cell because D signed up in January.

| cohort_month | month_offset | active_users |
| --- | ---: | ---: |
| 2025-12-01 | 0 | 1 |
| 2025-12-01 | 1 | 2 |
| 2026-01-01 | 0 | 1 |

## Retention percentage

### 8. Divide by the fixed cohort size

Join `active_counts` to `cohort_sizes` on `cohort_month`. At offset 1 for December, divide the two active people by the three December signups. Use `100.0 * active_users / cohort_size` to divide with a decimal value, then round to one decimal place. PostgreSQL integer division makes `2 / 3` equal to 0, and multiplying that by 100 still gives 0. Month 0 can be below 100% in a signup cohort because signing up can be a different action from the event being measured.

| cohort_month | month_offset | active_users | cohort_size | retention_pct |
| --- | ---: | ---: | ---: | ---: |
| 2025-12-01 | 0 | 1 | 3 | 33.3 |
| 2025-12-01 | 1 | 2 | 3 | 66.7 |
| 2026-01-01 | 0 | 1 | 1 | 100.0 |

### Complete query

Run the whole query to check the result above. To inspect a step, keep the `WITH` clause and replace the final `SELECT`, for example with `SELECT * FROM user_events ORDER BY event_id`. Check `offsets` and then `active_counts`. Read each intermediate result at its own grain before inspecting the percentage.

```sql runnable
WITH users(user_id, signup_date) AS (
  VALUES ('A', DATE '2025-12-04'), ('B', DATE '2025-12-09'),
         ('C', DATE '2025-12-20'), ('D', DATE '2026-01-15')
), events(event_id, user_id, event_date) AS (
  VALUES (1, 'A', DATE '2025-11-30'), (2, 'B', DATE '2025-12-01'),
         (3, 'A', DATE '2025-12-05'), (4, 'B', DATE '2026-01-02'),
         (5, 'A', DATE '2026-01-07'), (6, 'D', DATE '2026-01-14'),
         (7, 'D', DATE '2026-01-17'), (8, 'A', DATE '2026-01-21')
), cohort_members AS (
  SELECT user_id, signup_date, DATE_TRUNC('month', signup_date)::date AS cohort_month
  FROM users
), cohort_sizes AS (
  SELECT cohort_month, COUNT(*) AS cohort_size
  FROM cohort_members GROUP BY cohort_month
), user_events AS (
  SELECT m.cohort_month, m.user_id, e.event_id, e.event_date,
         DATE_TRUNC('month', e.event_date)::date AS event_month
  FROM cohort_members AS m
  JOIN events AS e ON e.user_id = m.user_id AND e.event_date >= m.signup_date
), offsets AS (
  SELECT cohort_month, user_id, event_id, event_month,
         ((EXTRACT(YEAR FROM event_month) - EXTRACT(YEAR FROM cohort_month)) * 12
           + EXTRACT(MONTH FROM event_month) - EXTRACT(MONTH FROM cohort_month))::int
           AS month_offset
  FROM user_events
), active_counts AS (
  SELECT cohort_month, month_offset, COUNT(DISTINCT user_id) AS active_users
  FROM offsets GROUP BY cohort_month, month_offset
)
SELECT a.cohort_month, a.month_offset, a.active_users, s.cohort_size,
       ROUND(100.0 * a.active_users / s.cohort_size, 1) AS retention_pct
FROM active_counts AS a
JOIN cohort_sizes AS s ON s.cohort_month = a.cohort_month
ORDER BY a.cohort_month, a.month_offset;
```

### Change the event cutoff while keeping the denominator

To test Rule B, rerun the whole query with one change in the `user_events` join: replace `m.signup_date` with `m.cohort_month`. Before running it, identify the two events this admits. Then compare the three cells with activity.

| cohort_month | month_offset | active_under_a | active_under_b | cohort_size | pct_a | pct_b |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-12-01 | 0 | 1 | 2 | 3 | 33.3 | 66.7 |
| 2025-12-01 | 1 | 2 | 2 | 3 | 66.7 | 66.7 |
| 2026-01-01 | 0 | 1 | 1 | 1 | 100.0 | 100.0 |

In December, event 2 adds B as an active user at offset 0, taking the rate from 1/3 to 2/3. In January, event 6 also becomes eligible, but event 7 already counted D in that cell. The rate stays the same because `COUNT(DISTINCT user_id)` counts users. The signup-month problem in the Interview catalog follows Rule B and reports only cells with activity. Keep that problem’s cutoff, column types and output scope when you solve it.

## The observation cutoff and zero retention

The report above starts from `active_counts`, so it only shows cells with activity. At the end of January, the January cohort's offset 1 is unobserved because it represents February. If February closes with no event from D, offset 1 then measures 0%. Show an unobserved cell differently from a measured zero.

| cohort_month | month_offset | Through January | Through February, with no February events |
| --- | ---: | --- | --- |
| 2025-12-01 | 1 | 2/3 | 2/3 |
| 2025-12-01 | 2 | Unobserved | 0/3 |
| 2026-01-01 | 1 | Unobserved | 0/1 |

### Build the cells for closed months

Start from `cohort_sizes` and a calendar of closed months. Keep months from each signup month up to `through_month`. `LEFT JOIN` the counts on **both the cohort and the activity month**. For an observed cell without a count, `COALESCE(active_users, 0)` gives a zero numerator. Including future months and filling in every missing count makes the report assign false retention values to a new cohort. The division by `s.cohort_size` needs no `NULLIF`, because each `cohort_sizes` row comes from at least one signup, so the denominator is always 1 or more. In the next lesson the opening set can be empty, so the division there uses `NULLIF`.

The query below reuses the two calculated result tables. `active_counts` holds the activity month instead of the offset for a direct match to the calendar. The calendar includes March but the report closes in February.

```sql runnable
WITH cohort_sizes(cohort_month, cohort_size) AS (
  VALUES (DATE '2025-12-01', 3), (DATE '2026-01-01', 1)
), active_counts(cohort_month, event_month, active_users) AS (
  VALUES (DATE '2025-12-01', DATE '2025-12-01', 1),
         (DATE '2025-12-01', DATE '2026-01-01', 2),
         (DATE '2026-01-01', DATE '2026-01-01', 1)
), calendar(month_start) AS (
  VALUES (DATE '2025-12-01'), (DATE '2026-01-01'),
         (DATE '2026-02-01'), (DATE '2026-03-01')
), settings(through_month) AS (VALUES (DATE '2026-02-01'))
SELECT s.cohort_month, c.month_start, s.cohort_size,
       COALESCE(a.active_users, 0) AS active_users,
       ROUND(100.0 * COALESCE(a.active_users, 0) / s.cohort_size, 1) AS retention_pct
FROM cohort_sizes AS s
JOIN calendar AS c ON c.month_start >= s.cohort_month
CROSS JOIN settings AS k
LEFT JOIN active_counts AS a ON a.cohort_month = s.cohort_month AND a.event_month = c.month_start
WHERE c.month_start <= k.through_month
ORDER BY s.cohort_month, c.month_start;
```

| cohort_month | month_start | cohort_size | active_users | retention_pct |
| --- | --- | ---: | ---: | ---: |
| 2025-12-01 | 2025-12-01 | 3 | 1 | 33.3 |
| 2025-12-01 | 2026-01-01 | 3 | 2 | 66.7 |
| 2025-12-01 | 2026-02-01 | 3 | 0 | 0.0 |
| 2026-01-01 | 2026-01-01 | 1 | 1 | 100.0 |
| 2026-01-01 | 2026-02-01 | 1 | 0 | 0.0 |

The result has five rows. The December cohort has three cells at 33.3%, 66.7%, and 0%. The January cohort has two cells at 100% and 0%. Change `through_month` to `2026-01-01` and rerun. Both February rows should disappear because February is unobserved.

## Guided practice

### Change the event rule and predict which cell moves

Use the same signups and events. Which December cohort offset changes under Rule B? Before running the query, write down the numerator and denominator you expect for that cell.

1. Start with the inputs. Find the events that Rule A excludes even though they are in the signup month. Which event adds someone who has not yet counted, and which adds another event from someone already counted?
2. Keep the grain of `cohort_sizes`. Does relaxing the event filter change who signed up or their signup month?
3. Try it in SQL. Change only the condition in `user_events` so the event date is compared to the start of the signup month. Inspect `user_events` and then `active_counts` to distinguish filtering mistakes from counting mistakes.

## Independent practice

### Convert `ordered_at` to a UTC month

The examples above use `date` columns, so each day belongs to exactly one month. The Chalkline Store column `orders.ordered_at` has type `timestamptz`, an absolute point in time. The same instant can fall on two different days, or even in two different months, depending on the time zone used to read it. `DATE_TRUNC('month', ordered_at)` truncates in the TimeZone setting of the current session, so the result can change on another server or client. When a problem asks for UTC months, convert before truncating. `ordered_at AT TIME ZONE 'UTC'` returns a `timestamp` without a time zone, holding the UTC wall-clock time. `DATE_TRUNC('month', ...)` on that value followed by `::date` gives the first day of the month regardless of the session setting.

The query below reads two instants near a month boundary in UTC and in Tokyo time (UTC+9). Before running it, guess which order changes month.

```sql runnable
WITH orders(order_id, ordered_at) AS (
  VALUES (1, TIMESTAMPTZ '2025-11-30 18:00:00+00'),
         (2, TIMESTAMPTZ '2025-12-01 02:00:00+00')
)
SELECT order_id,
       ordered_at AT TIME ZONE 'UTC' AS utc_time,
       DATE_TRUNC('month', ordered_at AT TIME ZONE 'UTC')::date AS utc_month,
       ordered_at AT TIME ZONE 'Asia/Tokyo' AS tokyo_time,
       DATE_TRUNC('month', ordered_at AT TIME ZONE 'Asia/Tokyo')::date AS tokyo_month
FROM orders
ORDER BY order_id;
```

| order_id | utc_time | utc_month | tokyo_time | tokyo_month |
| ---: | --- | --- | --- | --- |
| 1 | 2025-11-30 18:00:00 | 2025-11-01 | 2025-12-01 03:00:00 | 2025-12-01 |
| 2 | 2025-12-01 02:00:00 | 2025-12-01 | 2025-12-01 11:00:00 | 2025-12-01 |

Order 1, at 18:00 on November 30 in UTC, is already 03:00 on December 1 in Tokyo, so its month moves from November to December. Order 2 is in December in both zones. In a cohort report, an order like order 1 can move a customer to another cohort and shift the offset of every later month. The exercise below uses UTC months, so use `DATE_TRUNC('month', ordered_at AT TIME ZONE 'UTC')::date` for both the cohort month and the activity month.

### Find cohorts by first completed order

This exercise changes both the cohort anchor and the activity being measured. On Chalkline Store, a customer joins a cohort with their first completed order tied to a customer ID, and they count as active in months with completed orders. Work out each cohort's denominator before joining it to the active counts.

<!-- dc:exercise id="sql-advanced-cohort-retention-ex1" -->

If the extended problem set is available in [SQL Interviews](/#/practice/interviews), find `sp-cohort-03` to practise signup retention under **Rule B** and `sp-cohort-01` for first-order month cohorts. Check which orders qualify and what type each output column expects before adapting this lesson's query.
