---
schema_version: 1
title: "CREATE TABLE, Constraints, ALTER, and DROP"
description: "Choose types and constraints, then trace the values PostgreSQL stores for one product."
---

# CREATE TABLE, Constraints, ALTER, and DROP

Before creating a product table, decide how the warehouse will identify a product, how you will represent money, and what should happen when a new product has no inventory yet.

Run the SQL blocks in order within one scratch PostgreSQL session so the later snapshot can read the temporary source table.

## CREATE TABLE

### Give each column a type and a rule

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    code text NOT NULL UNIQUE,
    unit_price numeric(10, 2) NOT NULL CHECK (unit_price >= 0),
    stock_quantity integer NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0)
);
```

`product_id` identifies the row. A warehouse code also needs to be present and unique. A row with a new internal ID must still be rejected if it reuses the code `PEN`. `numeric(10, 2)` represents decimal prices with two fractional digits, and `CHECK` separately rejects negative values. Stock counts use integers. A default of zero lets an insert omit the quantity for a new product.

The type is the first layer: it decides what a value is stored as, or raises an error when the value cannot be represented. The constraints are the second layer: they decide whether a value of that type is accepted.

`CHECK` rejects a row only when its expression is FALSE. Without `NOT NULL`, a `NULL` price makes `NULL >= 0` UNKNOWN, and the CHECK lets it through. That is why `unit_price` needs its own `NOT NULL` next to the CHECK. Likewise, the primary key only blocks a duplicate `product_id`. A row `(2, 'PEN', …)` has a new internal ID, so it passes the primary key, and it is the `UNIQUE` rule on `code` that blocks it.

## INSERT

### Watch the default fill an omitted column

Predict what the fourth column will contain. The INSERT below supplies only three columns.

```sql
INSERT INTO demo_products (product_id, code, unit_price)
VALUES (1, 'PEN', 5.00);
SELECT product_id, code, unit_price, stock_quantity
FROM demo_products;
```

The row is `(1, PEN, 5.00, 0)`. Omitting stock quantity invokes its default. If the statement names the column and sends `NULL`, that is an explicit value. `DEFAULT` applies only when the column is absent, so it does not replace this `NULL`, and the `NOT NULL` rule rejects it.

The table below tries each input on `demo_products` while it holds only PEN. Each attempt is `INSERT INTO demo_products (product_id, code, unit_price) VALUES …`; the `NULL` stock attempt adds `stock_quantity` to the column list. Before reading the last column, guess which rule decides each row.

| Input tried | Deciding rule | Result on PostgreSQL 16 |
| --- | --- | --- |
| `(1, 'PEN', 5.00)`, stock omitted | `DEFAULT 0` | Accepted, reads back as `(1, PEN, 5.00, 0)` |
| `(2, 'PEN', 7.00)` | `UNIQUE` on `code` | `duplicate key value violates unique constraint "demo_products_code_key"` |
| `(2, 'INK', 7.00, NULL)` | `NOT NULL` on `stock_quantity` | `null value in column "stock_quantity" of relation "demo_products" violates not-null constraint` |
| `(2, 'INK', NULL)` | `NOT NULL` on `unit_price` | `null value in column "unit_price" of relation "demo_products" violates not-null constraint` |
| `(2, 'INK', -1)` | `CHECK (unit_price >= 0)` | `new row for relation "demo_products" violates check constraint "demo_products_unit_price_check"` |
| `(2, 'INK', 100000000.00)` | Type `numeric(10, 2)` | `numeric field overflow` |

The last row stops at the type layer. `numeric(10, 2)` has 10 digits, 2 of them after the decimal point, so only 8 digits remain for the integer part and the price must be below 10^8. A value that cannot be converted to the column type never reaches the constraint checks. Each failing statement is cancelled completely, so after the five attempts the table still holds only the PEN row.

![The same table receives two writes. A valid price and omitted stock yield a row with default stock zero. A negative price fails the price check.](/images/lessons/sql-advanced-02-create-table.svg)

## Data types and CHECK

### Try a price with an extra digit and an empty code

The import sends a price of 5.235. Stored as numeric(10, 2), it rounds to 5.24. The postal code '00123' should keep all five characters. Casting it to integer produces 123 and loses the leading zeroes. This query puts both changes side by side.

```sql
SELECT 5.235::numeric(10, 2) AS saved_price,
       '00123'::text AS postal_code,
       '00123'::integer AS postal_code_as_number,
       ''::text IS NULL AS empty_is_null;
```

| saved_price | postal_code | postal_code_as_number | empty_is_null |
| ---: | --- | ---: | --- |
| 5.24 | 00123 | 123 | false |

The last expression checks a common import mistake. An empty string differs from NULL, so it passes NOT NULL. If the store also rejects codes made entirely of spaces, use CHECK (btrim(code) <> '') alongside NOT NULL. 'PEN' passes because letters remain after trimming. '   ' becomes empty and fails.

## CREATE TABLE AS

### Take a product snapshot for reconciliation

Suppose you want to keep prices and stock levels as they stand at the start of reconciliation. demo_products contains PEN at 5.00 with zero stock from the earlier INSERT. Create a temporary table from that SELECT and read back the copied row.

```sql
CREATE TEMP TABLE demo_product_snapshot AS
SELECT product_id, code, unit_price, stock_quantity
FROM demo_products;

