---
schema_version: 1
title: Ranking window functions
description: 'Lesson 11: ROW_NUMBER, RANK, DENSE_RANK and Top N per group.'
---

# Lesson 11. Ranking functions — Numbering and ranking

`ORDER BY` sorts rows but does not add a rank column by itself. Window functions calculate over related rows **without losing the detail rows**, as GROUP BY would.

## 1. OVER and PARTITION BY

```sql runnable
SELECT order_id, status,
       COUNT(*) OVER (PARTITION BY status) AS status_count
FROM orders
WHERE order_id BETWEEN 1 AND 5
ORDER BY order_id;
```

| order_id | status | status_count |
|---:|---|---:|
| 1 | completed | 3 |
| 2 | completed | 3 |
| 3 | completed | 3 |
| 4 | shipped | 1 |
| 5 | placed | 1 |

GROUP BY would turn the five rows into three group rows; the window function keeps all five orders. PARTITION BY splits the rows into groups that are calculated separately.

## 2. ROW_NUMBER — A unique sequence number

```sql runnable
SELECT product_id, unit_price,
       ROW_NUMBER() OVER (
           ORDER BY unit_price DESC, product_id
       ) AS row_num
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY row_num;
```

| product_id | unit_price | row_num |
|---:|---:|---:|
| 1 | 75.00 | 1 |
| 4 | 50.00 | 2 |
| 3 | 40.00 | 3 |
| 2 | 30.00 | 4 |
| 5 | 10.00 | 5 |

The `ORDER BY` inside OVER sets the order **for numbering**. The outermost ORDER BY sets the order **for display**. Add product_id as a secondary key to break ties when prices are equal.

## 3. RANK and DENSE_RANK with ties

Take four scores: 90, 90, 75 and 60:

```sql runnable
WITH scores(student, score) AS (
    VALUES ('An',90),('Bình',90),('Chi',75),('Dung',60)
)
SELECT student, score,
       ROW_NUMBER() OVER (ORDER BY score DESC, student) AS row_num,
       RANK() OVER (ORDER BY score DESC) AS ranking,
       DENSE_RANK() OVER (ORDER BY score DESC) AS dense_ranking
FROM scores
ORDER BY score DESC, student;
```

| student | score | row_num | ranking | dense_ranking |
|---|---:|---:|---:|---:|
| An | 90 | 1 | 1 | 1 |
| Bình | 90 | 2 | 1 | 1 |
| Chi | 75 | 3 | 3 | 2 |
| Dung | 60 | 4 | 4 | 3 |

ROW_NUMBER gives every row its own number. RANK gives equal scores the same rank but can **skip numbers** after a tie. DENSE_RANK skips none.

## 4. Numbering within each status

```sql runnable
SELECT order_id, status,
       ROW_NUMBER() OVER (
           PARTITION BY status ORDER BY order_id
       ) AS order_position
FROM orders
WHERE order_id BETWEEN 1 AND 5
ORDER BY order_id;
```

| order_id | status | order_position |
|---:|---|---:|
| 1 | completed | 1 |
| 2 | completed | 2 |
| 3 | completed | 3 |
| 4 | shipped | 1 |
| 5 | placed | 1 |

Each status has its own numbering starting at 1, because PARTITION BY separates them.

## 5. Top N per group with a CTE

```sql runnable
WITH numbered AS (
    SELECT order_id, status,
           ROW_NUMBER() OVER (PARTITION BY status ORDER BY order_id) AS rn
    FROM orders WHERE order_id BETWEEN 1 AND 5
)
SELECT order_id, status, rn
FROM numbered WHERE rn <= 2
ORDER BY order_id;
```

| order_id | status | rn |
|---:|---|---:|
| 1 | completed | 1 |
| 2 | completed | 2 |
| 4 | shipped | 1 |
| 5 | placed | 1 |

Do not put a window function directly in the WHERE of the same level: calculate it in a CTE first, then filter outside. If you want **at most two rows** per group, ROW_NUMBER usually suits better than RANK when there are ties.

## Summary

ROW_NUMBER gives unique numbers; RANK and DENSE_RANK handle ties by two different rules. PARTITION BY ranks within groups, and a CTE lets you filter window results.
