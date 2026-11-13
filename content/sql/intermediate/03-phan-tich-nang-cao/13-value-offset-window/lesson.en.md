---
schema_version: 1
title: Value and offset functions
description: 'Lesson 13: LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE.'
---

# Lesson 13. Value and offset functions — Reading values from other rows

In the last two lessons we numbered, ranked and aggregated rows. But sometimes we want to compare **the current row's value with the row before or after it**, or read the first or last price in a group. That is what LAG, LEAD, FIRST_VALUE, LAST_VALUE and NTH_VALUE are for.

## 1. LAG — The row before

The first five products cost 75, 30, 40, 50 and 10 USD. Sorted by product_id, we take the price of the row before:

```sql runnable
SELECT product_id, unit_price,
       LAG(unit_price) OVER (ORDER BY product_id) AS previous_price,
       unit_price - LAG(unit_price) OVER (ORDER BY product_id) AS difference
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | previous_price | difference |
|---:|---:|---:|---:|
| 1 | 75.00 | NULL | NULL |
| 2 | 30.00 | 75.00 | -45.00 |
| 3 | 40.00 | 30.00 | 10.00 |
| 4 | 50.00 | 40.00 | 10.00 |
| 5 | 10.00 | 50.00 | -40.00 |

LAG takes the row **before in the window's order**, not the product with a lower price or a moment one day earlier. The first row has no row before it, so the result is NULL.

## 2. LEAD — The row after

```sql runnable
SELECT product_id, unit_price,
       LEAD(unit_price) OVER (ORDER BY product_id) AS next_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | next_price |
|---:|---:|
| 1 | 30.00 |
| 2 | 40.00 |
| 3 | 50.00 |
| 4 | 10.00 |
| 5 | NULL |

LEAD works like LAG but looks **forward**. The last row has no next value, so it gets NULL.

## 3. Offsets and default values

The syntax `LAG(value, offset, default)` uses an offset of 1 by default; you can take the row two back with `LAG(unit_price, 2)`. The default is used only when the row at that position **does not exist**; it does not replace a NULL value held in a real row.

```sql runnable
SELECT product_id,
       LAG(unit_price, 2, 0) OVER (ORDER BY product_id) AS price_two_before
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | price_two_before |
|---:|---:|
| 1 | 0.00 |
| 2 | 0.00 |
| 3 | 75.00 |
| 4 | 30.00 |
| 5 | 40.00 |

Here 0 is **a stand-in value for illustration**; it does not prove that the earlier price really was 0.

## 4. PARTITION BY — Comparing within each group

```sql runnable
SELECT order_id, status,
       LAG(order_id) OVER (
           PARTITION BY status ORDER BY order_id
       ) AS previous_in_status
FROM orders
WHERE order_id BETWEEN 1 AND 5
ORDER BY order_id;
```

| order_id | status | previous_in_status |
|---:|---|---:|
| 1 | completed | NULL |
| 2 | completed | 1 |
| 3 | completed | 2 |
| 4 | shipped | NULL |
| 5 | placed | NULL |

LAG does not cross into another partition. When comparing the timing of orders, ORDER BY `ordered_at, order_id` rather than by ID if the business question is about time.

## 5. FIRST_VALUE and LAST_VALUE

```sql runnable
SELECT product_id, unit_price,
       FIRST_VALUE(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS first_price,
       LAST_VALUE(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS last_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | first_price | last_price |
|---:|---:|---:|
| 1 | 75.00 | 10.00 |
| 2 | 75.00 | 10.00 |
| 3 | 75.00 | 10.00 |
| 4 | 75.00 | 10.00 |
| 5 | 75.00 | 10.00 |

FIRST_VALUE and LAST_VALUE look at **the start and end of the window frame**, which is not simply the start and end of the whole partition. In particular, `LAST_VALUE(unit_price) OVER (ORDER BY product_id)` can return the current row's own price, because **the default frame** usually ends at the current row and its peers. State the frame explicitly when you want the last value of the whole partition.

## 6. NTH_VALUE — The Nth position in the frame

```sql runnable
SELECT product_id, unit_price,
       NTH_VALUE(unit_price, 3) OVER (
           ORDER BY unit_price DESC, product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS third_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

The products sort as 75, 50, 40, 30, 10. The price in **position 3** is 40, so `third_price = 40.00` on every row. NTH_VALUE counts positions from 1; if the frame has fewer than N rows, it returns NULL.

## 7. Points to remember

LAG and LEAD work from a row's position in the partition and ORDER BY; they are **not limited by the window frame** the way FIRST/LAST/NTH_VALUE are. PostgreSQL 16 does not support the `IGNORE NULLS` option for these functions; when an input value is NULL, do not assume the function skips it.

## Summary

Value and offset functions fetch the row before, the row after, the first, the last or the Nth row. The result only means something when the order, the partition and the frame are set correctly.
