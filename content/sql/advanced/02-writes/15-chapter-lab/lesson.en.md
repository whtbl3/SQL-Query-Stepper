---
schema_version: 1
title: "Import an order batch"
description: "Insert a batch and inspect the values that defaults supply."
---

# Import an order batch

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

You have a two-order import and need to see both IDs and statuses after writing. One source row has a status. The other should receive the default.

## INSERT and RETURNING

### Insert two orders and read back their statuses

Insert both rows in one statement and put DEFAULT in the position for status on the second row. Predict order 102's status before running it.

```sql
CREATE TEMP TABLE lab_orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    status text NOT NULL DEFAULT 'placed'
);
INSERT INTO lab_orders (order_id, customer_id, status)
VALUES (101, 1, 'paid'), (102, 2, DEFAULT)
RETURNING order_id, status;
```

Order 101 returns paid and order 102 returns placed. Change 102 to 101 on an empty table and the whole statement is rejected because two rows use the same key. When importing from SELECT, preview the number and order of the selected columns before writing.

![Two IDs go through one INSERT. Order 102 obtains its status from the default.](/images/lessons/sql-advanced-15-chapter-lab.svg)

**Expected output**

| order_id | status |
| --- | --- |
| 101 | paid |
| 102 | placed |

## RETURNING and batch verification

### Distinguish this batch from the entire table

Write the two proposed rows on paper. Order 101 carries the supplied paid value. Order 102 uses the default because `DEFAULT` appears in its status position. Try substituting `NULL` for `DEFAULT` on a fresh scratch table. `NOT NULL` rejects the whole statement, including valid row 101. A `SELECT` after that error on the fresh table returns no rows under autocommit.

When moving to a file import, use `RETURNING` to record exactly which IDs this batch wrote. An unfiltered `SELECT` can include yesterday’s orders. Compare the returned IDs with the source, then try the duplicate-ID case on a fresh table to distinguish a key error from missing input.
