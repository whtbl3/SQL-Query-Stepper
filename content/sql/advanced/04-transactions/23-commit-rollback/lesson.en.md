---
schema_version: 1
title: "Transaction Basics with BEGIN, COMMIT, and ROLLBACK"
description: "Observe a session's own update and follow the transaction to its final state."
---

# Transaction Basics with BEGIN, COMMIT, and ROLLBACK

Stock begins at three. After the update you will read it twice, first inside the transaction and then after rollback. Predict both values before running the blocks.

## BEGIN and ROLLBACK

Run the setup first, then continue in the same session.

```sql
CREATE TEMP TABLE demo_stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_stock VALUES ('PEN', 3);
```

![The first lane shows a valid write followed by rollback. The second attempts a value rejected by CHECK, so the failed transaction needs to end.](/images/lessons/sql-advanced-23-commit-rollback.svg)

```sql
BEGIN;
UPDATE demo_stock SET quantity = quantity - 2 WHERE code = 'PEN';
SELECT quantity FROM demo_stock WHERE code = 'PEN';
ROLLBACK;
SELECT quantity FROM demo_stock WHERE code = 'PEN';
```

The first SELECT returns 1 because the session can read its own change. ROLLBACK cancels the update and the next SELECT returns 3. Replace rollback with commit in a fresh copy of the example and both reads return 1. If you repeat this experiment on a shared table, a different Read Committed session sees the previously committed value while the update remains open.

The same UPDATE moves stock from 3 to 1. Predict what a read after the transaction will show on each branch.

![Stock starts at 3, then UPDATE moves it to 1. COMMIT retains 1. ROLLBACK restores 3.](/images/lessons/sql-transaction-outcomes.svg)

Read 1 in the middle while the transaction is open. COMMIT keeps the recorded value and ROLLBACK cancels the change, restoring 3. The branches represent separate runs from the same starting balance.

## ACID

### Follow the four guarantees through one reservation

Put the inventory deduction and reservation record inside one transaction and rollback discards both. That is atomicity. The `CHECK (quantity >= 0)` rule still applies to the deduction, illustrating how constraints preserve valid states (consistency). Another Read Committed session cannot see the uncommitted value 1, illustrating isolation. After PostgreSQL acknowledges COMMIT under normal durability settings, it can recover the committed change after a restart (durability).

Now follow the other branch: the request asks for five pens when only three are available. Predict the new quantity and decide how the transaction should end.

## A failed statement inside a transaction

### Follow a rejected write

Try subtracting five instead of two. The new value would be −2, so the `CHECK (quantity >= 0)` constraint rejects the `UPDATE`. Predict the response to the `SELECT` and to the `COMMIT` that follow it. The block below is a psql session transcript on PostgreSQL 16: each statement is followed by the server's response. To try it yourself, run the statements one at a time in the session that has `demo_stock`.

```text
BEGIN;
BEGIN
UPDATE demo_stock SET quantity = quantity - 5 WHERE code = 'PEN';
ERROR:  new row for relation "demo_stock" violates check constraint "demo_stock_quantity_check"
DETAIL:  Failing row contains (PEN, -2).
SELECT quantity FROM demo_stock WHERE code = 'PEN';
ERROR:  current transaction is aborted, commands ignored until end of transaction block
COMMIT;
ROLLBACK
SELECT quantity FROM demo_stock WHERE code = 'PEN';
 quantity
----------
        3
(1 row)
```

Trace each statement:

- `UPDATE` computes the new row `(PEN, -2)`. That row violates `demo_stock_quantity_check`, the name PostgreSQL generated for the CHECK constraint on `quantity`, so the statement is cancelled.
- From that point the transaction is aborted. PostgreSQL rejects every later statement, even a harmless `SELECT`, with `current transaction is aborted, commands ignored until end of transaction block`. That message is a consequence. To find where the problem started, go back to the first error on the update instead of changing the `SELECT`.
- A `COMMIT` sent to an aborted transaction commits nothing. PostgreSQL performs a rollback and returns the tag `ROLLBACK`. The `COMMIT` itself raises no error, so an application that only checks for errors will believe the change was saved. Handle the error from the earlier statement or read the returned tag.
- The transaction has ended, so the final `SELECT` reads the committed value 3 again.

