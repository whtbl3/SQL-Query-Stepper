---
schema_version: 1
title: "Split an event stream into sessions"
description: "The product team wants to know how long one visit lasts"
---

# Split an event stream into sessions

## One user can open the app several times a day

The product team wants to know how long one visit lasts. The log has one row per click, with user ID, event ID and time. Clicks five minutes apart may belong to the same session. The team defines a gap of **at least 30 minutes** as a new session, independently for each user. The output has one row per (user_id, session_no), with start, end and event count.

Follow A’s three rows in the diagram. The gap from 09:05 to 09:35 is exactly the cutoff, so 09:35 starts a new session. The code uses a hypothetical event log.

![Each user has a first row. A’s 30-minute gap reaches the threshold, so 09:35 starts session 2.](/images/lessons/sql-advanced-sessions.svg)

A’s three rows form two sessions. The first runs from 09:00 to 09:05 with two events. Session 2 contains only 09:35 and has zero observed duration. B has a separate session. Before reading the SQL, mark each new session with 1 and the other rows with 0. A’s flags, 1, 0, 1, produce running totals 1, 1, 2.

## LAG and SUM OVER

### Find the previous event and accumulate the session flags

In prev, write `LAG` so that A’s 09:00 and B’s 09:10 both have null prior_at. Use event_id after time for deterministic order when two events tie. Read prev first. Then numbered turns gaps into flags and sums them in order. The final `SELECT` changes one row per event into one row per session.

Before grouping, read one row per event. The IDs let us trace each result back to the input. The flag answers whether the row starts a session, and the counter tells us which session contains it. Different users can have the same session number because each partition starts its own count.

| user_id | event_id | event_at | prior_at | starts_session | session_no |
| --- | ---: | --- | --- | ---: | ---: |
| A | 1 | 09:00 | NULL | 1 | 1 |
| A | 2 | 09:05 | 09:00 | 0 | 1 |
| A | 3 | 09:35 | 09:05 | 1 | 2 |
| B | 4 | 09:10 | NULL | 1 | 1 |

```sql
WITH events(user_id, event_id, event_at) AS (
  VALUES ('A', 1, TIME '09:00'), ('A', 2, TIME '09:05'),
         ('A', 3, TIME '09:35'), ('B', 4, TIME '09:10')
), prev AS (
  SELECT *, LAG(event_at) OVER (
    PARTITION BY user_id ORDER BY event_at, event_id
  ) AS prior_at
  FROM events
), flagged AS (
  SELECT *, CASE WHEN prior_at IS NULL
                   OR event_at - prior_at >= INTERVAL '30 minutes'
                 THEN 1 ELSE 0 END AS starts_session
  FROM prev
), numbered AS (
  SELECT *, SUM(starts_session) OVER (
    PARTITION BY user_id ORDER BY event_at, event_id
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS session_no
  FROM flagged
)
SELECT user_id, session_no, MIN(event_at) AS started_at,
       MAX(event_at) AS ended_at, COUNT(*) AS events
FROM numbered GROUP BY user_id, session_no ORDER BY user_id, session_no;
```

| user_id | session_no | started_at | ended_at | events |
| --- | ---: | --- | --- | ---: |
| A | 1 | 09:00 | 09:05 | 2 |
| A | 2 | 09:35 | 09:35 | 1 |
| B | 1 | 09:10 | 09:10 | 1 |

### Why the frame is written explicitly with ROWS

When a window has `ORDER BY` but no frame, PostgreSQL uses the default `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. `RANGE` works on the sort value, so every **peer** row (one with the same `ORDER BY` value as the current row) is inside the frame. `ROWS` stops exactly at the current row. The small example below has two events at 09:00 and counts the events up to each row.

```sql
WITH events(user_id, event_id, event_at) AS (
  VALUES ('A', 1, TIME '09:00'), ('A', 2, TIME '09:00'),
         ('A', 3, TIME '09:05')
)
SELECT user_id, event_id, event_at,
       COUNT(*) OVER (
         PARTITION BY user_id ORDER BY event_at
       ) AS default_frame,
       COUNT(*) OVER (
         PARTITION BY user_id ORDER BY event_at, event_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS rows_frame
FROM events
ORDER BY user_id, event_id;
```

| user_id | event_id | event_at | default_frame | rows_frame |
| --- | ---: | --- | ---: | ---: |
| A | 1 | 09:00 | 2 | 1 |
| A | 2 | 09:00 | 2 | 2 |
| A | 3 | 09:05 | 3 | 3 |

The default column gives both 09:00 rows the value 2, because ordering only by `event_at` makes them peers. The `ROWS` column also orders by `event_id`, so it counts 1 and then 2. In the session query, `ORDER BY event_at, event_id` is unique, so there are no peers and both frames give the same `session_no`. Writing `ROWS` states the intent "add up to exactly this row" instead of relying on the order happening to be unique. For the session flag alone, a later row at the same time always has a gap of 0 and flag 0, so `RANGE` still gives the same session numbers. Another running total on the same order, such as the event count above, changes at once.

The final result has one row per user and session. The span between the first and last events measures **observed duration**. A one-event session does not tell us the user left immediately. If a report starts at 09:30, preserve the 09:05 event before applying `LAG` when membership should reflect the entire stream. Had the last earlier event been at 09:10, the gap to 09:35 would be 25 minutes and the session would continue. If you filter `event_at >= TIME '09:30'` before `LAG` instead, 09:35 becomes the first row, gets a `NULL` prior_at and wrongly starts a new session.

Using > 30 minutes produces a single 35-minute session for A. The discrepancy starts at 09:35. Omitting PARTITION BY in `LAG` instead makes B use an event from A as its predecessor. When run, B gets A's 09:05, five minutes earlier, so it no longer has a session-start flag. The error spreads to A as well: 09:35 gets B's 09:10 as its predecessor, 25 minutes earlier, so A loses session 2.

Use a timestamp with the date in real data because sessions can span midnight. The sample uses time to keep one day readable. The `time` type knows no date: `TIME '00:10' - TIME '23:50'` returns `-23:40:00`, not 20 minutes. With `timestamptz`, `TIMESTAMPTZ '2026-05-02 00:10+07' - TIMESTAMPTZ '2026-05-01 23:50+07'` returns `00:20:00`. The difference of two `timestamptz` values is an absolute duration that does not depend on the session's TimeZone setting or daylight saving time. You only need to choose a time zone when you assign a session to a reporting day, for example `(started_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date`.
