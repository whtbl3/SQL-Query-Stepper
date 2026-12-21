---
schema_version: 1
title: "Protect and clean up customer data"
description: "Preview duplicates and delete by primary key."
---

# Protect and clean up customer data

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

Two profiles share an email but have different update dates. Keep the latest row, breaking a date tie by higher ID. Preview the candidates before deleting anything.

## ROW_NUMBER and DELETE

### Find the surplus row before deleting it

Number rows within each email. Only rows with rn greater than 1 are candidates for deletion.

```sql
CREATE TEMP TABLE lab_contacts (
    contact_id integer PRIMARY KEY, email text NOT NULL, updated_at date NOT NULL
);
INSERT INTO lab_contacts VALUES
    (1, 'alex@example.test', DATE '2026-01-01'),
    (2, 'alex@example.test', DATE '2026-01-03'),
    (3, 'maya@example.test', DATE '2026-01-02');
CREATE TEMP VIEW lab_ranked_contacts AS
SELECT contact_id, ROW_NUMBER() OVER (
    PARTITION BY email ORDER BY updated_at DESC, contact_id DESC
) AS rn FROM lab_contacts;
SELECT contact_id FROM lab_ranked_contacts WHERE rn > 1;
DELETE FROM lab_contacts
WHERE contact_id IN (SELECT contact_id FROM lab_ranked_contacts WHERE rn > 1)
RETURNING contact_id;
```

Both statements identify ID 1. IDs 2 and 3 remain. Before adding UNIQUE on email, confirm the business permits only one profile per email and define how to handle case.

![Only ID 1 enters the deletion set. ID 2 has the same email but stays because its row number is 1.](/images/lessons/sql-advanced-21-chapter-lab.svg)

**Rows remaining after DELETE**

| contact_id | email |
| --- | --- |
| 2 | alex@example.test |
| 3 | maya@example.test |

## DELETE ... RETURNING

### Use the same IDs for preview and deletion

Pause after the preview and write the expected deletion set {1}. Row 1 is older than 2, and row 3 has a different email. Deleting with `WHERE` email = 'alex@example.test' can select both Alex rows. The ranking identified the specific surplus ID, so carry that ID into the write. Match `RETURNING` to the preview and read the final table to confirm IDs 2 and 3 remain.

If real orders reference profile 1, decide whether those links should move to profile 2 first. Choosing a survivor and moving references are separate steps of the same cleanup. Compare customer and order counts before and after. Profiles decrease by one, while orders should only change if required.
