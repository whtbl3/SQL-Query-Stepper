---
schema_version: 1
title: EXPLAIN and the execution plan
description: 'Lesson 17: Cost, actual rows, scans, join strategies and measuring.'
---

# Lesson 17. EXPLAIN — Reading a query's execution plan

Writing correct SQL is only the first step. When a query is slow, we need to know how PostgreSQL **plans to process it** and **how it actually did**. `EXPLAIN` is the tool for reading the execution plan.

**Note:** the Chalkline editor only runs read-only SELECTs and does not run EXPLAIN yet. The EXPLAIN statements below are examples for learning to read plans, without a Run button.

## 1. Reading a plan tree

```sql
EXPLAIN
SELECT COUNT(*) FROM orders WHERE status = 'completed';
```

An illustrative plan might be:

> Aggregate → Seq Scan on orders → Filter: status = 'completed'

The Seq Scan node reads and filters the rows of orders. The Aggregate node takes the matching rows and counts them. This **is not a plan measured on the Chalkline database**; PostgreSQL may choose different operations depending on its indexes and statistics.

## 2. Cost, rows, width

In a real EXPLAIN, a node might show `(cost=0.00..20.00 rows=120 width=16)`. This is an example of the format: cost is in units of **relative cost**, not milliseconds; rows is the estimated number of rows; width is the estimated average row size (bytes). `cost` lets the optimizer compare options; it does not directly give the running time.

## 3. EXPLAIN ANALYZE runs the query

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT product_id, name, unit_price
FROM products
WHERE unit_price >= 50;
```

`ANALYZE` really executes the SQL to collect actual rows, actual time and loops. With UPDATE/DELETE it can **change real data**, so run it only in a safe environment where you have permission, and never casually on production.

## 4. Estimated versus actual rows

Suppose the planner expects 10 rows but there are really 10,000. A big gap can lead to a poor choice of JOIN or memory. The cause may be stale statistics, a skewed distribution, or correlated conditions. When you read a plan, look for the nodes with large gaps, not just the total cost.

## 5. Kinds of table access

| Node | What it means |
|---|---|
| Seq Scan | Reads the table in order |
| Index Scan | Searches through the index and may read the table |
| Index Only Scan | Reads data mostly from the index, still subject to MVCC visibility |
| Bitmap Heap Scan | Gathers the positions of matching rows to read the table efficiently |

A Seq Scan is not automatically slow; it can be the best choice for a small table or when fetching most of the data.

## 6. JOIN algorithms

**Nested Loop Join:** for each row on one side, find the matching rows on the other. **Hash Join:** uses a hash structure to find matching keys. **Merge Join:** combines two inputs sorted on a suitable key. These are **execution algorithms**, unlike INNER/LEFT/FULL JOIN, which are **the meaning of the result**. Each algorithm has its own conditions where it fits, and its own cost.

## 7. Sort, Aggregate, WindowAgg

A Sort node deals with sorting; Aggregate and HashAggregate handle aggregation; WindowAgg handles ROW_NUMBER, LAG and other OVER functions. A GROUP BY query does not necessarily need its own Sort, because the planner also has HashAggregate or inputs that are already sorted.

## 8. A process for analysing a slow query

1. Check the result and the grain first; fix any wrong JOIN.
2. Identify the tables and the selective conditions.
3. Read EXPLAIN to understand the planned approach.
4. If the environment allows, use EXPLAIN ANALYZE to measure actual rows, time and loops.
5. Look for row-count gaps, expensive scans, or large Sort/Aggregate steps.
6. Propose query or index changes, and **measure again under comparable conditions**.

## Summary

EXPLAIN explains the plan; EXPLAIN ANALYZE executes and measures. Optimise from evidence, not by insisting that every query show an Index Scan or a Hash Join.
