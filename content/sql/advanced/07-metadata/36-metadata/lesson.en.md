---
schema_version: 1
title: "Read database metadata"
description: "Find the right table in its schema, then inspect its columns and rules."
---

# Read database metadata

You need a status column in an unfamiliar database. Find its table and schema first. Then use that pair to inspect the column names and types.

## List tables in a schema

```sql
SELECT table_schema, table_name, table_type
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
```

The query lists objects visible to this connection in public. A row with type BASE TABLE identifies a table, while VIEW identifies a view. If the desired table was placed in another schema, use that schema in the filter. The Chalkline fixture uses `sales_orders_v1`.

![The name orders can exist in two schemas. Inspect columns by the exact schema-and-name pair.](/images/lessons/sql-advanced-36-metadata.svg)

## Inspect a table's columns

```sql
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'orders'
ORDER BY ordinal_position;
```

Use the schema and table name from the first result. Ordinal position preserves the defined column order. Read `is_nullable` before deciding which fields an insert must populate and `column_default` before assuming an omitted value stays missing. For a numeric column, precision and scale can add detail beyond the type name.

An empty catalog result may mean a different schema or a visibility limitation. PostgreSQL's catalogs also expose implementation-specific details that the information schema does not represent.

## information_schema.columns

### Distinguish same-named tables before querying their data

Development finds one orders entry in public and one in sales_orders_v1. Filtering columns by table_name alone can mix both column lists. A repeated column may be two same-named tables rather than duplicated metadata. Include table_schema in the diagnostic result, then scope the inspection to the intended schema.

Read ordinal position for the export order, data_type to understand date versus text comparisons, and is_nullable for whether the column permits `NULL`. A few populated rows cannot establish the nullability rule. If an expected object is missing, verify the current database, schema and permissions before assuming deletion.

If the catalog returns public.orders and sales_orders_v1.orders, keep `table_schema` next to `table_name` in the inventory. Filtering column metadata only by `table_name` can show both tables when the role sees both. Add `table_schema` = 'sales_orders_v1' to inspect the Chalkline table.

Compare the sales_orders_v1 inventory as its owner and as a role with access only to orders. If the second run omits payments, check role permissions and the current connection first. One role’s catalog result alone cannot establish that payments was dropped.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/information-schema.html)
