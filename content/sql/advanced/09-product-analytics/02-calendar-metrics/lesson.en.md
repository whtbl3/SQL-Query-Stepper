---
schema_version: 1
title: "Calendar Spine and Time Series Metrics"
description: "Build a reporting calendar, compare revenue across periods, and count DAU, WAU, and MAU in rolling windows."
---

# Calendar Spine and Time Series Metrics

## A day without activity still belongs in the report

Operations needs the daily active user count and the distinct people active in the three calendar days ending on that date. Input is one row per event. A has two events on day 1 and returns on day 3. B has one event on day 3. Day 2 has no events. The report still needs all three dates with daily counts 1, 0, and 2.

![Day 2 comes from the reporting calendar. A’s two events on day 1 contribute one active person.](/images/lessons/sql-advanced-calendar-metrics.svg)

At day 3, list the people present across all three dates before counting. The set is {A, B}, so the window count is 2. Adding DAUs gives 3 and counts A twice. The same principle applies to 7- or 30-day counts. Agree whether the metric uses a calendar period or a trailing window because their start dates may differ. For example, an ISO calendar week starts on Monday and comes from `date_trunc('week', day)`. May 4, 2026 is a Monday, so its calendar week holds only one day so far, while the trailing 7-day window ending May 4 already covers April 28 through May 4.

## LEFT JOIN and COUNT DISTINCT

### Start from the calendar and choose users in range

Put three dates in calendar and read that input on its own. The `day` column has type `date`, and `date - integer` returns a `date`, so `c.day - 2` is two days before the report date. Each report date matches activity throughout the window. `BETWEEN c.day - 2 AND c.day` includes both ends, so the window for May 3 holds exactly three days: May 1, 2, and 3. Use a filtered `COUNT DISTINCT` for the same-day portion. Predict the values for day 2 before running.

The events are hypothetical. Read the daily set and the window set separately. The ∅ symbol marks a day without an eligible user. May 2 still matches A through the three-day window, but that row fails the daily filter. The final result must have exactly one row per calendar day.

| day | users_on_day | users_in_window |
| --- | --- | --- |
| 2026-05-01 | A | A |
| 2026-05-02 | ∅ | A |
| 2026-05-03 | A, B | A, B |

```sql
WITH calendar(day) AS (
  VALUES (DATE '2026-05-01'), (DATE '2026-05-02'), (DATE '2026-05-03')
), events(event_day, user_id) AS (
  VALUES (DATE '2026-05-01', 'A'), (DATE '2026-05-01', 'A'),
         (DATE '2026-05-03', 'A'), (DATE '2026-05-03', 'B')
)
SELECT c.day, COUNT(DISTINCT e.user_id)
         FILTER (WHERE e.event_day = c.day) AS dau,
       COUNT(DISTINCT e.user_id) AS active_3d
FROM calendar c LEFT JOIN events e
  ON e.event_day BETWEEN c.day - 2 AND c.day
GROUP BY c.day ORDER BY c.day;
```

| day | dau | active_3d |
| --- | ---: | ---: |
| 2026-05-01 | 1 | 1 |
| 2026-05-02 | 0 | 1 |
| 2026-05-03 | 2 | 2 |

Read May 2 first. It distinguishes no activity today from no activity in the three-day window. Adding daily counts over these three days gives 3, even though only A and B are distinct users in the window.

Someone who has just learned aggregate windows will often try `COUNT(DISTINCT user_id) OVER (ORDER BY event_day ROWS 2 PRECEDING)`. PostgreSQL 16 rejects it with `DISTINCT is not implemented for window functions`. A frame also counts rows, not days. That is why the query above joins each calendar day to every event inside its window. `GROUP BY c.day` then collects the matched rows, and `COUNT(DISTINCT)` recounts the set of people for each window.

