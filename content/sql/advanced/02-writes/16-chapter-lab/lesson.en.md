---
schema_version: 1
title: "Update prices in bulk"
description: "Match products to the incoming price list and verify which IDs change."
---

# Update prices in bulk

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

The file supplies price 12 for product 1 and 30 for product 3. The warehouse has product 1 priced at 10 and product 2 priced at 20. Find which product changes, then list the incoming prices that could not be applied.

## UPDATE ... FROM

### Check which products match the price file

In `lab_products`, `price` is the current price. In `lab_prices`, `new_price` comes from the file. The diagram matches the two rows with ID 1. The join yields one row with the stored price 10 and the incoming price 12.

![The tables match on product ID 1. ID 3 has an incoming price of 30 but no product row.](/images/lessons/sql-advanced-16-chapter-lab.svg)

```sql
CREATE TEMP TABLE lab_products (product_id integer PRIMARY KEY, price numeric NOT NULL);
CREATE TEMP TABLE lab_prices (product_id integer PRIMARY KEY, new_price numeric NOT NULL);
INSERT INTO lab_products VALUES (1, 10), (2, 20);
INSERT INTO lab_prices VALUES (1, 12), (3, 30);
SELECT p.product_id, p.price, s.new_price
FROM lab_products p JOIN lab_prices s USING (product_id);
UPDATE lab_products p
SET price = s.new_price
FROM lab_prices s
WHERE p.product_id = s.product_id
RETURNING p.product_id, p.price;
```

Only product 1 moves from 10 to 12. Product 2 stays at 20. As a follow-up, start from the import and find missing target 3 before reporting the import outcome.

## LEFT JOIN for reconciliation

### Find unmatched prices before reporting success

The inner-join preview shows one row for ID 1. It verifies the old and new prices for the write, but cannot tell you which source prices were ignored. Start from lab_prices and left join lab_products for that question. ID 1 matches and ID 3 gets null product columns. Filter on the destination key to report missing targets. After updating, verify product 2 still costs 20 even though it is absent from `RETURNING`.

If the import can repeat IDs, count source rows per product before joining. Resolve multiple prices by an effective-date rule or reject the batch. `DISTINCT` on (id, new_price) leaves two different prices for the same ID.

Run this read after the update. Start from the price file to preserve ID 3. The final predicate returns the rows whose ID had no product match.

```sql
SELECT s.product_id, s.new_price
FROM lab_prices AS s
LEFT JOIN lab_products AS p ON p.product_id = s.product_id
WHERE p.product_id IS NULL
ORDER BY s.product_id;
```

**Incoming row with no matching product**

| product_id | new_price |
| --- | --- |
| 3 | 30 |
