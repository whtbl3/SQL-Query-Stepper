---
schema_version: 1
title: "Inspect a table through metadata"
description: "Find required columns and composite key order in the catalog."
---

# Inspect a table through metadata

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

You receive a line-item table and need to update a particular row. Two integer columns sit side by side, and their names alone cannot tell you which identifies a row. Inspect the definition PostgreSQL stores before writing the WHERE condition.

## information_schema and pg_catalog

### Find required columns and key order

```sql
CREATE TEMP TABLE lab_line_items (
  order_id int,
  line_no int,
  note text,
  PRIMARY KEY (order_id, line_no)
);

SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = (
  SELECT nspname FROM pg_namespace WHERE oid = pg_my_temp_schema()
)
AND table_name = 'lab_line_items'
ORDER BY ordinal_position;

SELECT k.ordinal_position, k.column_name
FROM information_schema.table_constraints AS t
JOIN information_schema.key_column_usage AS k
  ON k.constraint_catalog = t.constraint_catalog
 AND k.constraint_schema = t.constraint_schema
 AND k.constraint_name = t.constraint_name
 AND k.table_name = t.table_name
WHERE t.table_schema = (
  SELECT nspname FROM pg_namespace WHERE oid = pg_my_temp_schema()
)
AND t.table_name = 'lab_line_items'
AND t.constraint_type = 'PRIMARY KEY'
ORDER BY k.ordinal_position;
```

In the first result, note is the only nullable column. The second result shows that the key has order_id in position 1 and line_no in position 2. The schema filters identify the current session's temporary table even if another schema contains a table with the same name.

![The first two rows form a composite key. Note is nullable and outside the key.](/images/lessons/sql-advanced-40-chapter-lab.svg)

If order 101 has three line items, WHERE order_id = 101 can update all three. Write the condition for line 2 alone. The metadata tells us to use both order_id = 101 and line_no = 2.

**Primary key query result**

| ordinal_position | column_name |
| --- | --- |
| 1 | order_id |
| 2 | line_no |

## Read a PRIMARY KEY from metadata

### Turn metadata into a one-row update predicate

The columns view shows both `order_id` and `line_no` are required, but nullability alone does not establish a key. The second result supplies the key membership and positions. Match the evidence by column name. On an order with two lines, `WHERE` `order_id` = 101 selects both. Adding AND `line_no` = 2 scopes it to the key pair for the requested row.

Try the same inspection on another table with a single-column key. The inspection query stays the same and returns one component. Use the actual metadata to determine the update predicate instead of guessing from names.
