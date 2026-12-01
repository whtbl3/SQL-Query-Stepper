---
schema_version: 1
title: "Parameterized SQL and SQL injection"
description: "Understand the value boundary between the query template and its parameters."
---

# Parameterized SQL and SQL injection

An application needs to look up the status a user chose. Define the SQL once and pass the chosen status as a value at execution time.

## PREPARE and EXECUTE

```sql
PREPARE demo_lookup(text) AS
SELECT value
FROM (VALUES ('placed'), ('paid')) AS statuses(value)
WHERE value = $1;
EXECUTE demo_lookup('paid');
DEALLOCATE demo_lookup;
```

The statement supplies the structure. In the example, `paid` reaches the comparison as the text value for `$1`. The other row is removed. Try executing with `cancelled` before deallocation and you get an empty set because the fixture contains only two statuses.

![The predicate structure stays the same. Each argument supplies a different comparison value.](/images/lessons/sql-advanced-38-parameterized-sql.svg)

## Binding values in an application

Use the driver API's parameter arguments to supply values. Placeholder syntax depends on the driver. The driver handles the representation of the value, including quotation. A dynamic table or column name is an identifier and needs a different mechanism. For a user-selectable sort column, use a fixed mapping of recognized choices to application-controlled query expressions.

Parameter binding addresses how data is passed into a query. Application authorization and database roles still determine who may read which records.

The prepared query above returns one row for paid. Passing placed keeps the same column and equality operator, with a different matching row. When Python sends a query through psycopg, the driver receives the filter value in the second argument to cursor.execute. Read those two inputs separately to see which is SQL and which is data.

## Parameter binding

### Distinguish filter values from column names

Read the prepared `WHERE` clause before supplying an argument. Position $1 is a slot for a text value. Passing paid matches one of the two rows. Passing cancelled makes the same comparison and returns no rows. The operations use the same SQL structure and different input. Use the driver’s parameter binding so application text is handled as a value.

Sorting by ID or date requires distinct `ORDER BY` expressions. Passing the column name as a text parameter still supplies a value. Map the requested sort to predefined column identifiers and bind the filter values separately. Test with two records whose ID and date order differ. Switching the sort should reverse their positions.

Order 101 was created on day 03 and order 102 on day 01. `ORDER BY` `order_id` puts 101 first; `ORDER BY` `created_at` puts 102 first. Passing the text '`created_at`' as an `ORDER BY` parameter provides the same value on every row. It does not choose the date column. Select one of the predefined sort expressions and continue binding filter values.

A signed-in user owns order 101 but requests ID 102. Binding the ID correctly does not prevent an `order_id`-only query from finding 102 if access allows it. The application also needs to filter by the owner ID taken from the session. That scoped query returns no row for order 102.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/sql-prepare.html)
