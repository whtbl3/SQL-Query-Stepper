---
schema_version: 1
title: "Deduplicate with an explicit ROW_NUMBER rule"
description: "Rank records per email and inspect which row survives before writing anything."
---

# Deduplicate with an explicit ROW_NUMBER rule

Two contact records have the same email. Before deleting anything, pick one email and order its records by the rule for keeping one. In this example, the latest update wins and a higher contact ID resolves a tie. Once the order is clear, `ROW_NUMBER()` shows which row comes first and which rows are candidates for removal.

## ROW_NUMBER

### Number the records to choose the one to keep

Nothing is deleted at this step. Put the two Alex rows side by side and choose the order you want first. If the same email was updated on two different days, which row should come first?

```sql runnable
WITH contacts(contact_id, email, updated_at) AS (
    VALUES (1, 'alex@example.test', DATE '2026-01-01'),
           (2, 'alex@example.test', DATE '2026-01-03'),
           (3, 'maya@example.test', DATE '2026-01-02')
), numbered AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY email
        ORDER BY updated_at DESC, contact_id DESC
    ) AS rn
    FROM contacts
)
SELECT contact_id, email, updated_at, rn
FROM numbered
ORDER BY email, rn;
```

| contact_id | email | updated_at | rn |
| ---: | --- | --- | ---: |
| 2 | alex@example.test | 2026-01-03 | 1 |
| 1 | alex@example.test | 2026-01-01 | 2 |
| 3 | maya@example.test | 2026-01-02 | 1 |

Read the preview by email first. If both hypothetical Alex rows have a January 3 date, ID 2 still comes first because of the descending secondary key. Predict the IDs with `rn > 1` before rerunning. The candidate set must still contain exactly one ID, 1, before considering references or deletion.

The two Alex rows go into one partition. ID 2 has the newer date, so it receives number 1. ID 1 is the candidate to remove. Maya begins a new partition and starts at 1. Numbering the rows shows both the record to keep and the candidate to remove before any data changes.

![Numbering starts separately for each email. Keep IDs 2 and 3, and review ID 1 as the surplus record.](/images/lessons/sql-advanced-19-deduplication.svg)

Change Alex's earlier date to tie it with the later one. The secondary key `contact_id DESC` still keeps ID 2 first. If you use a different order, check that it states the business priority and gives a deterministic result. A recently updated record may not contain the most reliable contact information. If verification or source quality matters more than recency, put that priority first in the ordering. If email can be `NULL`, decide beforehand whether records without an identifier belong in one group or stay out of the deduplication.

## Is the newest record always the best?

A newer record may have the correct email but lack a name or address that the older one holds. Deleting the older record outright can lose that information. You may first need a field-merge step with its own rules, plus a way to move references from the old ID to the one you keep.

NULL emails also need their own policy. PARTITION BY email puts all NULLs in one group, but a missing email does not prove that the records belong to the same person. They usually have to stay out of email-based deduplication.

Alex’s newer profile, ID 2 from day 3, has no phone. Older ID 1 has a phone and owns order 101. A newest-first ranking keeps ID 2. Before removing ID 1, decide whether to transfer the phone and order reference. The newest row is only the preferred row in the ranking. It is not yet a complete merged record.

## Write only after checking the candidate set

With a real table, keep the list of IDs with rn > 1 for review, then DELETE exactly those IDs in an appropriate transaction. Do not use one vague condition to both define duplicates and delete them without previewing.

### Delete by the previewed list of IDs

A window function cannot go in the `WHERE` clause of a `DELETE`. Writing `DELETE FROM contacts WHERE ROW_NUMBER() OVER (...) > 1` fails with `window functions are not allowed in WHERE`. `WHERE` decides whether each row stays before the row numbers are computed. So number the rows in a CTE, then delete by the list of IDs taken from that CTE.

Chalkline Store is read-only, so this part rebuilds the three records and order 101 as temporary tables in a separate PostgreSQL session. `demo_orders` references `demo_contacts` with `ON DELETE RESTRICT`, like the `fk_orders_customer_id` foreign key on the real `orders` table.

