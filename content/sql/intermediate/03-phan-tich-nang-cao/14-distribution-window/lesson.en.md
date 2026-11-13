---
schema_version: 1
title: Distribution functions
description: 'Lesson 14: NTILE, PERCENT_RANK, CUME_DIST and handling ties.'
---

# Lesson 14. Distribution functions — Analysing a distribution

ROW_NUMBER and RANK give each row's order or rank. But a manager may want to split products into four roughly equal groups, or know **where a value sits relative to** the rest of the data. For that we use NTILE, PERCENT_RANK and CUME_DIST.

**A note on the practice environment:** these functions exist in PostgreSQL 16, but the Chalkline editor does not run them yet. The SQL in this lesson is **for reading**, without a Run button. Practice uses choice and matching questions, or window functions the editor already runs.

## 1. Products by descending price

| Position | product_id | unit_price |
|---:|---:|---:|
| 1 | 1 | 75.00 |
| 2 | 4 | 50.00 |
| 3 | 3 | 40.00 |
| 4 | 2 | 30.00 |
| 5 | 5 | 10.00 |

All five values differ. This set shows clearly how each distribution function behaves.

## 2. NTILE(n) — Splitting the rows into groups

```sql
SELECT product_id, unit_price,
       NTILE(4) OVER (ORDER BY unit_price DESC, product_id) AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---:|
| 1 | 75.00 | 1 |
| 4 | 50.00 | 1 |
| 3 | 40.00 | 2 |
| 2 | 30.00 | 3 |
| 5 | 10.00 | 4 |

Five rows go into four groups: group 1 has two rows, and each of the other three has one. NTILE splits **the number of rows roughly evenly**; it does not split the price range evenly. When 103 rows go into four groups, the sizes can be 26, 26, 26, 25.

## 3. PERCENT_RANK — The relative position of a rank

```sql
SELECT product_id, unit_price,
       ROUND((PERCENT_RANK() OVER (ORDER BY unit_price DESC))::numeric,2) AS percent_rank
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

| unit_price | percent_rank |
|---:|---:|
| 75.00 | 0.00 |
| 50.00 | 0.25 |
| 40.00 | 0.50 |
| 30.00 | 0.75 |
| 10.00 | 1.00 |

In a partition with N>1 rows, the formula is `(RANK - 1)/(N - 1)`. The highest price gets 0 because it comes **first in DESC order**, not because it is the lowest price.

## 4. CUME_DIST — The cumulative share

```sql
SELECT product_id, unit_price,
       ROUND((CUME_DIST() OVER (ORDER BY unit_price DESC))::numeric,2) AS cume_dist
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY unit_price DESC, product_id;
```

| unit_price | cume_dist |
|---:|---:|
| 75.00 | 0.20 |
| 50.00 | 0.40 |
| 40.00 | 0.60 |
| 30.00 | 0.80 |
| 10.00 | 1.00 |

With DESC, CUME_DIST gives the share of rows priced **greater than or equal to** the current row's price (peer rows included), out of all N rows. The last row's CUME_DIST is always 1.

## 5. Peer rows — When two products share a price

If the prices are 75, 50, 50, 30, 10, the two rows priced 50 share RANK=2, PERCENT_RANK=0.25 and CUME_DIST=0.60. But NTILE(4) may put the two 50 rows into **two different groups** to keep the group sizes close. If the request is for equal values to share a group, NTILE may not be the right tool.

## 6. PARTITION BY, and partitions of one row

These functions can split rows by status or category before working out the distribution. Each partition is calculated on its own. If a partition has only one row, PostgreSQL gives `PERCENT_RANK() = 0` and `CUME_DIST() = 1`; NTILE(4) gives group 1.

## 7. Percentiles are not NTILE

NTILE(4) puts rows into four groups of about the same size. It **does not directly compute statistical quartile cut-offs** by interpolation. PostgreSQL also has percentile_cont and percentile_disc for those needs; they are not in the practice exercises while the editor does not run them.

## Summary

NTILE groups rows; PERCENT_RANK measures a rank's relative position; CUME_DIST measures the cumulative share. Always check the direction of ORDER BY and how tied values are handled.
