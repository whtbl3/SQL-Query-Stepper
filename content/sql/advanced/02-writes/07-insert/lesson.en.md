---
schema_version: 1
title: "INSERT and the source of new rows"
description: "Trace how values and defaults map to columns and how a statement reports inserted rows."
---

# INSERT and the source of new rows

The shop is importing two orders. It has a note for 101 and no note for 102. Neither input supplies a status. Check which columns the importer sends before predicting which values the database will store.

## INSERT and RETURNING

### Read back the status when the import leaves it out

The pair `(102, NULL)` maps to `order_id` and `note` in that order. The missing `status` column is different from the explicit `NULL` note. Predict both before running the statement.

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL DEFAULT 'placed',
    note text
);
INSERT INTO demo_orders (order_id, note)
VALUES (101, 'Gift'), (102, NULL)
RETURNING order_id, status, note;
```

Both orders get `status = 'placed'` from the default. Order 102 has a null note because the input explicitly supplies one. If you change the target list to `(note, order_id)`, swap the values in each pair as well.

![The notes differ, but both orders omit status and get the same default.](/images/lessons/sql-advanced-07-insert.svg)

| order_id | status | note |
| ---: | --- | --- |
| 101 | placed | Gift |
| 102 | placed | NULL |

## Multi-row INSERT

### Check what survives a duplicate ID

Order 101 is now stored. The next batch submits fresh ID 103 followed by the existing 101. A single `INSERT` with both rows fails on 101, and a later `SELECT` finds no 103. If the writes run separately in autocommit, the successful insert of 103 is already committed when the insert of 101 fails.

## INSERT ... SELECT

### Match the source columns by position

Start with the two rows from the incoming file. The `SELECT` returns `order_id` followed by `note`, the same order as the target column list.

```sql
INSERT INTO demo_orders (order_id, note)
SELECT incoming.order_id, incoming.note
FROM (VALUES (104, 'Pickup'), (105, NULL)) AS incoming(order_id, note)
RETURNING order_id, status, note;
```

Both new rows get status `placed`. The note for 105 stays null. On a file with two numeric columns, swapping them can be type-correct while changing which values are stored as IDs. Preview the source result with named columns before running the write.

## Retrying an import

The file is sent again with order 104 and the note Pickup. If the loader keeps the source ID, the retry encounters the same 104 key. If it discards that ID and generates a new one on each run, it can store the same purchase under another key. The stable source ID lets you recognize that both attempts refer to the same order.

## Further reading

[PostgreSQL 16: Data manipulation](https://www.postgresql.org/docs/16/dml.html)
