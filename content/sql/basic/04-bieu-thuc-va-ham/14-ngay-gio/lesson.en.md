---
schema_version: 1
title: Working with dates and times in SQL
description: 'Lesson 14: Taking the year and month, working out time spans and filtering orders by date.'
---

# Lesson 14. Working with dates and times in SQL

The manager needs to count orders by month and see how long each order waits to ship. Each row in `orders` represents one order with several timestamps. The count report returns one row per month, and the shipping wait report keeps one row per order. We will use the date and time types from Lesson 03 and `GROUP BY` from Lesson 11 to choose timestamps, group months, and calculate elapsed time.

## 1. Reading an order's time data

The `orders` table has these columns:

| Column | Meaning |
|---|---|
| `order_id` | The order's ID |
| `ordered_at` | When the order was created |
| `shipped_at` | When it was shipped |
| `delivered_at` | When it was delivered |

Some orders at Chalkline Store:

| order_id | ordered_at | status |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | completed |
| 3 | 2024-02-29 10:00:00+00 | completed |
| 4 | 2024-03-31 10:00:00+00 | shipped |
| 5 | 2024-04-01 10:00:00+00 | placed |

`+00` is an offset of zero hours from UTC. Chalkline’s SQL runner sets the session’s `TimeZone` to UTC. For a `TIMESTAMPTZ` column such as `ordered_at`, PostgreSQL uses the session time zone by default when `EXTRACT` reads calendar fields and when two-argument `DATE_TRUNC` finds the start of a period. The result tables below display timestamps in UTC. February 29 is valid in 2024 because it is a leap year.

## 2. EXTRACT — Taking the year, month, day or hour

To know **which month** an order was created in, use `EXTRACT`:

```sql runnable
SELECT
    order_id,
    ordered_at,
    EXTRACT(MONTH FROM ordered_at) AS order_month
FROM orders
WHERE order_id IN (1, 3, 4, 5)
ORDER BY order_id;
```

| order_id | ordered_at | order_month |
|---|---|---:|
| 1 | 2024-01-15 10:00:00+00 | 1 |
| 3 | 2024-02-29 10:00:00+00 | 2 |
| 4 | 2024-03-31 10:00:00+00 | 3 |
| 5 | 2024-04-01 10:00:00+00 | 4 |

`EXTRACT(MONTH FROM ordered_at)` takes **the month number** from the timestamp column. You can replace `MONTH` with other parts:

| Expression | Result |
|---|---|
| `EXTRACT(YEAR FROM ordered_at)` | The year |
| `EXTRACT(MONTH FROM ordered_at)` | The month |
| `EXTRACT(DAY FROM ordered_at)` | The day of the month |
| `EXTRACT(HOUR FROM ordered_at)` | The hour |

For example, to see both the year and the month:

```sql runnable
SELECT
    order_id,
    EXTRACT(YEAR FROM ordered_at) AS order_year,
    EXTRACT(MONTH FROM ordered_at) AS order_month
FROM orders
WHERE order_id IN (1, 3, 4, 5)
ORDER BY order_id;
```

| order_id | order_year | order_month |
|---|---:|---:|
| 1 | 2024 | 1 |
| 3 | 2024 | 2 |
| 4 | 2024 | 3 |
| 5 | 2024 | 4 |

## 3. DATE_TRUNC — Bringing a moment back to the start of its month

To group orders by month, we can bring every moment in a month back to **the same point at the start of the month** with `DATE_TRUNC`.

```sql runnable
SELECT
    order_id,
    ordered_at,
    DATE_TRUNC('month', ordered_at) AS month_start
FROM orders
WHERE order_id IN (1, 3, 4, 5)
ORDER BY order_id;
```

| order_id | ordered_at | month_start |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | 2024-01-01 00:00:00+00 |
| 3 | 2024-02-29 10:00:00+00 | 2024-02-01 00:00:00+00 |
| 4 | 2024-03-31 10:00:00+00 | 2024-03-01 00:00:00+00 |
| 5 | 2024-04-01 10:00:00+00 | 2024-04-01 00:00:00+00 |

`DATE_TRUNC('month', ordered_at)` brings the moment back to the start of its month. In the same way, `'day'` goes back to the start of the day and `'year'` to the start of the year.

