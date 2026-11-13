---
schema_version: 1
title: Indexes and SARGable predicates
description: 'Lesson 16: B-trees, selectivity, expression and composite indexes.'
---

# Lesson 16. Indexes — Writing queries that can search efficiently

A correct SQL query is not necessarily fast once the data grows to millions of rows. PostgreSQL has **indexes** to help with searching, but an index costs storage and upkeep. Learning to use indexes starts with understanding how the optimizer decides to access a table.

## 1. B-tree indexes

The B-tree is the common kind of index, supporting many equality and range comparisons. The primary key `products.product_id` is backed by a unique index. We can write a query that finds exactly one product:

```sql runnable
SELECT product_id, name, unit_price
FROM products
WHERE product_id = 3;
```

| product_id | name | unit_price |
|---:|---|---:|
| 3 | Product 3 | 40.00 |

If the table has an index and the condition picks few rows, PostgreSQL **may** use it. But a table of 30 products is so small that a Seq Scan can be cheaper.

## 2. Seq Scan and Index Scan

A Seq Scan reads the table in order. An Index Scan searches through the index and may then read the table for the other columns. You cannot conclude that an index is always faster: if almost every row is needed, reading in order is often sensible. The optimizer compares the options by their estimated cost.

## 3. SARGable — Conditions that suit an index

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE unit_price > 50
ORDER BY product_id;
```

The condition `unit_price > 50` suits a range search on a B-tree index of `unit_price`, if one exists. Writing `unit_price * 2 > 100` is mathematically equivalent for ordinary numeric data, but it puts a calculation on the column and may not be able to use that column's ordinary index. Prefer direct conditions where you can.

## 4. Filtering a half-open time range

```sql runnable
SELECT order_id, ordered_at
FROM orders
WHERE ordered_at >= TIMESTAMPTZ '2024-03-01 00:00:00+00'
  AND ordered_at <  TIMESTAMPTZ '2024-04-01 00:00:00+00'
ORDER BY ordered_at, order_id;
```

Using `>= start AND < end` covers all of March in UTC without missing moments late in the last day. Compared with `EXTRACT(MONTH FROM ordered_at) = 3`, it makes the year boundary clear too, and usually suits an index directly on ordered_at better.

## 5. Indexes on expressions

```sql
CREATE INDEX idx_customers_lower_name
ON customers (LOWER(name));
```

This is a DDL example that **does not run in the read-only editor**. It illustrates an expression index supporting `WHERE LOWER(name) = 'alex rivers'`. But customer 3's name has leading and trailing spaces; removing them takes `LOWER(TRIM(name))`, and the index expression must match the query expression.

## 6. Composite indexes and column order

```sql
CREATE INDEX idx_orders_customer_date
ON orders (customer_id, ordered_at);
```

A multi-column index has an order. With a B-tree on `(customer_id, ordered_at)`, the condition `customer_id = 1 AND ordered_at >= ...` can be served better than a query that filters only on time; an index with the columns reversed is not fully equivalent. Design indexes from the queries you actually run.

## 7. What an index costs

An index needs space and must be maintained on INSERT/UPDATE/DELETE. Do not index every column. A filter that returns 99% of the rows can make a Seq Scan a better fit than an Index Scan. **Measure**; do not assume.

## Summary

An index is a structure that supports data access; SARGable predicates and the column order of an index can affect what the planner chooses. There is no rule that an index is always faster than a Seq Scan.
