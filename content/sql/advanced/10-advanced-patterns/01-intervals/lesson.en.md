---
schema_version: 1
title: "Intersect and merge time intervals"
description: "Monitoring records one row per incident with a server, start and end"
---

# Intersect and merge time intervals

## Measure how long a service was actually down

Monitoring records one row per incident with a server, start and end. On one server the intervals are [1, 10), [2, 3), and [9, 12). The half-open convention includes a and excludes b. Operations needs one row per continuous outage. All three rows form [1, 12), length 11, because 9 is still within the first incident.

![[2,3) is contained within [1,10). At the row starting at 9, the farthest previous right edge is 10.](/images/lessons/sql-advanced-intervals.svg)

## MAX OVER and SUM OVER

### Track the farthest edge before opening a new group

Write `LAG`(end_at) beside each row first. At start 9 it returns 3, which incorrectly splits the outage. `MAX` over all earlier rows gives 10. If the rule merges touching intervals, a new group starts when start_at > prior_end. Use >= to keep intervals separate when they share only an endpoint.

```sql
WITH incidents(id, start_at, end_at) AS (
  VALUES (1, 1, 10), (2, 2, 3), (3, 9, 12)
), edges AS (
  SELECT *, MAX(end_at) OVER (
    ORDER BY start_at, id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
  ) AS prior_end FROM incidents
), marked AS (
  SELECT *, SUM(CASE WHEN prior_end IS NULL OR start_at > prior_end
                     THEN 1 ELSE 0 END)
      OVER (ORDER BY start_at, id ROWS UNBOUNDED PRECEDING) AS grp
  FROM edges
)
SELECT MIN(start_at) AS started_at, MAX(end_at) AS ended_at,
       MAX(end_at) - MIN(start_at) AS duration
FROM marked GROUP BY grp ORDER BY started_at;
```

To detect overlapping bookings, use a.start < b.end and b.start < a.end. Intervals [1,3) and [3,5) only touch and have no intersection. Intersection length equals GREATEST(0, LEAST(a.end, b.end) - GREATEST(a.start, b.start)). For concurrent viewers, add one at a start and subtract one at an end. Combine deltas at equal times before accumulating them so a simultaneous departure and arrival do not create a false peak.

## LEAD and time-weighted averages

### Clip each price level to the reporting window

The exchange wants average price in effect from 09:00 to 10:00. The 08:55 quote is 10. Updates at 09:15 and 09:45 move it to 14 and then to 8. In minutes from 09:00, the quote rows occur at -5, 15 and 45. Each quote stays valid until the next. Clip first: 15 minutes at 10, 30 at 14, and 15 at 8. The time-weighted result is (150 + 420 + 120) / 60 = 11.5.

Use LEAD for the end, then GREATEST with the window start and LEAST with the end. Inspect the three durations before multiplying by price. Filtering out pre-09:00 quotes at source drops the price in effect at the opening. If a segment truly has no known quote, report the missing coverage or suppress the metric rather than silently dividing by 60.

```sql
WITH quotes(t, price) AS (VALUES (-5, 10), (15, 14), (45, 8)),
ranges AS (
  SELECT *, GREATEST(0, LEAST(60, LEAD(t, 1, 60) OVER (ORDER BY t))
                       - GREATEST(0, t)) AS minutes
  FROM quotes
)
SELECT SUM(minutes) AS covered_minutes,
       SUM(minutes * price)::numeric / NULLIF(SUM(minutes), 0) AS twap
FROM ranges;
```

## Merge loading-bay reservations

In Practice, start with one row per reservation and sort the rows within each store. Add the greatest right endpoint already seen before each reservation. One interval sits inside another, so keep a running maximum across earlier rows. Mark the start of each group, take a running sum, and check those group IDs before computing the durations.

For an independent check, change the policy so that touching endpoints start a separate group. The starter data contains one such boundary. If your Interview library includes sp-intervals-03, compare inclusive calendar days in its merge rules with the half-open hours in this exercise.

<!-- dc:exercise id="sql-advanced-intervals-ex1" -->
