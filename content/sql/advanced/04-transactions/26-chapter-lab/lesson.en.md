---
schema_version: 1
title: "Transfer funds atomically"
description: "Verify both sides of a transfer before committing."
---

# Transfer funds atomically

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

A has 100 and B has 20. Transferring 30 requires both a debit and a credit. Define success first: each write returns exactly one row and both changes commit together.

## BEGIN, COMMIT, and ROLLBACK

### Check both the debit and the credit

Run setup first, then run the transaction in the same session. To try the failure branch, reset the balances and use the nonexistent ID 9 for B. When the credit returns no rows, run ROLLBACK to restore A.

```sql
CREATE TEMP TABLE lab_accounts (
    id integer PRIMARY KEY, balance integer NOT NULL CHECK (balance >= 0)
);
INSERT INTO lab_accounts VALUES (1, 100), (2, 20);
```

```sql
BEGIN;
UPDATE lab_accounts SET balance = balance - 30
WHERE id = 1 AND balance >= 30 RETURNING id, balance;
UPDATE lab_accounts SET balance = balance + 30
WHERE id = 2 RETURNING id, balance;
-- Use COMMIT only after checking both results. Use ROLLBACK on failure.
```

With valid IDs, the in-transaction balances are 70 and 50. If B is missing and you roll back, the next read shows 100 and 20. In an application, stop before the credit and roll back if the debit affects zero rows.

![The credit can return no rows without a SQL error. That chooses the branch that rolls back both sides.](/images/lessons/sql-advanced-26-chapter-lab.svg)

**Balances after a successful COMMIT**

| id | balance |
| --- | --- |
| 1 | 70 |
| 2 | 50 |

## RETURNING and the transaction decision

### Read each write result before committing or rolling back

Read `RETURNING` as a receipt for each side. A debit returning (1, 70) wrote one row in the open transaction. The credit must also return (2, 50). Both receipts signal that the transfer can commit. With destination ID 9, the second receipt is empty. Successful SQL execution does not guarantee that an account matched. Roll back and read both balances to see 100 and 20 restored.

Predict the insufficient-funds branch next. `WHERE` balance >= 30 returns no rows. Stop before the credit, because crediting after a failed debit would create money. The application checks the debit, checks the credit, then commits.
