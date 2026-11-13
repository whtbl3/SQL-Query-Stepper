---
schema_version: 1
title: CASE WHEN — Creating values by condition
description: 'Lesson 16: Labelling products, handling NULL and CASE with several branches.'
---

# Lesson 16. CASE WHEN — Creating values by condition

`WHERE` filters the rows that are kept. But to show **every product** and add a label to each row, we need a different expression: `CASE`.

## 1. Labelling products without dropping rows

The first five products in Chalkline Store cost 75, 30, 40, 50 and 10 USD. We want prices of 50 USD and above in the High group, and the rest in the Low group.

```sql runnable
SELECT
    product_id,
    unit_price,
    CASE
        WHEN unit_price >= 50 THEN 'High'
        ELSE 'Low'
    END AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---|
| 1 | 75.00 | High |
| 2 | 30.00 | Low |
| 3 | 40.00 | Low |
| 4 | 50.00 | High |
| 5 | 10.00 | Low |

Unlike WHERE, CASE does not drop rows. It creates **an output value** by condition. The `price_group` column only appears in the SELECT result; it is not written to the table.

## 2. The shape of CASE WHEN

```sql
CASE
    WHEN condition THEN result
    ELSE other_result
END
```

PostgreSQL takes the result of the first `WHEN` branch whose condition is TRUE. If no branch matches, it uses `ELSE`. Without an ELSE, the result is NULL. `END` closes the CASE expression, and `AS` names the result column.

## 3. Several conditions, and the order of WHEN

We want to split products into High (from 50), Medium (from 20 up to 50) and Low (below 20):

```sql runnable
SELECT
    product_id,
    unit_price,
    CASE
        WHEN unit_price >= 50 THEN 'High'
        WHEN unit_price >= 20 THEN 'Medium'
        ELSE 'Low'
    END AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---|
| 1 | 75.00 | High |
| 2 | 30.00 | Medium |
| 3 | 40.00 | Medium |
| 4 | 50.00 | High |
| 5 | 10.00 | Low |

If `unit_price >= 20` were checked first, the 75 USD price would already meet it and be labelled Medium. So **the order of the WHEN branches matters**. The price thresholds here are only a labelling rule for the lesson.

## 4. Turning order statuses into readable labels

```sql runnable
SELECT
    order_id,
    status,
    CASE status
        WHEN 'completed' THEN 'Completed'
        WHEN 'shipped' THEN 'In transit'
        WHEN 'placed' THEN 'Order placed'
        ELSE 'Other status'
    END AS status_label
FROM orders
WHERE order_id IN (1, 4, 5)
ORDER BY order_id;
```

| order_id | status | status_label |
|---:|---|---|
| 1 | completed | Completed |
| 4 | shipped | In transit |
| 5 | placed | Order placed |

This is the `CASE expression WHEN value` form, handy for comparing one column with several specific values. The `CASE WHEN condition` form is more flexible, for ranges or conditions combined with AND/OR.

## 5. CASE and NULL

To tell customers who have given an email from those who have not, use `IS NULL`, not `= NULL`:

```sql runnable
SELECT
    customer_id,
    CASE WHEN email IS NULL THEN 'No email yet'
         ELSE 'Has an email'
    END AS email_status
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

| customer_id | email_status |
|---:|---|
| 1 | No email yet |
| 2 | No email yet |
| 4 | Has an email |

`COALESCE(email, 'None')` gives one replacement value; CASE can return different labels depending on a condition. The two are not meant for exactly the same thing.

## 6. CASE with aggregation

```sql runnable
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders
FROM orders;
```

| total_orders | completed_orders |
|---:|---:|
| 120 | 36 |

Each completed order gives 1 and every other order 0; SUM adds them up. In Intermediate we will look more closely at building several measures by condition.

## Summary

CASE creates values by condition without filtering rows. Check the order of the WHEN branches, use ELSE for a fallback result, and remember `IS NULL` when working with missing data.
