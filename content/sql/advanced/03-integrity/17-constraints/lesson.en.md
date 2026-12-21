---
schema_version: 1
title: "NOT NULL, UNIQUE, DEFAULT, and CHECK"
description: "Use the rule on each row to explain why a write passes or fails."
---

# NOT NULL, UNIQUE, DEFAULT, and CHECK

The warehouse has ten pens, with three already reserved. Predict whether changing quantity to two can succeed while reserved stays at three.

## CHECK, NOT NULL, and DEFAULT

```sql
CREATE TEMP TABLE demo_stock (
    product_code text PRIMARY KEY,
    quantity integer NOT NULL DEFAULT 0,
    reserved integer NOT NULL DEFAULT 0,
    CONSTRAINT valid_stock CHECK (
        quantity >= 0 AND reserved >= 0 AND reserved <= quantity
    )
);
INSERT INTO demo_stock (product_code, quantity, reserved)
VALUES ('PEN', 10, 3);
```

Both values would still be nonnegative. The last condition, `reserved <= quantity`, would fail. This shows why the constraint compares the two values within the same row. Omitting both numeric columns on a new product uses zero for each. Explicit NULL instead reaches the separate NOT NULL rule.

![When quantity drops to 2, both values are nonnegative but reserved stock exceeds what is available.](/images/lessons/sql-advanced-17-constraints.svg)

## CHECK and missing input

When a CHECK expression returns unknown because of NULL, that alone does not reject the row. Use NOT NULL when the value is required. Similarly, consider the intended behavior for missing values in a unique key. PostgreSQL normally treats NULLs as distinct for uniqueness. `NULLS NOT DISTINCT` is available when missing values should conflict.

The stock constraint is about one row. A rule involving totals across several rows needs a design that addresses concurrent writes, not merely a different expression on this row.

Put two proposed PEN updates side by side. Setting reserved to 12 with quantity 10 makes 12 <= 10 false and fails `CHECK`. A null reserved count makes the comparison unknown. Without `NOT NULL`, that `CHECK` can allow the second row. The two constraints rule out distinct cases: a known excess and an unknown reserved count.

## CHECK and NOT NULL

### Use one row to separate a cross-column rule from missing input

The PEN row holds two stock measures for a single product. Checking quantity >= 0 and reserved >= 0 alone accepts (2, 3). Add reserved <= quantity to enforce their relationship. Mark each expression true or false for (10, 3) and (2, 3), then explain why only one row can be stored.

If reserved is `NULL`, reserved <= quantity is unknown. `CHECK` rejects false and can allow unknown. `NOT NULL` requires an actual value. For a cross-row rule, such as one active manager per store, choose a key or another mechanism appropriate for the set of rows. A same-row comparison cannot count the surrounding records.

Customers 1 and 2 have not supplied email. A default `UNIQUE`(email) rule still permits both nulls. Once customer 1 stores a@example.test, customer 2’s attempt to store the same address fails. Requiring every profile to supply an email is a separate `NOT NULL` rule.

A store has two manager assignments, both active. Each row is valid when it is inspected alone. The one-active-manager rule must compare assignments sharing a `store_id`. A PostgreSQL unique index on `store_id` restricted by `WHERE` active can reject the second active row while retaining inactive history rows.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/ddl-constraints.html)
