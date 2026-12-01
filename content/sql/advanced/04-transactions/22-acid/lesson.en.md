---
schema_version: 1
title: "Transactions and atomicity"
description: "Trace a transfer through COMMIT or ROLLBACK and identify the business conditions for success."
---

# Transactions and atomicity

A has 100, and B has 20. Moving 30 should leave A with 70 and B with 50. Track both accounts after each statement.

## BEGIN and COMMIT

```sql
CREATE TEMP TABLE demo_accounts (
    account_id integer PRIMARY KEY,
    balance numeric(10, 2) NOT NULL CHECK (balance >= 0)
);
INSERT INTO demo_accounts VALUES (1, 100), (2, 20);
BEGIN;
UPDATE demo_accounts SET balance = balance - 30 WHERE account_id = 1;
UPDATE demo_accounts SET balance = balance + 30 WHERE account_id = 2;
COMMIT;
SELECT * FROM demo_accounts ORDER BY account_id;
```

After the debit, the current session sees 70 and 20. After the credit, it sees 70 and 50. COMMIT confirms both changes. Replace COMMIT with ROLLBACK and the final read shows 100 and 20.

![The total remains 120 and each balance changes in its required direction.](/images/lessons/sql-advanced-22-acid.svg)

## ACID through the transfer

Atomicity lets the application undo the debit and credit as a unit. Consistency depends on the rules you enforce. The example checks nonnegative balances, and the application still needs to enforce that the transfer reaches both accounts. Isolation governs concurrent visibility. On a shared table, another Read Committed session reading before commit sees the previously committed balances. Durability concerns recovery after commit on persistent tables under the relevant write configuration. The temporary table in the example is for the single-session exercise.

If B is missing, the credit can update zero rows without an SQL error. Check whether each statement affected its intended account before committing. If the credit did not happen, roll back to restore A.

| Property | On the same transfer of 30 from A to B |
| --- | --- |
| Atomicity | If crediting B fails, rollback restores A and B to 100 and 20. |
| Consistency | Debiting 130 from balance 100 yields -30, violating the nonnegative rule. |
| Isolation | A Read Committed reader sees 100 and 20 before the transfer commits. |
| Durability | A successful commit preserves the resulting 70 and 50, including after normal recovery. |

## ACID and transaction success criteria

### Check individual balances before relying on their sum

Use three checks after the transfer. A must drop from 100 to 70, B must increase from 20 to 50, and the total must stay 120. If both writes affect zero rows, the total remains 120 even though nothing moved. Atomicity lets both writes persist or both roll back; the application’s one-row expectations still need their own checks. Read both row counts and new balances.

What happens between writes? Inside the transaction, A is already 70 and B has yet to rise. A separate Read Committed transaction only reads committed values. After `COMMIT`, a new statement outside sees 70 and 50. After rollback it sees 100 and 20. Explain each result by naming the reader, the time of the read and whether the transaction committed.

If the credit uses nonexistent ID 9, a valid `UPDATE` can report `UPDATE 0`. Committing then leaves A at 70 and B at 20. Inspect `RETURNING` for each side. If either write returns no row, roll the transaction back before executing the commit path.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/tutorial-transactions.html)
