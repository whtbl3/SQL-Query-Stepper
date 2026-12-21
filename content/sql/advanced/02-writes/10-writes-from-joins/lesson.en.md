---
schema_version: 1
title: "UPDATE with JOIN, DELETE, and TRUNCATE"
description: "Match at most one proposed value to each row and preview the scope of the write."
---

# UPDATE with JOIN, DELETE, and TRUNCATE

Product 1 currently costs 10 and product 2 costs 20. The import supplies a new price of 12 for product 1 only. The goal is to change product 1 and then check both stored prices.

## SELECT with JOIN

### Preview the rows that can match

`demo_products` holds the current price in price. `demo_prices` holds the incoming price in `new_price`. Both tables have `product_id`. Compare those IDs to see which product receives 12. The diagram links **ID 1 to ID 1**, then places the old and incoming prices side by side in the join result. ID 2 appears only in products, so it produces no join row.

![Two tables with named columns. ID 1 matches and yields one row with old_price 10 and new_price 12. ID 2 has no incoming price.](/images/lessons/sql-advanced-10-writes-from-joins.svg)

```sql runnable
WITH demo_products(product_id, price) AS (
    VALUES (1, 10), (2, 20)
), demo_prices(product_id, new_price) AS (
    VALUES (1, 12)
)
SELECT p.product_id, p.price AS old_price, s.new_price
FROM demo_products AS p
JOIN demo_prices AS s ON s.product_id = p.product_id
ORDER BY p.product_id;
```

The result is one row, (1, 10, 12). This is the set of planned changes. We still need to check one condition before writing: does each matched target ID get **exactly one** incoming price?

## UPDATE ... FROM

### Write price 12 and read back both products

Set up temporary tables with the same data in a scratch PostgreSQL session. Compare `UPDATE`’s `WHERE` with the ON in the earlier `SELECT`. Both find a pair with the same `product_id`. Once the pair is found, SET copies s.`new_price` into the target product’s price.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    price numeric(10, 2) NOT NULL
);
CREATE TEMP TABLE demo_prices (
    product_id integer PRIMARY KEY,
    new_price numeric(10, 2) NOT NULL
);
INSERT INTO demo_products VALUES (1, 10), (2, 20);
INSERT INTO demo_prices VALUES (1, 12);

UPDATE demo_products AS p
SET price = s.new_price
FROM demo_prices AS s
WHERE s.product_id = p.product_id
RETURNING p.product_id, p.price;

SELECT product_id, price FROM demo_products ORDER BY product_id;
```

`RETURNING` shows only (1, 12.00) because the write touches just product 1. The final `SELECT` still has both products. ID 2 retains price 20.00. If it changes too, recheck the match on `product_id`.

| product_id | price before UPDATE | price after UPDATE |
| ---: | ---: | ---: |
| 1 | 10.00 | 12.00 |
| 2 | 20.00 | 20.00 |

## GROUP BY and HAVING

### Detect two proposed prices for one ID

The `demo_prices` primary key rejects repeated IDs during loading. A raw file may contain both (1, 12) and (1, 13). Joining it to products gives two candidates, (1, 10, 12) and (1, 10, 13). `UPDATE` has one price cell to fill, and that statement does not specify which of the two values wins. Count rows per ID in the raw input to detect this case.

```sql runnable
WITH incoming(product_id, new_price) AS (
    VALUES (1, 12), (1, 13), (3, 30)
)
SELECT product_id, COUNT(*) AS price_rows
FROM incoming
GROUP BY product_id
HAVING COUNT(*) > 1
ORDER BY product_id;
```

The result is (1, 2). `SELECT` `DISTINCT` `product_id`, `new_price` keeps both price rows because their values differ. If the file has effective dates and 13 is the newer price already in effect, choose that row first and rerun the join preview to verify ID 1 has just one candidate. With IDs and prices alone, confirm which value is correct before writing.

## DELETE ... USING

### Remove only requested orders that are still drafts

The cleanup list has 101 and 102. The orders table also contains 103. Check both conditions for each order before running `DELETE`.

| order_id | status | Cleanup requested | Result |
| ---: | --- | --- | --- |
| 101 | draft | Yes | Delete |
| 102 | paid | Yes | Keep |
| 103 | draft | No | Keep |
```sql
CREATE TEMP TABLE demo_order_drafts (
    order_id integer PRIMARY KEY,
    status text NOT NULL
);
CREATE TEMP TABLE demo_cleanup_requests (order_id integer PRIMARY KEY);
INSERT INTO demo_order_drafts VALUES (101, 'draft'), (102, 'paid'), (103, 'draft');
INSERT INTO demo_cleanup_requests VALUES (101), (102);

DELETE FROM demo_order_drafts AS o
USING demo_cleanup_requests AS r
WHERE r.order_id = o.order_id
  AND o.status = 'draft'
RETURNING o.order_id;
```

The command returns 101. Reevaluate the predicate without o.status = 'draft': paid order 102 would also match and be deleted. Keeping the state test while omitting the ID condition lets draft order 103 match another order’s request and be deleted as well.

## DELETE and TRUNCATE

### Choose the scope before removing rows

The staging table holds draft order 101 and confirmed order 102. To remove only drafts, put the condition on status and inspect which ID is returned. The same example uses a separate transaction to demonstrate a full staging reset when an incoming file is replaced.

```sql
CREATE TEMP TABLE demo_staged_orders (order_id integer, status text);
INSERT INTO demo_staged_orders VALUES (101, 'draft'), (102, 'confirmed');

DELETE FROM demo_staged_orders WHERE status = 'draft' RETURNING order_id;
BEGIN;
TRUNCATE TABLE demo_staged_orders;
SELECT COUNT(*) FROM demo_staged_orders;
ROLLBACK;
SELECT order_id FROM demo_staged_orders;
```

DELETE returns order 101. Inside the next transaction, TRUNCATE removes every row and the count is 0. PostgreSQL can roll back TRUNCATE in this transaction. After ROLLBACK, only order 102 returns because order 101 was deleted before BEGIN. The session is assumed to be in autocommit before BEGIN.

Use the preceding `DELETE ... USING` when the deletion decision comes from a request table. Use TRUNCATE for an intentional full reset. PostgreSQL takes an `ACCESS EXCLUSIVE` lock for TRUNCATE, so the example uses a session-local temporary table.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/dml.html)