To see how each way of reading the month affects the report, use orders 1, 2, and 17 from Chalkline Store. The first two orders are from January 2024. Order 17 is also from January, in 2025. Before grouping, compare the values the two calculations give each row.

| order_id | ordered_at (UTC) | EXTRACT(MONTH FROM ordered_at) | DATE_TRUNC('month', ordered_at) |
|---:|---|---:|---|
| 1 | 2024-01-15 10:00:00+00 | 1 | 2024-01-01 00:00:00+00 |
| 2 | 2024-01-15 10:00:00+00 | 1 | 2024-01-01 00:00:00+00 |
| 17 | 2025-01-31 23:59:00+00 | 1 | 2025-01-01 00:00:00+00 |

Grouping by month number gives all three rows the same key, `1`. `COUNT(*)` counts the three orders in that group.

```sql runnable
SELECT
    EXTRACT(MONTH FROM ordered_at) AS month_number,
    COUNT(*) AS order_count
FROM orders
WHERE order_id IN (1, 2, 17)
GROUP BY EXTRACT(MONTH FROM ordered_at)
ORDER BY month_number;
```

| month_number | order_count |
|---:|---:|
| 1 | 3 |

Grouping by the start of the month gives orders 1 and 2 the same key and order 17 a key of its own. Count the orders in each group before checking the result.

```sql runnable
SELECT
    DATE_TRUNC('month', ordered_at) AS month_start,
    COUNT(*) AS order_count
FROM orders
WHERE order_id IN (1, 2, 17)
GROUP BY DATE_TRUNC('month', ordered_at)
ORDER BY month_start;
```

| month_start | order_count |
|---|---:|
| 2024-01-01 00:00:00+00 | 2 |
| 2025-01-01 00:00:00+00 | 1 |

When you need one row per month in each year, group by the start of the month. Remove `WHERE` to count across the full table. If your report always uses UTC months even when the session time zone differs, specify the time zone with `DATE_TRUNC('month', ordered_at, 'UTC')`.

## 4. INTERVAL — Adding and subtracting spans of time

Suppose you want the moment **one day after** an order was created:

```sql runnable
SELECT
    order_id,
    ordered_at,
    ordered_at + INTERVAL '1 day' AS next_day
FROM orders
WHERE order_id IN (3, 4)
ORDER BY order_id;
```

| order_id | ordered_at | next_day |
|---|---|---|
| 3 | 2024-02-29 10:00:00+00 | 2024-03-01 10:00:00+00 |
| 4 | 2024-03-31 10:00:00+00 | 2024-04-01 10:00:00+00 |

`INTERVAL` is a type for a span of time. With `INTERVAL '1 day'`, order 3 goes from 10:00 on February 29 to 10:00 on March 1 because PostgreSQL advances by one calendar day across the leap day. You can also use `INTERVAL '7 days'`, `INTERVAL '2 hours'`, or `INTERVAL '1 month'` as needed.

In a session time zone that observes daylight saving time, a calendar day can be longer or shorter than 24 hours. In an `America/New_York` session, adding `INTERVAL '1 day'` to noon on March 9, 2024 gives noon on March 10. The clock has moved forward one hour, so adding `INTERVAL '24 hours'` gives 13:00 on March 10.

To go back one day, subtract instead of adding:

```sql
ordered_at - INTERVAL '1 day'
```

## 5. Filtering orders in a time range

Put both boundaries on a timeline in UTC. Before writing the predicates, decide whether a record exactly at each boundary belongs in the report.

![The February 1 boundary is included. The April 1 boundary is excluded.](/images/lessons/sql-date-boundaries.svg)

The left endpoint is filled because `>=` includes midnight on February 1. The right endpoint is open because `<` excludes midnight on April 1. The interval still includes all of March, even an order at 23:59:59.999.

To get the orders **from the start of February to the end of March 2024**, write:

```sql runnable
SELECT
    order_id,
    ordered_at
FROM orders
WHERE ordered_at >= '2024-02-01 00:00:00+00'
  AND ordered_at < '2024-04-01 00:00:00+00'
ORDER BY ordered_at, order_id;
```

The first condition takes the orders from the start of 1 February. The second leaves out the orders from 1 April on. So **all of February and March** fall within the range.

Looking at the orders we have met:

