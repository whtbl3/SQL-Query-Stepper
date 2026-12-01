---
schema_version: 1
title: "UPSERT and conflict policies"
description: "Trace the inserted row, the existing row, and when an update is skipped."
---

# UPSERT and conflict policies

The incoming price for PEN is 6. The table already has PEN at 5. The business key is what lets PostgreSQL recognize that both rows describe the same product.

## INSERT ... ON CONFLICT

### Insert a new price or update an existing code

Run the setup first. The table has one `PEN` row at price 5, and `code` is the primary key.

```sql
CREATE TEMP TABLE demo_products (
    code text PRIMARY KEY,
    price numeric(10, 2) NOT NULL CHECK (price >= 0)
);
INSERT INTO demo_products VALUES ('PEN', 5);
```

Follow `PEN` through the second import. Keep the stored row at price 5 apart from the proposed row at price 6. Both have the same code, so the primary key decides whether the statement takes the conflict path.

```sql
INSERT INTO demo_products AS current (code, price)
VALUES ('PEN', 6)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price
WHERE current.price IS DISTINCT FROM EXCLUDED.price
RETURNING code, price;
```

The `(code)` after `ON CONFLICT` is the conflict target. PostgreSQL uses it to find a unique index or unique constraint on exactly those columns. Here that is the primary key's index, `demo_products_pkey`. The chosen index is called the arbiter: a proposed row "conflicts" when inserting it would violate the arbiter. `PEN` already exists, so `DO UPDATE` is considered. `RETURNING` gives one row, `PEN | 6.00`, because a `numeric(10, 2)` column always prints two decimal places.

![PEN hits the same conflict key twice. The different price updates it, and the identical price returns no row. BOOK can take the insert path.](/images/lessons/sql-advanced-12-upsert.svg)

### When the conflict target matches no constraint

The `price` column has no unique index. Guess whether PostgreSQL skips the proposal or raises an error. The psql transcript below shows PostgreSQL 16's responses, each directly under its statement:

```text
INSERT INTO demo_products (code, price)
VALUES ('PEN', 6)
ON CONFLICT (price) DO NOTHING;
ERROR:  there is no unique or exclusion constraint matching the ON CONFLICT specification
INSERT INTO demo_products (code, price)
VALUES ('PEN', 6)
ON CONFLICT DO UPDATE SET price = EXCLUDED.price;
ERROR:  ON CONFLICT DO UPDATE requires inference specification or constraint name
LINE 3: ON CONFLICT DO UPDATE SET price = EXCLUDED.price;
        ^
HINT:  For example, ON CONFLICT (column_name).
```

The first statement fails before any row is examined: PostgreSQL finds no arbiter for `(price)`, even though `PEN` does collide with the primary key. The second statement has no target. `DO UPDATE` requires a target because PostgreSQL must know which row to update. `DO NOTHING` may omit it: then a violation of any unique constraint makes the row skip.

## ON CONFLICT DO UPDATE

### Read the three possible outcomes of one import statement

In the update branch, `EXCLUDED` is the proposed row that could not be inserted, and `current` is the alias given by `AS current` to the stored row. On the first run, `current.price` reads 5 and `EXCLUDED.price` reads 6. The `WHERE` condition is true, so `SET` writes 6. That is the first outcome: an update, present in `RETURNING`.

The table now has PEN at 6. Send PEN at 6 again together with a new code, `BOOK` at 9. Predict how many rows `RETURNING` shows.

```sql
INSERT INTO demo_products AS current (code, price)
VALUES ('PEN', 6), ('BOOK', 9)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price
WHERE current.price IS DISTINCT FROM EXCLUDED.price
RETURNING code, price;
```

`RETURNING` has a single row, `BOOK | 9.00`.

- For `PEN`, both sides are 6 and the condition is false, so the row is skipped and missing from `RETURNING`. That is the second outcome: a duplicate was found and kept as it was.
- For `BOOK`, there is no conflict, so the row goes straight to the insert path with the price from `VALUES`. That is the third outcome: a new insert.

The caller must tell an empty result meaning “already in sync” apart from a statement error.

Three details of this branch are easy to miss:

- The condition uses `IS DISTINCT FROM` instead of `<>`, because `NULL <> 1` yields NULL and `WHERE` treats NULL as false. `NULL IS DISTINCT FROM 1` yields true. The `price` column here is `NOT NULL`, but the same pattern stays correct on a nullable column.
- `CHECK` still applies in the update branch, to the row that `SET` produces. The psql transcript right after this list shows it.
- A row excluded from the update by `WHERE` is still row-locked until the transaction ends. Another session that wants to change PEN meanwhile has to wait.

The table holds PEN at 6. The first statement sends `('PEN', 1)`: price 1 is valid and `PEN` collides with the key, so the statement takes the `DO UPDATE` path. There `SET price = current.price - 10` computes 6 − 10 = −4, and it is this updated row that violates `CHECK`. The second statement shows that a proposal which is invalid on its own, such as `('PEN', -1)`, is rejected before PostgreSQL looks for a conflict: `CHECK` is tested on the proposed row as soon as the insert is attempted, so not even `DO NOTHING` can skip it.

```text
INSERT INTO demo_products AS current (code, price)
VALUES ('PEN', 1)
ON CONFLICT (code) DO UPDATE
SET price = current.price - 10;
ERROR:  new row for relation "demo_products" violates check constraint "demo_products_price_check"
DETAIL:  Failing row contains (PEN, -4.00).
INSERT INTO demo_products (code, price)
VALUES ('PEN', -1)
ON CONFLICT (code) DO NOTHING;
ERROR:  new row for relation "demo_products" violates check constraint "demo_products_price_check"
DETAIL:  Failing row contains (PEN, -1.00).
```

### Reduce the batch to one proposal per key before writing

If a file sends both PEN at 6 and PEN at 7 in the same `INSERT`, PostgreSQL always rejects it. The statement below reports `ON CONFLICT DO UPDATE command cannot affect row a second time` and cancels the whole statement, including the rows without duplicates. Both proposals target the same PEN row.

```sql
INSERT INTO demo_products (code, price)
VALUES ('PEN', 6), ('PEN', 7)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price;
```

Group the file by code first, detect duplicates and keep the record with the latest effective time if the business allows it. If the source supplies record versions, read the block below to prepare one proposal per code. This hypothetical import uses the highest version.

```sql
WITH import_rows(code, price, source_version) AS (
  VALUES ('PEN', 6, 10), ('PEN', 7, 11), ('BOOK', 9, 2)
)
SELECT DISTINCT ON (code) code, price, source_version
FROM import_rows
ORDER BY code, source_version DESC;
```

| code | price | source_version |
| --- | ---: | ---: |
| BOOK | 9 | 2 |
| PEN | 7 | 11 |

`DISTINCT ON (code)` keeps the first row per code in `ORDER BY`. If two rows share both the code and its version, verify that they agree or use an explicit business tie-breaker. Then pass only the two verified proposals to `INSERT ... SELECT`:

```sql
INSERT INTO demo_products AS current (code, price)
SELECT DISTINCT ON (code) code, price
FROM (
  VALUES ('PEN', 6, 10), ('PEN', 7, 11), ('BOOK', 9, 2)
) AS import_rows(code, price, source_version)
ORDER BY code, source_version DESC
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price
WHERE current.price IS DISTINCT FROM EXCLUDED.price
RETURNING code, price;
```

The table holds BOOK at 9 and PEN at 6. `RETURNING` gives one row, `PEN | 7.00`. BOOK at 9 matches the stored price, so it is skipped.

## ON CONFLICT DO NOTHING

### A repeated key can carry different data

After the blocks above, the table holds BOOK at 9 and PEN at 7. The file sends `('PEN', 8)`. Predict `RETURNING` and the read that follows.

```sql
INSERT INTO demo_products (code, price)
VALUES ('PEN', 8)
ON CONFLICT (code) DO NOTHING
RETURNING code, price;
SELECT code, price FROM demo_products ORDER BY code;
```

PostgreSQL finds PEN and skips the incoming row. `RETURNING` is empty and the `SELECT` still reads `BOOK | 9.00` and `PEN | 7.00`. This only establishes that the key existed. To tell an identical retry from a price correction, compare the stored and submitted prices or check the source version if it supplies one.

### A NULL key never conflicts

A `UNIQUE` constraint on a nullable column treats NULLs as distinct by default. So a row with a NULL key never conflicts, and `ON CONFLICT` cannot stop the duplicate. Predict the row count after sending the same product without a barcode twice.