SELECT product_id, code, unit_price, stock_quantity
FROM demo_product_snapshot
ORDER BY product_id;
```

The new table contains exactly (1, 'PEN', 5.00, 0). That zero is a **copied value** from the PEN row. To find out whether the new table has a zero default, insert a product without its stock quantity. Run both statements below in the same session and compare the returned values for BOOK.

```sql
INSERT INTO demo_products (product_id, code, unit_price)
VALUES (2, 'BOOK', 12.00)
RETURNING stock_quantity;

INSERT INTO demo_product_snapshot (product_id, code, unit_price)
VALUES (2, 'BOOK', 12.00)
RETURNING stock_quantity;
```

| Destination for BOOK | stock_quantity |
| --- | --- |
| demo_products | 0 |
| demo_product_snapshot | NULL |

The source has a zero default. The snapshot has the same column without that default or the NOT NULL rule. Next try lowering the BOOK price to -1. The UPDATE below succeeds on the snapshot. Point the same command at demo_products and its CHECK rejects the change, leaving BOOK at 12.00 there. The SELECT does not recreate the source primary key or indexes either. If the snapshot will receive later imports, inspect the rules those writes depend on.

```sql
UPDATE demo_product_snapshot
SET unit_price = -1
WHERE product_id = 2
RETURNING product_id, unit_price, stock_quantity;
```

| product_id | unit_price | stock_quantity |
| ---: | ---: | --- |
| 2 | -1.00 | NULL |

The snapshot accepts -1.00 because it has no CHECK. Stock is still `NULL`, as it was when BOOK went into the snapshot in the table above.

## ALTER TABLE and DROP TABLE

### Add a currency and remove the reconciliation snapshot

The prices for PEN and BOOK are in VND. Before adding a required currency column, decide what both existing products should receive. Try the change on `demo_products`, which now holds PEN and BOOK. Before running it, predict: if you drop `DEFAULT 'VND'` from the `ALTER`, what would the two existing rows receive? The first SELECT reads the new values. The metadata query inspects the column definition in this session's temporary schema.

```sql
ALTER TABLE demo_products ADD COLUMN currency_code text NOT NULL DEFAULT 'VND';

SELECT code, currency_code FROM demo_products ORDER BY code;

SELECT column_name, is_nullable
FROM information_schema.columns
WHERE table_name = 'demo_products'
  AND column_name = 'currency_code'
  AND table_schema = (SELECT nspname FROM pg_namespace WHERE oid = pg_my_temp_schema());

DROP TABLE demo_product_snapshot;
```

The data query returns BOOK and PEN, both with VND. The metadata query returns one row, `currency_code | NO`, confirming that the column is required. The default also applies to future inserts that omit the currency column. Pick it only if it suits both the existing records and the future input.

Without `DEFAULT 'VND'`, PEN and BOOK would receive `NULL` in the new column. The `NOT NULL` rule does not allow that, so the whole `ALTER` fails with `column "currency_code" of relation "demo_products" contains null values`. The table stays as it was, with no new column. On a table that already has rows, a required column needs a `DEFAULT`, or you add it as nullable, fill in the values, and only then set `NOT NULL`.

The last statement drops the **snapshot table** and its rows. `demo_products` still holds both products. With no option written, `DROP TABLE` uses `RESTRICT`. If a view or another table's foreign key depends on the table, the command fails with `cannot drop table … because other objects depend on it` and drops nothing. `CASCADE` also drops the dependent view or the foreign-key constraint that points at the table. Identify which objects use the table before considering `CASCADE`.

Review how a column references another table in [Tables, keys, and relationships](/#/lesson/basic-02/learn). [Reading database metadata](/#/lesson/advanced-36/learn) explains how to find the columns of an unfamiliar table.

## Recap

Read a table definition through test inputs: a missing column, NULL, a negative price, a duplicate code and a price that is too large. For each input, name the exact rule that accepts or rejects it. That is how you check that a design can be enforced.

- Missing column: `DEFAULT` fills the value. Explicit `NULL`: `NOT NULL` blocks it, while `CHECK` alone lets it through because the expression is UNKNOWN.
- Negative price: `CHECK` blocks it. Duplicate code: `UNIQUE` blocks it even with a new primary key. Price too large: the `numeric(10, 2)` type raises `numeric field overflow`.
- `CREATE TABLE AS` copies only data and types, not `DEFAULT`, `NOT NULL`, `CHECK` or keys.
- Adding a `NOT NULL` column to a table that already has rows needs a `DEFAULT`. `DROP TABLE` defaults to `RESTRICT`.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/ddl.html)