| order_id | ordered_at | Picked? |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | No |
| 3 | 2024-02-29 10:00:00+00 | Yes |
| 4 | 2024-03-31 10:00:00+00 | Yes |
| 5 | 2024-04-01 10:00:00+00 | No |

The pair `>=` and `<` makes a **half-open range**. It includes the starting instant and stops just before the ending instant. The suffix `+00` specifies the UTC offset of the bounds. If a `TIMESTAMPTZ` literal leaves out the offset or time zone name, PostgreSQL interprets its date and time in the session’s time zone.

## 6. Subtracting two moments to measure processing time

An order has `ordered_at`, when it was created, and `shipped_at`, when it was shipped:

| order_id | ordered_at | shipped_at |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | 2024-01-16 10:00:00+00 |
| 3 | 2024-02-29 10:00:00+00 | 2024-03-01 10:00:00+00 |
| 5 | 2024-04-01 10:00:00+00 | NULL |

Subtract the time the order was created from the time it shipped. Subtracting two timestamps returns an `interval`.

```sql runnable
SELECT
    order_id,
    shipped_at - ordered_at AS time_to_ship
FROM orders
WHERE order_id IN (1, 3, 5)
ORDER BY order_id;
```

| order_id | time_to_ship |
|---|---|
| 1 | 1 day |
| 3 | 1 day |
| 5 | NULL |

Order 5 has no shipping time recorded, so there is not enough data to work out the difference: the result is NULL.

`shipped_at - ordered_at` is **the wait before shipping**. To work out the delivery time, use `delivered_at - shipped_at` when both moments have a value.

## TIMESTAMPTZ and the reporting date

### An order at the end of a UTC month can belong to the next local month

Consider two hypothetical orders in the sample `arrivals` table. Order 101 arrived at 17:00 UTC on February 28. In Vietnam, it is exactly midnight on March 1. Order 102 arrived a second earlier, at 16:59:59 UTC, so it belongs to the store’s last day of February. The same instant can have different date labels. Agree on the reporting time zone before filtering.

```sql runnable
WITH arrivals(order_id, ordered_at) AS (
    VALUES (101, TIMESTAMPTZ '2026-02-28 17:00:00+00'),
           (102, TIMESTAMPTZ '2026-02-28 16:59:59+00')
)
SELECT order_id,
       (ordered_at AT TIME ZONE 'UTC')::date AS utc_day,
       (ordered_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS store_day
FROM arrivals
ORDER BY order_id;
```

| order_id | utc_day | store_day |
| ---: | --- | --- |
| 101 | 2026-02-28 | 2026-03-01 |
| 102 | 2026-02-28 | 2026-02-28 |

With a `TIMESTAMPTZ` input, `AT TIME ZONE` gives the local date and time in the specified zone. For example, the store’s local timestamp for order 101 is `2026-03-01 00:00:00`. Then `::date` drops the time and keeps March 1. Lesson 15 explains this type conversion syntax.

To filter for the store’s entire March, convert the two local midnights to UTC. Both have an offset of `+07:00`, so subtract seven hours to find the corresponding UTC instants.

| Bound | Store time (+07:00) | UTC instant |
|---|---|---|
| Start at (`>=`) | 2026-03-01 00:00:00 | 2026-02-28 17:00:00+00 |
| Stop before (`<`) | 2026-04-01 00:00:00 | 2026-03-31 17:00:00+00 |

Order 101 is exactly at the start. Order 102 arrives one second before it. Check which order remains after both conditions apply.

```sql runnable
WITH arrivals(order_id, ordered_at) AS (
    VALUES (101, TIMESTAMPTZ '2026-02-28 17:00:00+00'),
           (102, TIMESTAMPTZ '2026-02-28 16:59:59+00')
)
SELECT order_id, ordered_at
FROM arrivals
WHERE ordered_at >= TIMESTAMPTZ '2026-02-28 17:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-31 17:00:00+00'
ORDER BY order_id;
```

| order_id | ordered_at |
|---:|---|
| 101 | 2026-02-28 17:00:00+00 |

## Summary

- `EXTRACT` takes one part, such as the year, month or day, from a moment.
- `DATE_TRUNC` brings a moment back to the start of a period, which helps when grouping data by month.
- `INTERVAL` adds or subtracts spans of time; subtracting two moments gives the difference between them.
- When filtering by time, pay attention to time zones and to the boundaries of the range.
