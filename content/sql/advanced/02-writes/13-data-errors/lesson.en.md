---
schema_version: 1
title: "Read data errors before fixing them"
description: "Tie each rejected row to the constraint that explains the rejection."
---

# Read data errors before fixing them

Start with a valid product. Change one input at a time to learn which rule rejects the resulting row.

## PRIMARY KEY, UNIQUE, NOT NULL, and CHECK

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    code text NOT NULL UNIQUE,
    quantity integer CONSTRAINT quantity_nonnegative CHECK (quantity >= 0)
);
INSERT INTO demo_products VALUES (1, 'PEN', 2);
```

Reusing product ID 1 with code BOOK reaches the primary-key check. Reusing code PEN with a fresh ID reaches the unique check. A missing code reaches NOT NULL. A new code and ID with quantity −1 isolate the named check `quantity_nonnegative`.

![Once (1, PEN, 2) exists, the product ID and stock code can both cause a uniqueness error. The constraint identifies which value to trace.](/images/lessons/sql-advanced-13-data-errors.svg)

## From an error to a correction

The file retries `(1, 'PEN', 2)`, which exactly matches the stored row. If it is the same request, verify that using the request ID. In contrast, `(2, 'PEN', 2)` assigns one warehouse code to two product IDs. Check the source product records before changing either identifier.

For `(2, 'BOOK', -1)`, the incoming value might be a stock adjustment of minus one, while `quantity` stores the balance. With three units on hand, the balance after that adjustment is two. Write the resulting balance while preserving the nonnegative check.

## SQLSTATE and constraint names

### Choose the response that fits each rejected row

Keep the stored row (1, PEN, 2) and try each proposed row separately. Row (2, PEN, 2) has a fresh internal ID but a reused stock code. Row (2, BOOK, -1) passes uniqueness and fails the nonnegative quantity rule. Both uniqueness constraints can report SQLSTATE 23505, so use the constraint name to identify the field involved. Compare input and stored rows before treating a duplicate as a safe retry.

After a failed write inside a transaction, the next command can report that the transaction is aborted. Trace back to the first 23505, 23514 or 23502 before changing input. To continue an optional part of the same transaction, place a `SAVEPOINT` before that part and roll back to it. Retry the entire transaction when the whole batch must succeed together.

Inside a transaction, inserting (2, 'BOOK', -1) fails the quantity check. A `SELECT` in that same transaction then reports an aborted transaction. The `SELECT` itself is valid. Execute `ROLLBACK` and rerun the same read to see the original PEN row. In the log, start with the failed BOOK insert.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/ddl.html)