```sql
CREATE TEMP TABLE demo_contacts (
    contact_id integer PRIMARY KEY,
    email      text,
    updated_at date NOT NULL,
    phone      text
);
CREATE TEMP TABLE demo_orders (
    order_id   integer PRIMARY KEY,
    contact_id integer NOT NULL
        REFERENCES demo_contacts (contact_id) ON DELETE RESTRICT
);
INSERT INTO demo_contacts VALUES
    (1, 'alex@example.test', DATE '2026-01-01', '555-0101'),
    (2, 'alex@example.test', DATE '2026-01-03', NULL),
    (3, 'maya@example.test', DATE '2026-01-02', '555-0103');
INSERT INTO demo_orders VALUES (101, 1);
```

The delete uses exactly the rule from the preview. `RETURNING` prints the deleted IDs for comparison, the same way the [UPDATE](/#/lesson/sql-advanced-update/learn) lesson uses it after a write.

```sql
WITH ranked AS (
    SELECT contact_id,
           ROW_NUMBER() OVER (
               PARTITION BY email
               ORDER BY updated_at DESC, contact_id DESC
           ) AS rn
    FROM demo_contacts
)
DELETE FROM demo_contacts
WHERE contact_id IN (SELECT contact_id FROM ranked WHERE rn > 1)
RETURNING contact_id;
```

This run fails with `update or delete on table "demo_contacts" violates foreign key constraint "demo_orders_contact_id_fkey"` and the detail `Key (contact_id)=(1) is still referenced from table "demo_orders"`. ID 1 still owns order 101, and `RESTRICT` refuses to delete a row that is still referenced. The statement is cancelled, so no row is deleted. Move the reference to the surviving record first. Put both steps in one transaction so that either both are written or neither is.

```sql
BEGIN;
UPDATE demo_orders SET contact_id = 2
WHERE contact_id = 1
RETURNING order_id, contact_id;

WITH ranked AS (
    SELECT contact_id,
           ROW_NUMBER() OVER (
               PARTITION BY email
               ORDER BY updated_at DESC, contact_id DESC
           ) AS rn
    FROM demo_contacts
)
DELETE FROM demo_contacts
WHERE contact_id IN (SELECT contact_id FROM ranked WHERE rn > 1)
RETURNING contact_id;
COMMIT;
```

`UPDATE` returns one row, `(101, 2)`: order 101 now belongs to ID 2. `DELETE` returns exactly one ID, 1, which matches the previewed `rn > 1` list. If `RETURNING` shows any other ID, run `ROLLBACK` instead of `COMMIT` and recheck the rule. ID 1's phone number `555-0101` disappears with the deleted row unless it was copied to ID 2 first. That is the field-merge step from the previous section.

### Prevent duplicates from returning

After cleanup, if the domain really requires unique normalized emails, add a suitable constraint or index to prevent recurrence. Without that protection and an input policy, one ROW_NUMBER run only cleans the data as it is today.

Two default behaviors matter here. First, a `UNIQUE (email)` constraint compares values exactly as stored, so `' ALEX@example.test'` can still be added next to `alex@example.test`. To block duplicates by normalized email, create a unique index on the same expression used for grouping. Second, PostgreSQL 16 treats NULLs as distinct in unique constraints and indexes by default (`NULLS DISTINCT`). Many records without an email therefore remain valid, which matches the policy of not merging NULLs into one person.

```sql
CREATE UNIQUE INDEX demo_contacts_email_norm
    ON demo_contacts (LOWER(TRIM(email)));

INSERT INTO demo_contacts VALUES
    (4, ' ALEX@example.test', DATE '2026-01-04', NULL);

INSERT INTO demo_contacts VALUES
    (5, NULL, DATE '2026-01-04', NULL),
    (6, NULL, DATE '2026-01-05', NULL);
```

The insert of ID 4 is rejected with `duplicate key value violates unique constraint "demo_contacts_email_norm"`, because `LOWER(TRIM(' ALEX@example.test'))` equals ID 2's `alex@example.test`. The insert of IDs 5 and 6 succeeds even though both lack an email. Declare `NULLS NOT DISTINCT` only when the business allows at most one row without an email.

The lesson uses self-contained data because the Chalkline Store `customers` table already has both protections. The `uq_customers_email` constraint keeps emails unique, and the `ck_customers_email` CHECK requires `email = lower(btrim(email))`, so every stored email is already normalized. `TRIM(email)` and `btrim(email)` are the same removal of spaces at both ends.

## PARTITION BY and ORDER BY

### Identify duplicate groups before choosing a survivor

`PARTITION BY email` compares keys by the value exactly as stored. Both Alex rows hold the same string `alex@example.test`, so they share a partition. Sort newest first, giving the newer row number 1. Maya’s single row has its own number 1. Without PARTITION BY, the entire table is one partition with only one row numbered 1. The order is then ID 2 (day 3) as 1, ID 3 (day 2) as 2 and ID 1 (day 1) as 3. A deletion of rn > 1 would remove both ID 1 and Maya, ID 3. Read the full three-row ranked result before considering `DELETE`.

Hand-entered data is rarely this tidy. The four records below hold two missing emails, one email with a leading space and capitals, and one lowercase email. `TRIM` removes spaces at both ends of a string, and `LOWER` converts it to lowercase. Predict each row's number when grouping by the raw email (`raw_rn`) and by `LOWER(TRIM(email))` (`norm_rn`). `ORDER BY contact_id` only makes the numbers easy to read, because this example is about how the groups form.

```sql runnable
WITH contacts(contact_id, email) AS (
    VALUES (1, NULL::text),
           (2, NULL),
           (3, ' Alex@example.test'),
           (4, 'alex@example.test')
)
SELECT contact_id, email,
       ROW_NUMBER() OVER (
           PARTITION BY email ORDER BY contact_id
       ) AS raw_rn,
       ROW_NUMBER() OVER (
           PARTITION BY LOWER(TRIM(email)) ORDER BY contact_id
       ) AS norm_rn
FROM contacts
ORDER BY contact_id;
```

| contact_id | email | raw_rn | norm_rn |
| ---: | --- | ---: | ---: |
| 1 | NULL | 1 | 1 |
| 2 | NULL | 2 | 2 |
| 3 | ` Alex@example.test` | 1 | 1 |
| 4 | `alex@example.test` | 1 | 2 |

With `raw_rn`, IDs 3 and 4 are different strings, so each opens its own partition and both receive 1. The condition `rn > 1` misses the Alex duplicate. With `norm_rn`, both become `alex@example.test`, so ID 4 receives 2. Both columns also show that `PARTITION BY` puts every `NULL` into **one** partition. ID 2 receives number 2 and becomes a deletion candidate, although nothing shows that IDs 1 and 2 are the same person. Many unrelated people can lack an email. Keeping a single row from the `NULL` partition could delete distinct customers. Exclude rows with `email IS NULL` from email-based deduplication, or handle them with a different identity rule.

### When the sort key has ties

If the Alex rows tie on time, a unique contact ID provides a deterministic tiebreaker. Suppose ID 1 was also updated on day 3 and the query says only `ORDER BY updated_at DESC`. The two Alex rows are then peers: they are equal on every key in the `ORDER BY` of `OVER`. PostgreSQL 16 numbers peers in processing order, not by any defined rule. `ROW_NUMBER` still gives 1 and 2, but the row that gets 1 can change between runs, so the `rn > 1` set is sometimes ID 1 and sometimes ID 2. Switching to `RANK()` does not help either.

```sql runnable
WITH contacts(contact_id, email, updated_at) AS (
    VALUES (1, 'alex@example.test', DATE '2026-01-03'),
           (2, 'alex@example.test', DATE '2026-01-03'),
           (3, 'maya@example.test', DATE '2026-01-02')
)
SELECT contact_id, email, updated_at,
       RANK() OVER (
           PARTITION BY email ORDER BY updated_at DESC
       ) AS rnk
FROM contacts
ORDER BY email, contact_id;
```

| contact_id | email | updated_at | rnk |
| ---: | --- | --- | ---: |
| 1 | alex@example.test | 2026-01-03 | 1 |
| 2 | alex@example.test | 2026-01-03 | 1 |
| 3 | maya@example.test | 2026-01-02 | 1 |

`RANK` gives every peer rank 1, so the condition `rnk > 1` selects no row and the Alex duplicate stays. The fix is to add a unique key at the end of `ORDER BY`, like `contact_id DESC` in the first example. When no two rows are equal on the whole sort key, the same data always produces the same `rn > 1` set.

## Summary

Deduplication covers identification, selection, merging and references, and prevention. ROW_NUMBER handles part of the ordered selection. It does not decide customer identity for you.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/queries.html)
