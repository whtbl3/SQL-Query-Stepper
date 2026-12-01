---
schema_version: 1
title: "Conditional updates with CASE"
description: "Choose the right calculation from a row's original values and apply it once."
---

# Conditional updates with CASE

A price below 100 increases by ten percent. A price at least 100 increases by five percent. Start with 95 and 100 to test both sides of the boundary.

## UPDATE with CASE

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    price numeric(10, 2) NOT NULL
);
INSERT INTO demo_products VALUES (1, 95), (2, 100);
UPDATE demo_products
SET price = CASE
    WHEN price < 100 THEN price * 1.10
    ELSE price * 1.05
END
RETURNING product_id, price;
```

For 95, the first predicate is true and the expression yields 104.50. That new value is not sent through the branches again. For 100, the first predicate is false, so ELSE yields 105.00. Two separate updates could mistakenly apply the second rate to the price that just crossed the threshold.

![95 takes the under-100 branch. At exactly 100, the condition is false and the row uses ELSE.](/images/lessons/sql-advanced-11-update-case.svg)

## CASE without ELSE

### Follow the price right at the threshold of 100

Keep `WHEN` price < 100 THEN price * 1.10 and remove `ELSE`. Price 95 matches and becomes 104.50. Price 100 skips the `WHEN` branch. Preview the expression in `SELECT` first. Product 2 gets a null projected price, so using the expression in `UPDATE` would make the table’s `NOT NULL` constraint reject the whole statement.

```sql
SELECT product_id, price,
       CASE WHEN price < 100 THEN price * 1.10 END AS projected_price
FROM (VALUES (1, 95.00), (2, 100.00)) AS p(product_id, price)
ORDER BY product_id;
```

| product_id | price | projected_price |
| ---: | ---: | ---: |
| 1 | 95.00 | 104.50 |
| 2 | 100.00 | NULL |

Choose the repair based on the target. `ELSE price` preserves 100, but row 2 remains in the update set without `WHERE`. For a job meant to touch only prices below 100, add `WHERE price < 100`. Now `RETURNING` shows one row: ID 1 and 104.50. Read the row count together with the new price to verify the write scope.

## CASE WHEN

### Test the row on the boundary before updating

Sketch a preview with ID, old price, multiplier and new price. Product 1 tests 95, takes 1.10 and yields 104.50. That new price crosses 100 after `CASE` has chosen its branch. Product 2 tests 100, takes 1.05 and yields 105. Preview the `CASE` in `SELECT` before putting it in SET. If 100 becomes 110, check < versus <= before debugging the multiplication.

Adding `WHEN` price < 50 after `WHEN` price < 100 leaves a price of 40 in the first branch. Put the narrower condition first. `WHERE` answers a separate question, such as whether the product belongs to store X. Products outside the store never reach `CASE`, while in-scope rows that fail `WHEN` receive `ELSE`. Without `ELSE` they receive `NULL`, and a `NOT NULL` column rejects the update.

For a price change scoped to store X, `WHERE` `store_id` = 'X' decides which rows are considered. A product priced at 95 in store Y stays unchanged even though its price is below 100. In store X, both the 95 and the 100 rows can be written while taking different calculation branches.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/dml.html)
