---
schema_version: 1
title: "ALTER TABLE and DROP TABLE"
description: "Move an existing table to new rules and check dependency order before dropping it."
---

# ALTER TABLE and DROP TABLE

Alex's profile already exists when the application begins requiring an email address. Predict the value on that row immediately after adding the column.

![Both records initially lack email. The NOT NULL check cannot pass for the table until all rows have been filled.](/images/lessons/sql-advanced-04-alter-drop.svg)

## ALTER TABLE

```sql
CREATE TEMP TABLE demo_customers (
    customer_id integer PRIMARY KEY,
    name text NOT NULL
);
INSERT INTO demo_customers VALUES (1, 'Alex');
ALTER TABLE demo_customers ADD COLUMN email text;
UPDATE demo_customers
SET email = 'alex@example.test'
WHERE customer_id = 1;
ALTER TABLE demo_customers ALTER COLUMN email SET NOT NULL;
```

### Check the rows before enforcing the constraint

Try a separate scratch version with two customers. Add email, backfill customer 1 as above, and attempt `SET NOT NULL` before backfilling customer 2. In a transaction, establish a savepoint before the test and roll back to it after the error. In autocommit, the failed ALTER leaves the table readable. Count missing emails to find the remaining obstacle.

| stage | remaining_null_emails | observation |
| --- | ---: | --- |
| ADD COLUMN | 2 | customer 1 and 2 have NULL |
| UPDATE customer 1 | 1 | customer 2 still has NULL |
| SET NOT NULL | 1 | SQLSTATE 23502, constraint not installed |
| UPDATE customer 2 | 0 | both rows ready for SET NOT NULL |

After ADD COLUMN the existing email is NULL. SET NOT NULL at this point would fail. The UPDATE fills a verified address for customer 1, so the next statement can enforce the rule. On a larger table, select the remaining rows with NULL emails after the backfill, and resolve them before enforcing the constraint.

Before `SET NOT NULL`, `SELECT` `COUNT`(*) FROM `demo_customers` `WHERE` email IS `NULL` must return zero. With two customers and only customer 1 filled in, it returns one. A total row count stays at two both before and after the first backfill and misses the remaining null for customer 2.

## RENAME COLUMN

### Keep the report working through the rename

The old report sends `SELECT` name FROM `demo_customers`. After ALTER TABLE `demo_customers` RENAME COLUMN name TO `display_name`, the Alex row survives, but the old `SELECT` fails because name is no longer a column name. `SELECT` `display_name` FROM `demo_customers` still returns Alex. Comparing the reads locates the break in the report’s column reference.

## DROP and dependencies

Create the temporary table and its report view. Predict what happens if you drop the table while the view still depends on it.

```sql
CREATE TEMP TABLE demo_retired_orders (order_id integer PRIMARY KEY);
CREATE TEMP VIEW demo_retired_report AS
SELECT order_id FROM demo_retired_orders;
-- DROP TABLE demo_retired_orders;  -- view still depends on this table
DROP VIEW demo_retired_report;
DROP TABLE demo_retired_orders;
```

To see the dependency error, execute the commented DROP TABLE separately after creating the view. If both objects are retired, explicitly drop the view before the table. If the report is still used, give it a valid source first. CASCADE can remove dependent objects, so identify those objects before using it.

## ALTER TABLE

### Move an existing customer table through a schema change

Imagine the table has two existing profiles at deployment time. Adding a nullable email column leaves both rows with `NULL` because no email has been supplied for them. Filling customer 1’s address changes only part of the data. Running SET `NOT NULL` now still finds customer 2’s null and rejects the constraint change. The operation checks the present state of the table as well as constraining future writes.

Choose where the addresses come from, then count remaining nulls to judge readiness. If an older version of the app still creates customers without email, a new row can appear between two checks and change the count. Move the write path to supplying email, handle the missing addresses, and check again before tightening the constraint. If some customers genuinely have no address, the business needs a rule that allows those cases.

Renaming or dropping a column also affects its readers. A report that still queries the old name can break even when every row in the table remains valid. Read the dependent queries before renaming. If a view blocks a drop, that message identifies another object whose change needs to be coordinated.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/ddl.html)
