---
schema_version: 1
title: RIGHT JOIN and FULL OUTER JOIN
description: 'Lesson 04: Keeping the rows on the right or on both sides; telling unmatched rows apart.'
---

# Lesson 04. RIGHT JOIN and FULL OUTER JOIN

INNER JOIN keeps only matching rows; LEFT JOIN keeps the whole left side. To keep the right-hand table, use RIGHT JOIN. To keep **both sides**, use FULL OUTER JOIN.

## 1. RIGHT JOIN — Keeping every row on the right

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM customers AS c
RIGHT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 7 | NULL | NULL |

`orders` is on the right of the RIGHT JOIN, so order 7 still appears. We could swap the tables and write the equivalent `FROM orders o LEFT JOIN customers c`.

## 2. FULL OUTER JOIN and its three cases

To see rows found only on the left, matching rows, and rows found only on the right, we build two small sets of values right inside the SELECT:

```sql runnable
SELECT a.id AS left_id, b.id AS right_id
FROM (VALUES (1), (2)) AS a(id)
FULL OUTER JOIN (VALUES (2), (3)) AS b(id)
    ON a.id = b.id
ORDER BY COALESCE(a.id, b.id);
```

| left_id | right_id |
|---:|---:|
| 1 | NULL |
| 2 | 2 |
| NULL | 3 |

1 appears only in A. 2 is on both sides. 3 is only in B. That is what FULL OUTER JOIN does.

## 3. Telling the four JOINs apart

| Kind | Rows kept |
|---|---|
| INNER | Pairs of rows that meet the condition |
| LEFT | Matching pairs and unmatched left rows |
| RIGHT | Matching pairs and unmatched right rows |
| FULL | Matching pairs plus unmatched rows on both sides |

With data whose foreign keys are strictly enforced, some unmatched cases may never appear; that is not a fault of FULL JOIN.

## 4. Finding categories with no products attached directly

```sql runnable
SELECT c.category_id, c.name
FROM categories AS c
LEFT JOIN products AS p ON p.category_id = c.category_id
WHERE p.product_id IS NULL
ORDER BY c.category_id;
```

Parent categories such as `Retail` or `Home` may have no products attached **directly**, even though their child categories do. Tell apart "no products directly" from "no products at any child level".

## 5. Be careful filtering after an OUTER JOIN

If you write `WHERE p.product_id = 1` after a FULL JOIN, the unmatched rows, which have `p.product_id=NULL`, are dropped. Keep conditions for **matching** in ON apart from conditions for **keeping the final result** in WHERE.

## Summary

RIGHT JOIN and FULL OUTER JOIN widen your choice of which rows are kept. Check what each NULL means and where your filter conditions sit, so you do not lose rows you wanted to see by accident.
