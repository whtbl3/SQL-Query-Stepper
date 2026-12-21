---
schema_version: 1
title: "EXPLAIN, from a plan to evidence"
description: "Read the input and output at each node and compare estimates with observed rows."
---

# EXPLAIN, from a plan to evidence

The example has three rows and two distinct statuses. Predict both numbers before examining the plan.

## EXPLAIN ANALYZE

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT status, COUNT(*)
FROM (VALUES ('placed'), ('placed'), ('paid')) AS events(status)
GROUP BY status;
```

In one PostgreSQL 16 run, the relevant portion of the tree looked like this. Cost, timing and buffer lines are omitted to focus on row counts.

```text
HashAggregate (actual rows=2 loops=1)
  Group Key: "*VALUES*".column1
  -> Values Scan on "*VALUES*" (actual rows=3 loops=1)
```

| status | count |
| --- | ---: |
| paid | 1 |
| placed | 2 |

The plan tells us why there are two rows. The SELECT tells us what those rows contain. A change can preserve the number of groups and still alter the counts, so verify the values before comparing execution time.

Start at the node reading VALUES. It supplies three rows. The aggregation groups the two placed rows, leaving two result rows. A normal SELECT can show the actual group names and counts. EXPLAIN ANALYZE instead shows what PostgreSQL did and reports measurements.

![Three rows leave the source node. Grouping creates two output rows by status.](/images/lessons/sql-advanced-28-explain.svg)

## Read the tree from its inputs

Compare estimated rows and actual rows at the same node. If the node ran several times, read its actual rows together with loops. Times in a parent often include work in its children, so summing all node times may count work more than once.

ANALYZE runs the SQL. The example reads a few values. A statement that writes data can have real effects when analyzed, so use a suitable test database for such experiments.

Suppose a source node finishes at about 4 ms and its parent aggregate finishes at 6 ms, each with one loop. Adding them to get 10 ms counts the child work again. Use the tree to locate expensive work, then check row counts, loops and buffers to understand it.

## Actual Rows and Loops

### Separate result size from repeated work

On the sample count, read the source node first. Actual rows 3 means the source supplies three rows per loop, and it loops once here. The parent shows Actual rows 2 because it returns one row per status. Use the same questions for a large query. Where do this node’s rows come from? Does the node filter, join or aggregate? Where does the count change sharply?

In a nested loop, an inner node might report `actual rows=2 loops=100`. Rows is a per-loop average for repeated nodes, so it produced about 200 rows across the executions. Reading only rows=2 can hide the work. Put the two numbers together and compare estimates at the same scope. Avoid adding parent and child times, because the parent measurement can include child work.

In a temporary table, order 101 starts as draft. `EXPLAIN` `UPDATE` ... SET status = 'paid' `WHERE` `order_id` = 101 plans the write; a later read still sees draft. Adding `ANALYZE` actually runs it. The transaction’s next read sees paid. Put the trial between `BEGIN` and `ROLLBACK` to see draft again afterward.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/using-explain.html)
