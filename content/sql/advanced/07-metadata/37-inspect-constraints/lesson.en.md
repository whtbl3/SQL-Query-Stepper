---
schema_version: 1
title: "Inspect keys and their column order"
description: "Reconstruct composite keys from metadata and use the right column pairs for a foreign key."
---

# Inspect keys and their column order

Several columns in a child table look like IDs. Read the key definition before deciding which ones belong in a join.

## Primary and unique keys

```sql
SELECT tc.table_schema, tc.table_name, tc.constraint_name,
       tc.constraint_type, kcu.column_name, kcu.ordinal_position
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
  ON kcu.constraint_catalog = tc.constraint_catalog
 AND kcu.constraint_schema = tc.constraint_schema
 AND kcu.constraint_name = tc.constraint_name
 AND kcu.table_catalog = tc.table_catalog
 AND kcu.table_schema = tc.table_schema
 AND kcu.table_name = tc.table_name
WHERE tc.table_schema = 'public'
  AND tc.constraint_type IN ('PRIMARY KEY', 'UNIQUE')
ORDER BY tc.table_name, tc.constraint_name, kcu.ordinal_position;
```

A key `(order_id, line_number)` appears in two rows. `ordinal_position` identifies order ID as the first column and line number as the second. Retain both rows to reconstruct the definition. Join metadata on the table identity as well as the constraint identity so repeated constraint names on different tables are distinguishable.

![One composite key constraint yields two metadata rows. Position gives the key order.](/images/lessons/sql-advanced-37-inspect-constraints.svg)

## Foreign-key column pairs

For a composite foreign key, map each child column to its corresponding parent column. The two lists are ordered mappings. Joining all possible combinations would generate four pairs for a two-column key, while only two are valid. For a manual inspection, PostgreSQL's constraint definition can expose the entire rule, including the referenced table and the update or delete policy.

A Chalkline refund uses (`order_id`, `refund_of_payment_id`) to reference (`order_id`, `payment_id`). Pair (101, 7) must find payment 7 **for order 101**. Misreading metadata positions and mapping `refund_of_payment_id` to `order_id` would instead search for order 7 and misinterpret the key.

## key_column_usage and column positions

### Reconstruct a key from metadata rows

Read two rows sharing a constraint as one definition. Position 1 is `order_id` and position 2 is line_number. Pair (101, 2) identifies one line, while 101 can recur. Joining metadata on constraint_name alone can associate unrelated objects that use the same constraint name. Check counts by constraint and retain catalog, schema and table keys in the join.

For a composite foreign key, read each source column with its corresponding target. Key order need not match the target table’s display order, so use position in the referenced key. If a `CHECK` predicate is missing from key_column_usage, look it up separately. Key membership does not enumerate all stored business rules.

The inventory for `items_pkey` should show `order_id` in position 1 and `line_number` in position 2 under one constraint. These rows explain why `WHERE` `order_id` = 101 can select several item lines. To modify just line 2, include `line_number` = 2.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/infoschema-key-column-usage.html)
