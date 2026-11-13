---
schema_version: 1
title: Aggregate window functions
description: 'Lesson 12: SUM/AVG/COUNT/MIN/MAX, frames, and running and moving aggregates.'
---

# Lesson 12. Aggregate window functions — Running totals and moving averages

You already know SUM, AVG and COUNT from Basic. Combined with `OVER`, they can work out a total, an average or a count over **related rows** while keeping every detail row.

## 1. A grand total beside the detail rows

The first five products cost 75, 30, 40, 50 and 10 USD; the total is 205.

```sql runnable
SELECT product_id, unit_price,
       SUM(unit_price) OVER () AS total_price,
       MIN(unit_price) OVER () AS min_price,
       MAX(unit_price) OVER () AS max_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | total_price | min_price | max_price |
|---:|---:|---:|---:|---:|
| 1 | 75.00 | 205.00 | 10.00 | 75.00 |
| 2 | 30.00 | 205.00 | 10.00 | 75.00 |
| 3 | 40.00 | 205.00 | 10.00 | 75.00 |
| 4 | 50.00 | 205.00 | 10.00 | 75.00 |
| 5 | 10.00 | 205.00 | 10.00 | 75.00 |

`OVER()` sets no groups and no order, so every row gets the same total, minimum and maximum of the five products being considered.

## 2. Running totals

```sql runnable
SELECT product_id, unit_price,
       SUM(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | running_total |
|---:|---:|---:|
| 1 | 75.00 | 75.00 |
| 2 | 30.00 | 105.00 |
| 3 | 40.00 | 145.00 |
| 4 | 50.00 | 195.00 |
| 5 | 10.00 | 205.00 |

The frame `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` takes the rows from the start of the partition up to the current row, in the given order.

## 3. Moving averages over three rows

```sql runnable
SELECT product_id, unit_price,
       ROUND(AVG(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | moving_avg |
|---:|---:|
| 1 | 75.00 |
| 2 | 52.50 |
| 3 | 48.33 |
| 4 | 40.00 |
| 5 | 33.33 |

`2 PRECEDING` means **the two rows before**, not two product_id units or two days. On the first row the frame has only one row; on the second it has two.

## 4. PARTITION, ORDER and the window frame

PARTITION BY splits the rows into independent groups, ORDER BY inside OVER sets the order of calculation, and the window frame picks the range of rows the function sees for the current row. For example, `COUNT(*) OVER (PARTITION BY status)` counts the orders in each status while keeping each order row.

PostgreSQL uses a default frame when there is an ORDER BY; tied rows can then fall into the same RANGE frame. When you want to add row by row in order, write a ROWS frame explicitly to avoid surprises.

## 5. Share of the whole set

```sql runnable
SELECT product_id, unit_price,
       ROUND(unit_price * 100.0 /
             NULLIF(SUM(unit_price) OVER (), 0), 2) AS price_pct
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | price_pct |
|---:|---:|
| 1 | 36.59 |
| 2 | 14.63 |
| 3 | 19.51 |
| 4 | 24.39 |
| 5 | 4.88 |

The share is worked out within **the five products being considered**, not the whole table. When WHERE filters rows, window functions see only the rows left after WHERE.

## 6. Filtering a window function's result

Do not put a window function directly in WHERE. Use a CTE or a subquery to calculate it first, then filter the result in the outer SELECT.

## Summary

Aggregate window functions apply COUNT/SUM/AVG/MIN/MAX over a window and keep the detail rows. Running totals, moving averages and shares depend heavily on PARTITION, ORDER and the window frame.