```sql
CREATE TEMP TABLE demo_barcodes (
    barcode text UNIQUE,
    label text NOT NULL
);
INSERT INTO demo_barcodes VALUES (NULL, 'loose pen')
ON CONFLICT (barcode) DO NOTHING;
INSERT INTO demo_barcodes VALUES (NULL, 'loose pen')
ON CONFLICT (barcode) DO NOTHING;
SELECT count(*) AS rows FROM demo_barcodes;
```

Both statements insert, so `rows` is 2. To make NULL keys count as duplicates, declare the key column `NOT NULL`, or use `UNIQUE NULLS NOT DISTINCT` (available since PostgreSQL 15).

## Re-imports and concurrency

### Atomic is not the same as idempotent

When two sessions send `INSERT ... ON CONFLICT` for PEN at the same time under the default Read Committed isolation level, PostgreSQL guarantees that each statement either inserts or updates atomically, and neither gets a duplicate-key error. If the first session has just inserted PEN and not yet committed, the second waits. Once the first commits, the second takes the update path. Running a `SELECT` to check and then an `INSERT` has no such guarantee: both sessions can see “not there yet” and the second fails with `duplicate key`.

Atomic does not mean safe to retry. Try an increment instead of a target price. Stock starts at 5, a receipt adds 2, and then the same event is delivered again. Predict both `RETURNING` values.

```sql
CREATE TEMP TABLE demo_stock_levels (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_stock_levels VALUES ('PEN', 5);
-- First delivery
INSERT INTO demo_stock_levels AS current (code, quantity)
VALUES ('PEN', 2)
ON CONFLICT (code) DO UPDATE
SET quantity = current.quantity + EXCLUDED.quantity
RETURNING code, quantity;
-- The same event delivered again
INSERT INTO demo_stock_levels AS current (code, quantity)
VALUES ('PEN', 2)
ON CONFLICT (code) DO UPDATE
SET quantity = current.quantity + EXCLUDED.quantity
RETURNING code, quantity;
```

The first delivery returns `PEN | 7`, and the repeat returns `PEN | 9`, although the expected stock is 7. `SET quantity = current.quantity + EXCLUDED.quantity` adds to the stored value rather than setting a target, so each retry adds once more. Idempotence depends on the formula and the request's identity, not just on the presence of `ON CONFLICT`. Use the event ID to recognize the retry before applying the increment.

### A stale record arriving late

UPSERT also does not resolve an older source record that arrives after a newer one. The table below stores the source version as well. PEN is at version 11, price 7. A version 10 record at price 6 arrives late.

```sql
CREATE TEMP TABLE demo_synced_prices (
    code text PRIMARY KEY,
    price numeric(10, 2) NOT NULL CHECK (price >= 0),
    source_version integer NOT NULL
);
INSERT INTO demo_synced_prices VALUES ('PEN', 7, 11);
INSERT INTO demo_synced_prices AS current (code, price, source_version)
VALUES ('PEN', 6, 10)
ON CONFLICT (code) DO UPDATE
SET price = EXCLUDED.price,
    source_version = EXCLUDED.source_version
WHERE current.source_version < EXCLUDED.source_version
RETURNING code, price, source_version;
```

`current.source_version < EXCLUDED.source_version` is 11 < 10, which is false, so `RETURNING` is empty and the table keeps `PEN | 7.00 | 11`. Without this condition, the stale record would overwrite the newer price.

## Key takeaways

- The conflict target must match a unique index or unique constraint. If it does not, the statement fails. `DO UPDATE` requires a target, `DO NOTHING` does not.
- Each proposed row takes one of three paths: insert, update, or skip. Only the first two appear in `RETURNING`.
- One statement must not touch the same row twice. Deduplicate the input before writing.
- A NULL key on an ordinary `UNIQUE` column never conflicts.
- UPSERT is atomic under concurrency, but increments and late records need their own rules.

UPSERT is a deliberate conflict policy. Choose the key, the preferred source, and the retry behavior before choosing DO NOTHING or DO UPDATE.

## Further reading

[PostgreSQL 16: INSERT / ON CONFLICT](https://www.postgresql.org/docs/16/sql-insert.html#SQL-ON-CONFLICT)
