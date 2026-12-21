---
schema_version: 1
title: "SAVEPOINT, row locks, and concurrent transactions"
description: "Follow a partial rollback, see one session wait for another, and compare two reading snapshots."
---

# SAVEPOINT, row locks, and concurrent transactions

Two buyers want the last item. Put the “stock is still available” check in the statement that reduces it. That gives PostgreSQL a condition to evaluate when the row can actually be updated.

![In either alternative, B waits on the same lock. When A ends, B evaluates its predicate on the row it can update.](/images/lessons/sql-advanced-24-savepoints-locking.svg)

## Conditional UPDATE

```sql
CREATE TEMP TABLE demo_stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_stock VALUES ('PEN', 1);
UPDATE demo_stock
SET quantity = quantity - 1
WHERE code = 'PEN' AND quantity >= 1
RETURNING code, quantity;
```

The first execution changes 1 to 0 and returns that row. A second execution after the change sees no qualifying row. `RETURNING` gives the application a clear way to distinguish reserving an item from merely executing valid SQL.

## SAVEPOINT

Suppose the buyer wants a pen and an optional book, then changes their mind about the book. Keep the pen reservation and undo the second update.

```sql
CREATE TEMP TABLE demo_cart_stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_cart_stock VALUES ('PEN', 1), ('BOOK', 1);
BEGIN;
UPDATE demo_cart_stock SET quantity = quantity - 1 WHERE code = 'PEN';
SAVEPOINT before_optional_item;
UPDATE demo_cart_stock SET quantity = quantity - 1 WHERE code = 'BOOK';
ROLLBACK TO SAVEPOINT before_optional_item;
COMMIT;
SELECT code, quantity FROM demo_cart_stock ORDER BY code;
```

At the savepoint, PEN is 0 and BOOK is 1. Rolling back to it restores BOOK to 1 and leaves the earlier reduction of PEN in the open transaction. COMMIT then confirms what remains.

## SELECT FOR UPDATE

### See a second session wait for the last item

Open two independent connections, A and B, to the same scratch PostgreSQL database. Run this setup in A and commit it before continuing if your client uses manual commits. Both sessions need to see one shared table.

```sql
CREATE SCHEMA chalkline_lock_lab;
CREATE TABLE chalkline_lock_lab.stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO chalkline_lock_lab.stock VALUES ('PEN', 1), ('BOOK', 1);
```

In A, start the transaction below and leave it open. The locking read finds quantity 1. The update changes it to 0 within A's transaction.

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
SELECT quantity FROM chalkline_lock_lab.stock WHERE code = 'PEN' FOR UPDATE;
UPDATE chalkline_lock_lab.stock SET quantity = quantity - 1 WHERE code = 'PEN';
```

In B, run the block below. The regular read sees the committed quantity 1. The update waits for A to finish.

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
SELECT quantity FROM chalkline_lock_lab.stock WHERE code = 'PEN';
UPDATE chalkline_lock_lab.stock SET quantity = quantity - 1
WHERE code = 'PEN' AND quantity >= 1
RETURNING quantity;
```

Return to A and run COMMIT. B now checks the condition on the new row version. Quantity is 0, so B updates no rows and RETURNING is empty. Commit B. If A rolls back instead in a fresh run, B can update the row from 1 to 0. Predict B's output before ending A each time.

## Deadlock

A can hold PEN while B holds BOOK. A then waits for BOOK and B waits for PEN. The two-way wait is a deadlock, and PostgreSQL aborts one transaction. Consistently taking locks in the same order helps avoid that cycle. An aborted operation needs to start again from the beginning.

| Turn | Session A | Session B |
| --- | --- | --- |
| 1 | Holds PEN | Holds BOOK |
| 2 | Requests BOOK and waits for B | Still holds BOOK |
| 3 | Still waits for BOOK | Requests PEN and waits for A |

At turn 2, B can still finish and let A continue. The cycle forms only at turn 3. If both sessions acquire BOOK first, the second waits before it has a chance to take PEN and block the first session in return.

## READ COMMITTED and REPEATABLE READ

Reset PEN to 1 after ending both transactions. In A, begin and do a regular SELECT. In B, change PEN to 0 and commit. In A, read again before ending its transaction.

| A's isolation level | First read | Second read |
| --- | ---: | ---: |
| READ COMMITTED | 1 | 0 |
| REPEATABLE READ | 1 | 1 |

Read Committed gives the second statement a fresh snapshot. Repeatable Read keeps the snapshot established by the first read in this experiment. Repeat from the same starting data to compare the two. Serializable also requires successfully committed transactions to agree with some serial order. If PostgreSQL reports a serialization failure, retry the whole transaction from a fresh state.

End the transactions in both sessions before cleaning up the scratch objects.

```sql
DROP TABLE chalkline_lock_lab.stock;
DROP SCHEMA chalkline_lock_lab;
```

## SELECT FOR UPDATE and data visibility

### Track B’s read and write separately

Put yourself in B after A decrements stock but before it commits. B’s plain `SELECT` reads the committed value 1. That answers the read at that moment and does not reserve inventory. When B reaches `UPDATE`, the write needs the row A holds, so B waits. Predict the `RETURNING` output under each of A’s two endings in the diagram.

When A commits, the predicate is checked against stock 0 and B updates no row. When A rolls back, stock remains 1, letting B update and return 0. An earlier `SELECT` showing 1 is not a reservation. Keep the inventory condition in the write and check the affected rows. When the decision spans several reads and writes, the `SELECT` FOR `UPDATE` exercise shows where to acquire the lock before deciding.

## Further reading

[PostgreSQL 16: Explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html)

[PostgreSQL 16: Transaction isolation](https://www.postgresql.org/docs/16/transaction-iso.html)