Day 2 has DAU 0 and active_3d 1 because A appears in the trailing period. Moving the same-day condition from `FILTER` to `WHERE` removes zero-event days and narrows the window measure. With timestamptz input, derive the reporting-zone date before grouping, for example (event_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date. If you compare the timestamps directly, write a half-open range such as `e.event_at AT TIME ZONE 'Asia/Ho_Chi_Minh' >= c.day - 2 AND e.event_at AT TIME ZONE 'Asia/Ho_Chi_Minh' < c.day + 1`. With `BETWEEN c.day - 2 AND c.day`, the upper bound `c.day` means 00:00 on the last day, so an event at 15:30 on May 3 is missed. For a store report, start from the needed store/date combinations.

Add May 6 to the calendar without adding events. Predict both counts. Write down the two window bounds and check whether A or B has an event in that range. The window for May 6 runs from May 4 to May 6 and holds no events, so the new row is `2026-05-06 | 0 | 0`. `LEFT JOIN` still keeps that day with one row whose `e.user_id` is `NULL`. `COUNT` ignores `NULL`, so it returns 0, not `NULL`. If May 6 disappears, check whether you put a right-side date test in `WHERE` rather than in the aggregate’s `FILTER`.

## SUM, AVG, and LAG

### Fill missing dates before comparing periods

Now report revenue instead of active users. Day 1 has two transactions, 6 and 4. Day 3 has one transaction of 20. A calendar from day 1 to day 4 supplies four rows to the window calculations: 10, 0, 20, and 0. These figures describe recorded revenue in a fully loaded period. If ingestion is incomplete, flag the missing observation before treating it as zero.

The running total adds from the start through each report date. The moving average covers the latest three calendar days, so the calendar needs to exist before a three-row frame can mean three days. On the same completed series, `LAG` finds the preceding calendar day.

```sql
WITH calendar AS (
  SELECT DATE '2026-05-01' + n AS day
  FROM generate_series(0, 3) AS s(n)
), sales(day, amount) AS (
  VALUES (DATE '2026-05-01', 6), (DATE '2026-05-01', 4), (DATE '2026-05-03', 20)
), daily AS (
  SELECT c.day, COALESCE(SUM(s.amount), 0) AS revenue
  FROM calendar c LEFT JOIN sales s ON s.day = c.day
  GROUP BY c.day
)
SELECT day, revenue,
       SUM(revenue) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING) AS running_total,
       ROUND(AVG(revenue) OVER (
         ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg,
       revenue - LAG(revenue) OVER (ORDER BY day) AS day_change
FROM daily
ORDER BY day;
```

| day | revenue | running_total | moving_avg | day_change |
| --- | ---: | ---: | ---: | ---: |
| 2026-05-01 | 10 | 10 | 10.00 | NULL |
| 2026-05-02 | 0 | 10 | 5.00 | −10 |
| 2026-05-03 | 20 | 30 | 10.00 | 20 |
| 2026-05-04 | 0 | 30 | 6.67 | −20 |

Day 3 is up 20 from day 2. Without the calendar, `LAG` would pick day 1 and report an increase of 10. The day 4 average is (0 + 20 + 0) / 3 because day 1 has left the frame. The first two averages use the days available in the report range. If you drop the calendar and keep only the May 1 and May 3 rows, `RANGE BETWEEN INTERVAL '2 days' PRECEDING AND CURRENT ROW` still measures distance in calendar days, so the day 3 total is still 30. But days 2 and 4 have no rows, and `AVG` on day 3 divides by the two rows present and returns 15.00 instead of 10.00. A `RANGE` frame does not accept `DISTINCT` either, so it cannot replace the calendar. For month-over-month comparisons, build one row per month before applying the same technique. To calculate percentage change, use `NULLIF(previous_revenue, 0)` so a zero baseline produces a missing percentage.

## DAU, WAU, MAU, and Stickiness

### Recount the user set as the window moves

The product team uses rolling 7- and 30-day windows, including the report date. A is active twice on May 29, B is active on May 28, and C is active on April 30. Track C when the report moves from May 29 to May 30. May 30 still appears even though no new events arrive.

Read the two MAU columns by report date. A check marks an event day that contributes to that window. The figure omits uneventful dates between these four anchors.

![When the report advances from May 29 to May 30, C on April 30 drops out of the 30-day window. A’s two events still count as one person.](/images/lessons/sql-active-calendar-window.svg)

C is inside the 30-day window on May 29 and outside both the seven-day and same-day windows. On May 30, C leaves MAU as well. A and B remain within seven days, so WAU stays at 2. The query joins the longest window first, then narrows the input of each count with `FILTER`.

```sql
WITH calendar(day) AS (VALUES (DATE '2026-05-29'), (DATE '2026-05-30')),
events(day, user_id) AS (
  VALUES (DATE '2026-05-29', 'A'), (DATE '2026-05-29', 'A'),
         (DATE '2026-05-28', 'B'), (DATE '2026-04-30', 'C')
), active AS (
  SELECT c.day,
         COUNT(DISTINCT e.user_id) FILTER (WHERE e.day = c.day) AS dau,
         COUNT(DISTINCT e.user_id) FILTER (WHERE e.day >= c.day - 6) AS wau,
         COUNT(DISTINCT e.user_id) AS mau
  FROM calendar c LEFT JOIN events e ON e.day BETWEEN c.day - 29 AND c.day
  GROUP BY c.day
)
SELECT day, dau, wau, mau, ROUND(100.0 * dau / NULLIF(mau, 0), 2) AS stickiness_pct
FROM active
ORDER BY day;
```

| day | dau | wau | mau | stickiness_pct |
| --- | ---: | ---: | ---: | ---: |
| 2026-05-29 | 1 | 2 | 3 | 33.33 |
| 2026-05-30 | 0 | 2 | 2 | 0.00 |

On May 29, the 30-day window starts on April 30 and includes C. On May 30, the window starts on May 1, so C leaves the MAU set. A contributes one user to any window containing either of the two event rows. Here `DAU / MAU` gives the percentage of users active in the last 30 days who also participated on the report day. When MAU is zero, the denominator set is empty and the ratio is NULL. The factor `100.0` comes before the division so PostgreSQL computes in `numeric`. Writing `100 * dau / mau` keeps both sides integers, and May 29 shows only 33. The [Cohort Retention lesson](/#/lesson/sql-advanced-cohort-retention/learn) follows a fixed signup group to answer how long its members keep coming back.
