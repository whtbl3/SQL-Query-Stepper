---
schema_version: 1
title: Working with dates and times in SQL
description: 'Lesson 14: Taking the year and month, working out time spans and filtering orders by date.'
---

# Lesson 14. Working with dates and times in SQL

An order is not just products and an amount. It also has **the moment it was created**, **the moment it shipped** and perhaps **the moment it was delivered**. Once you can work with dates and times, you can look at orders by month or measure how long orders take to process.

In Lesson 03 you met `DATE`, `TIMESTAMP` and `TIMESTAMPTZ`. Now let's use that data in SQL.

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

`+00` stands for the UTC time zone. In this lesson we read and compare times in UTC. 29 February 2024 is a valid date because 2024 is a leap year.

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

Combined with `GROUP BY`, you can **count orders per month**:

```sql runnable
SELECT
    DATE_TRUNC('month', ordered_at) AS order_month,
    COUNT(*) AS order_count
FROM orders
GROUP BY DATE_TRUNC('month', ordered_at)
ORDER BY order_month;
```

Each result row is a month that has orders. `COUNT(*)` counts the orders created in that month.

> Note: `EXTRACT(MONTH FROM ordered_at)` only returns a month number from 1 to 12. If you group **by the month number alone**, January of different years can land in the same group. `DATE_TRUNC('month', ordered_at)` keeps both the year and the month.

For a `TIMESTAMPTZ` column, the result of `DATE_TRUNC` depends on the session's time zone. Chalkline Store uses UTC in these reports. When you need an explicit UTC boundary, PostgreSQL 16 also supports the form `DATE_TRUNC('month', ordered_at, 'UTC')`.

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

`INTERVAL '1 day'` represents a span of one day. PostgreSQL handles month ends and leap years. You can use `INTERVAL '7 days'`, `INTERVAL '2 hours'` or `INTERVAL '1 month'` as needed.

To go back one day, subtract instead of adding:

```sql
ordered_at - INTERVAL '1 day'
```

## 5. Filtering orders in a time range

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

When filtering `TIMESTAMPTZ`, pairing `>=` for the start with `<` for the next boundary avoids missing moments late in the last day.

## 6. Subtracting two moments to measure processing time

An order has `ordered_at`, when it was created, and `shipped_at`, when it was shipped:

| order_id | ordered_at | shipped_at |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | 2024-01-16 10:00:00+00 |
| 3 | 2024-02-29 10:00:00+00 | 2024-03-01 10:00:00+00 |
| 5 | 2024-04-01 10:00:00+00 | NULL |

To work out the time from ordering to shipping:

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

## Summary

- `EXTRACT` takes one part, such as the year, month or day, from a moment.
- `DATE_TRUNC` brings a moment back to the start of a period, which helps when grouping data by month.
- `INTERVAL` adds or subtracts spans of time; subtracting two moments gives the difference between them.
- When filtering by time, pay attention to time zones and to the boundaries of the range.
