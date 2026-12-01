---
schema_version: 1
title: "DELETE, TRUNCATE, and the meaning of removal"
description: "Choose the records to remove and follow what happens when a transaction rolls back."
---

# DELETE, TRUNCATE, and the meaning of removal

One order is a draft and another has been paid. The first task is to remove only the identified draft. The second task is to empty a separate import queue.

## DELETE and RETURNING

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL
);
INSERT INTO demo_orders VALUES (101, 'draft'), (102, 'paid');
DELETE FROM demo_orders
WHERE order_id = 101 AND status = 'draft'
RETURNING order_id, status;
```

Order 101 passes both the ID and draft checks. The deleted row appears in RETURNING. Order 102 stays. If order 101 is paid when the statement executes, it fails the status predicate and RETURNING is empty, even though the ID still matches.

![Draft order 101 passes the filter and appears in DELETE output. Order 102 remains in the table.](/images/lessons/sql-advanced-09-delete-truncate.svg)

## TRUNCATE in a transaction

Run the setup, then run the second block in the same PostgreSQL session. Predict both counts before trying it.

```sql
CREATE TEMP TABLE demo_import_queue (order_id integer PRIMARY KEY);
INSERT INTO demo_import_queue VALUES (101), (102);
```

```sql
BEGIN;
TRUNCATE TABLE demo_import_queue;
SELECT COUNT(*) AS during_transaction FROM demo_import_queue;
ROLLBACK;
SELECT COUNT(*) AS after_rollback FROM demo_import_queue;
```

The first count is zero because TRUNCATE empties the table. The second is two because the rollback restores the rows. For a temporary import queue, treating all rows as one unit can match the task. Removing a particular order still requires the row-level conditions of DELETE.

If cancelling a real order must preserve its audit history, change its status instead. For dependent rows, inspect the foreign-key deletion policy before deciding what should happen.

## DELETE and TRUNCATE

### Separate the removed rows from the rows left behind

After `DELETE`, there are two results to read. `RETURNING` identifies what just left the table. A later `SELECT` shows what remains. Here `RETURNING` displays order 101 in draft status. The following read finds only order 102, because the filter never selected the paid order. Seeing ID 101 in the delete result is evidence of the removed row.

Now consider an import queue that can be rebuilt from a file. If every row from a test run should go, `TRUNCATE` acts on the entire table. Change the request to removing only failed imports. First identify a rule that selects those failures, verify the selected row count, and then delete with that predicate. Both statements can have the same visible result only when the requested scope covers the whole table.

If staff will later ask who canceled an order, decide what the report needs to distinguish next week. A deleted order no longer provides a row for the report. An order marked canceled still has its ID and can keep a cancellation time. Decide which operation matches the information the system needs after the action.

Order 101 is a draft. If support must look up why it was canceled, an `UPDATE` can retain (101, 'cancelled') and record the cancellation time. `DELETE` removes row 101 from later reads. If payment P7 references it, a `NO ACTION` foreign key can also block the delete. Consider both the order record and the data that relies on it.

Suppose payment P7 references order 101. With `NO ACTION`, both remain because deletion fails. With `CASCADE` on that foreign key, deleting 101 deletes P7 as well. Updating 101 to cancelled preserves both IDs. Choose the action using the rules for keeping payment records.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/dml.html)
