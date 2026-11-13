---
schema_version: 1
title: UNION, INTERSECT and EXCEPT
description: 'Lesson 07: Combining SELECT result sets and handling duplicate rows.'
---

# Lesson 07. UNION, INTERSECT and EXCEPT

A JOIN combines **the columns** of related rows. But sometimes we already have two SELECT results and want to stack their rows, find what they share, or find what differs. That is the job of **set operations**.

## 1. Two groups of statuses to compare

Group A holds the statuses of orders 1 and 4: `completed`, `shipped`. Group B holds the statuses of orders 4 and 5: `shipped`, `placed`.

| Group A | Group B |
|---|---|
| completed | shipped |
| shipped | placed |

## 2. UNION and UNION ALL

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
UNION
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |
| placed |
| shipped |

`UNION` stacks the two result sets and **removes duplicate rows**. With `UNION ALL`, `shipped` appears twice: once from A and once from B. UNION ALL keeps every row, and skips a needless de-duplication step when the task requires keeping them.

## 3. INTERSECT — What both share

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
INTERSECT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| shipped |

Only `shipped` is in both A and B. By default INTERSECT removes duplicate rows from its result.

## 4. EXCEPT — What differs

```sql runnable
SELECT status FROM orders WHERE order_id IN (1, 4)
EXCEPT
SELECT status FROM orders WHERE order_id IN (4, 5)
ORDER BY status;
```

| status |
|---|
| completed |

`A EXCEPT B` is not `B EXCEPT A`. If you swap the two queries, the result is `placed`. Always be clear which side is the source set and which side is the set to take away.

## 5. Rules for columns and data types

The SELECTs being combined must have **the same number of columns**, and the types in the same positions must be compatible. SQL matches columns **by position**; it does not pair them by name or meaning. Two SELECTs of `(customer_id, name)` can be combined with UNION, but a two-column SELECT with a one-column SELECT is not valid.

## 6. NULL and the order of the result

By default UNION, INTERSECT and EXCEPT treat rows as duplicates by set rules, including matching rows that contain NULL. The result has no default order. Put `ORDER BY` at the end when you want a stable order, and add parentheses when you mix several operations: in PostgreSQL, INTERSECT binds more tightly than UNION and EXCEPT.

## Summary

UNION stacks rows without duplicates, UNION ALL keeps duplicates, INTERSECT takes what both share, and EXCEPT takes what only the first query has. Unlike JOIN, these operations work on **the sets of rows that SELECTs return**.