The clear way to end is to send `ROLLBACK` as soon as an error arrives. If the transaction set a savepoint before the failing statement, it can return to that savepoint and keep the valid earlier work when the business rules allow it to continue, as shown in the [supplementary lesson on SAVEPOINT](/#/lesson/advanced-24/learn).

## Checking the row count is part of the success path

An UPDATE that affects zero rows can be a business failure even without an exception. Distinguish “the database accepted the statement” from “every step of the request happened”. When an operation needs exactly one row, check RETURNING or the affected row count before committing.

With PEN stock at 3, add the condition `quantity >= 5` to an attempt to reserve 5:

```sql
UPDATE demo_stock
SET quantity = quantity - 5
WHERE code = 'PEN' AND quantity >= 5
RETURNING quantity;
```

```text
 quantity
----------
(0 rows)

UPDATE 0
```

No row satisfies `WHERE`, so `RETURNING` is empty, the tag is `UPDATE 0` and there is no error. Stock is still 3 and the transaction, if one is open, remains usable. This differs from writing a negative value and failing `CHECK`. In either case, the application must not record a five-unit reservation because the stock was never set aside. On zero rows, the application has to send `ROLLBACK` itself instead of continuing to `COMMIT`.

## Autocommit and the BEGIN boundary

### Set the rollback boundary before the operation

PostgreSQL 16's default: a statement sent outside a `BEGIN` block runs as its own implicit transaction and commits automatically when it succeeds. psql behaves the same way by default (its `AUTOCOMMIT` variable is `on`). The blocks at the start of the lesson rely on this: `CREATE TEMP TABLE` and `INSERT` run before `BEGIN`, so the balance of 3 is committed before the transaction opens.

A failing statement under autocommit is still cancelled as a whole: if an `UPDATE` changes several rows and only one violates `CHECK`, no row changes. No aborted state lingers, because the implicit transaction ends with the failed statement:

```text
UPDATE demo_stock SET quantity = quantity - 5 WHERE code = 'PEN';
ERROR:  new row for relation "demo_stock" violates check constraint "demo_stock_quantity_check"
DETAIL:  Failing row contains (PEN, -2).
SELECT quantity FROM demo_stock WHERE code = 'PEN';
 quantity
----------
        3
(1 row)
```

The other side is that an autocommitted statement leaves nothing to undo. Stock is now 3. The block below creates a log table, subtracts 2 under autocommit, and only then runs `BEGIN` to write the log. Suppose the logging step fails in the application and the application sends `ROLLBACK`. Predict the stock and the number of log rows.

```sql
CREATE TEMP TABLE demo_stock_log (
    code text NOT NULL,
    change integer NOT NULL
);
UPDATE demo_stock SET quantity = quantity - 2 WHERE code = 'PEN';
BEGIN;
INSERT INTO demo_stock_log VALUES ('PEN', -2);
ROLLBACK;
SELECT quantity FROM demo_stock WHERE code = 'PEN';
SELECT count(*) AS log_rows FROM demo_stock_log;
```

Write out the statement sequence and mark a boundary after each statement. `UPDATE` commits as soon as it finishes, moving stock from 3 to 1. `BEGIN` opens a transaction that wraps only the `INSERT`. `ROLLBACK` discards the log row but cannot reach the committed deduction. The two reads return `quantity` 1 and `log_rows` 0: stock went down with no log entry. Sending another `ROLLBACK` now only produces `WARNING:  there is no transaction in progress` and changes nothing.

If both changes must survive together, `BEGIN` belongs before both. The block below resets stock to 3 and repeats the work with the right boundary:

```sql
UPDATE demo_stock SET quantity = 3 WHERE code = 'PEN';
BEGIN;
UPDATE demo_stock SET quantity = quantity - 2 WHERE code = 'PEN';
INSERT INTO demo_stock_log VALUES ('PEN', -2);
ROLLBACK;
SELECT quantity FROM demo_stock WHERE code = 'PEN';
SELECT count(*) AS log_rows FROM demo_stock_log;
```

This time `ROLLBACK` discards both changes: `quantity` returns to 3 and `log_rows` stays 0. An application driver can manage the boundary differently from psql, for example by sending `BEGIN` before the first statement on its own. Know which mode your tool or driver uses before relying on rollback.

## Key takeaways

- Inside `BEGIN`, a session reads its own changes. `COMMIT` keeps them, `ROLLBACK` discards them, and another Read Committed session sees only committed values.
- Without `BEGIN`, each statement is its own transaction. A failing statement is cancelled as a whole, a successful one is already committed, and a later `ROLLBACK` cannot undo it.
- After an error inside a transaction, every later statement is rejected until the transaction ends. A `COMMIT` sent then is really a `ROLLBACK`.
- `UPDATE 0` is not an error. Check the row count or `RETURNING` before committing.

Draw both the failure path and the success path. Each path must end the transaction explicitly, leave the right final state, and never let the caller mistake a half-finished task for success.

## Further reading

[PostgreSQL 16: Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) · [COMMIT](https://www.postgresql.org/docs/16/sql-commit.html)
