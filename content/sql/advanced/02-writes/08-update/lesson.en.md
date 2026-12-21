---
schema_version: 1
title: "INSERT and UPDATE"
description: "Predict which row changes and which value RETURNING reports."
---

# INSERT and UPDATE

Reduce product 1's price by ten percent. The scratch table holds price 100 for product 1 and 50 for product 2. Decide which row will change before you compute the new price. Those two decisions sit in two different places in the same `UPDATE`.

## INSERT

### Load two starting prices before changing one

Create the temporary table and name the two input columns. In `(1, 100)`, 1 goes to `product_id` and 100 goes to `price` in the order named by the column list. Run this setup once in the same session as the UPDATE below.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    price numeric(10, 2) NOT NULL CHECK (price >= 0)
);
INSERT INTO demo_products (product_id, price)
VALUES (1, 100), (2, 50)
RETURNING product_id, price;
```

The INSERT returns `1 | 100.00` and `2 | 50.00`. A column missing from the column list receives its `DEFAULT`, or `NULL` if it has no `DEFAULT`. This table sets no `DEFAULT` for `price`, so `INSERT INTO demo_products (product_id) VALUES (3)` puts `NULL` into `price` and `NOT NULL` rejects it.

Sending a key that already exists violates the primary key, and the whole statement is cancelled, not just the duplicate row. With `INSERT INTO demo_products (product_id, price) VALUES (3, 30), (1, 100)`, the row `(1, 100)` raises `duplicate key value violates unique constraint "demo_products_pkey"`. Row 3 is valid but is not written either, and the table still has two rows. In the price reduction, product 1 already exists and must stay, so the next step uses UPDATE to change that row's price.

## SELECT

### Preview the new price before writing

Before writing, compute the new price with a read-only query. The query below rebuilds the two rows with `VALUES` and applies the discount formula to product 1, so it never touches the scratch table. Predict both `new_price` values before running it.

```sql runnable
WITH stock(product_id, price) AS (
    VALUES (1,100), 
           (2,50)
)
SELECT product_id, CASE WHEN product_id=1 THEN price*0.90 ELSE price END AS new_price FROM stock ORDER BY product_id;
```

| product_id | new_price |
| ---: | ---: |
| 1 | 90.00 |
| 2 | 50 |

Product 1 gives 90.00 because `100 * 0.90` carries the two decimal places of 0.90. Product 2 does not go through the discount branch, so it keeps its old price of 50. The formula is right. What remains is selecting the right row in the scratch table.

## UPDATE and RETURNING

### Reduce exactly one product and read the new price

On the scratch table, run a `SELECT` with the same condition the `UPDATE` will use. You expect exactly product 1 at price 100. After the write, use `RETURNING` to compare the changed row with your prediction.

```sql
SELECT * FROM demo_products WHERE product_id = 1;
UPDATE demo_products
SET price = price * 0.90
WHERE product_id = 1
RETURNING product_id, price;
```

`WHERE product_id = 1` finds exactly one row. On that row, `SET` takes the current price of 100 and multiplies it by 0.90, and `RETURNING` reports the price 90.00. Every expression in `SET` reads the row's values from before the update, even when the statement assigns several columns. `RETURNING`, by contrast, reports values after the update and only for the rows that changed. Product 2 fails the selection condition, so its price stays at 50.00 and it is absent from `RETURNING`. That is why the returned row count is a good check on the write's scope.

![WHERE selects product 1. SET computes the new price from 100, and RETURNING reports only the changed row.](/images/lessons/sql-advanced-08-update.svg)

The arrows follow the row that satisfies `WHERE product_id = 1`. That row's price goes through the formula in `SET`.

If you replace ID 1 with an ID that does not exist, such as `WHERE product_id = 99`, the command still completes as `UPDATE 0`, `RETURNING` is empty and no error is raised. The ID may not exist, or the state the caller assumed may no longer hold. The caller must check the row count or `RETURNING` when business success requires exactly one record to change.

In the other direction, an UPDATE without WHERE affects every row. Remove `WHERE` on paper and recalculate both products. Product 2 would also become 45. The gap between 50 and 45 makes the scope mistake easier to spot than a general reminder to "be careful with `WHERE`".

## Running twice is not running once

When a network error follows a request, the caller may not know whether price 90 was stored. Repeating the same multiplication uses 90 as its input and produces 81, not 90 again. "Reduce the current price" is different from "set the price to the base price times 0.9". Choose the policy from the business requirement, not from the most convenient syntax.

If the real goal is a price of 90, there are two ways to write a statement that is safe to rerun. The scratch table now already has price 90 for product 1, which is exactly the situation where the first run succeeded. The first way assigns a fixed target price.

```sql
UPDATE demo_products
SET price = 90
WHERE product_id = 1
RETURNING product_id, price;
```

This command returns `1 | 90.00` whether it runs once or many times, because the new price does not depend on the old one. The second way keeps the formula but writes only while the price is still the one the application decided on.

```sql
UPDATE demo_products
SET price = price * 0.90
WHERE product_id = 1 AND price = 100
RETURNING product_id, price;
```

On the first run, while the price was 100, this command returns `1 | 90.00`. The rerun here meets price 90, so the result is `UPDATE 0` and `RETURNING` is empty. The count of 0 tells the caller that the row changed after the application decided on the price, and 90 is not reduced again.

The result of a multiplication also goes through the column type's rounding. For a price of 45.55, `45.55 * 0.90` gives 40.9950, and the `numeric(10, 2)` column stores 41.00.

## When the read happens and when the write happens

A preview `SELECT` is a picture of one moment. Between that moment and the `UPDATE`'s write, another session can change the same row. PostgreSQL 16 uses the Read Committed isolation level by default. At this level, if the row to change is being modified by another session that has not committed, the `UPDATE` waits for that session to finish. When the other session commits, the `UPDATE` re-evaluates `WHERE` against the new version of the row before deciding whether to change it.

Trace two sessions on the scratch table, starting with price 100 for product 1.

| Step | Session A | Session B | Committed price of product 1 |
| ---: | --- | --- | ---: |
| 1 | `SELECT` sees price 100 | | 100 |
| 2 | | `BEGIN;` then `UPDATE … SET price = 95 WHERE product_id = 1;` | 100 |
| 3 | `UPDATE … SET price = price * 0.90 WHERE product_id = 1 AND price = 100` starts waiting | | 100 |
| 4 | | `COMMIT;` | 95 |
| 5 | Re-evaluates `WHERE` on price 95: `price = 100` is false, result `UPDATE 0` | | 95 |

If session A writes only `WHERE product_id = 1`, the condition still holds at step 5 and A computes from the new price: `95 * 0.90` gives 85.50. Session A then reduces a price it never looked at. That is why a business condition such as "the price is still 100" must sit in the write's own `WHERE`, not only in the `SELECT` you just looked at on screen.

## Recap

Separate "which rows change" from "how the new value is computed", check both, and decide what happens on a rerun or when no row matches.

- INSERT: values go into columns in the order of the column list. An omitted column receives its `DEFAULT`, or `NULL` if it has none. One row that violates the primary key cancels the whole statement.
- UPDATE: `WHERE` selects rows, `SET` computes from the old values, `RETURNING` reports the new values of the changed rows. No matching row means `UPDATE 0`, not an error.
- A formula based on the current price is not safe to rerun. Use a fixed target price, or put the old price in `WHERE` and check the row count.
- Under Read Committed, `UPDATE` re-evaluates `WHERE` after the other session commits, so the business condition must sit in `WHERE`.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/dml.html)
