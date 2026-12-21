---
schema_version: 1
title: CASE WHEN — Creating values by condition
description: 'Lesson 16: Labelling products, handling NULL and CASE with several branches.'
---

# Lesson 16. CASE WHEN — Creating values by condition

The product report needs to keep every row and add a label based on price. Start by predicting which label a price of exactly 50 gets. Once you can trace one row through `CASE`, try adding a third label and changing the order of the checks.

## 1. Labelling products without dropping rows

The first five products in Chalkline Store cost 75, 30, 40, 50 and 10 USD. Label prices of 50 USD or more `High` and known prices below 50 `Low`. In `CASE WHEN ... THEN ... END`, put the condition after `WHEN` and the value to return when that condition is true after `THEN`. `ELSE` supplies a fallback value.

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

Follow the products priced at 50 and 40. Both reach the result, with a value from the branch they took.

![Price 50 follows TRUE to High, while 40 follows ELSE to Low.](/images/lessons/sql-case-routes.svg)

## 2. The shape of CASE WHEN

```sql
CASE
    WHEN condition THEN result
    ELSE other_result
END
```

PostgreSQL takes the result of the first `WHEN` branch whose condition is TRUE. If no branch matches, it uses `ELSE`. Without an ELSE, the result is NULL. `END` closes the CASE expression, and `AS` names the result column.

## 3. Several conditions, and the order of WHEN

We want to split these five products into High (50 and above), Medium (20 to under 50), and Low (below 20).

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

Swap the two `WHEN` lines and run the query again with the same five products. Product 1 costs 75, which satisfies both `>= 50` and `>= 20`. When the 50 check comes first, it gives `High`. When the 20 check comes first, it gives `Medium` and PostgreSQL has already picked a result. Product 4, priced at exactly 50, also satisfies both conditions and changes labels in the same way. When conditions overlap like this, put the narrower one first.

## 4. Turning order statuses into readable labels

```sql runnable
SELECT
    order_id,
    status,
    CASE status
        WHEN 'completed' THEN 'Completed'
        WHEN 'shipped' THEN 'Shipping'
        WHEN 'placed' THEN 'Placed'
        ELSE 'Other'
    END AS status_label
FROM orders
WHERE order_id IN (1, 4, 5)
ORDER BY order_id;
```

| order_id | status | status_label |
|---:|---|---|
| 1 | completed | Completed |
| 4 | shipped | Shipping |
| 5 | placed | Placed |

This is the `CASE expression WHEN value` form. PostgreSQL tests the expression after `CASE` for **equality** with each value after `WHEN`. For order 4, `status = 'completed'` is `FALSE`, then `status = 'shipped'` is `TRUE`, so the label is `Shipping`. A `WHEN NULL` branch in this form would test `status = NULL`, which gives `UNKNOWN`. To test for a missing status, use the condition form `CASE WHEN status IS NULL THEN ...`. That form also handles price ranges and conditions combined with `AND` and `OR`.

### All branches share one result type

Each row picks a branch, and the result column needs one data type across all rows. PostgreSQL finds a common type for the values after `THEN` and `ELSE` and converts them to that type. Try this example in PostgreSQL to see a type mismatch.

```sql
SELECT CASE WHEN unit_price >= 50 THEN 1 ELSE 'Low'::text END AS price_group
FROM products
WHERE product_id = 1;
```

Product 1 costs 75 and would pick `THEN`. PostgreSQL still raises an error because the declared `integer` and `text` branch types cannot be matched. If the column holds labels, change `THEN 1` to `THEN 'High'`. If it holds a numeric flag, change `ELSE 'Low'::text` to `ELSE 0`.

## 5. CASE and NULL

### A known price and a missing price

Keep product 3’s price of 40 and put it beside a hypothetical missing price. `VALUES` creates two sample rows directly, and `AS sample(unit_price)` names the sample table and its price column. `NULL::numeric` represents a missing numeric price. Predict both rows for each of the three versions.

```sql runnable
SELECT unit_price,
       CASE WHEN unit_price >= 50 THEN 'High' ELSE 'Low' END AS with_else,
       CASE WHEN unit_price >= 50 THEN 'High' END AS without_else,
       CASE WHEN unit_price IS NULL THEN 'Unknown'
            WHEN unit_price >= 50 THEN 'High'
            ELSE 'Low'
       END AS with_null_check
FROM (VALUES (40.00), (NULL::numeric)) AS sample(unit_price)
ORDER BY unit_price NULLS LAST;
```

| unit_price | with_else | without_else | with_null_check |
|---:|---|---|---|
| 40.00 | Low | NULL | Low |
| NULL | Low | NULL | Unknown |

`40 >= 50` gives `FALSE`. `NULL >= 50` gives `UNKNOWN` because the price for the comparison is missing. `CASE` takes a `WHEN` branch only when its condition is `TRUE`, so both `FALSE` and `UNKNOWN` move on. With `ELSE 'Low'`, both prices get the same label. When `ELSE` is omitted, PostgreSQL defaults to `NULL` for both result cells. Adding `IS NULL` gives the missing price its own label because that condition is `TRUE` for the second row. Both rows reach the result in all three versions.

### Check for missing email addresses

Apply the same `IS NULL` check to three customers from Chalkline Store.

```sql runnable
SELECT
    customer_id,
    CASE WHEN email IS NULL THEN 'Email missing'
         ELSE 'Email provided'
    END AS email_status
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

| customer_id | email_status |
|---:|---|
| 1 | Email missing |
| 2 | Email missing |
| 4 | Email provided |

`COALESCE(email, 'None')` keeps an existing address and supplies a fallback for a missing one. This `CASE` creates a status label for both situations.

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

Order 1 has status `completed` and contributes 1. Order 4 has status `shipped` and contributes 0. `SUM` adds the flags across all 120 orders to get 36. Try replacing just `SUM` with `COUNT` in the `completed_orders` expression. The result would be 120 because `COUNT` counts every cell with a value, including 0. In Intermediate, we will use this idea to calculate several conditional measures in one report.

## Summary

CASE creates values by condition without filtering rows. Check the order of the WHEN branches, use ELSE for a fallback result, and remember `IS NULL` when working with missing data.
