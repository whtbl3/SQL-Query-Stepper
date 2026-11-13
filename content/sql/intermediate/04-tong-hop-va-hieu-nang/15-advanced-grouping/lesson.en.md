---
schema_version: 1
title: ROLLUP, CUBE and GROUPING SETS
description: 'Lesson 15: Subtotals, grand totals and grouping on several dimensions.'
---

# Lesson 15. ROLLUP, CUBE and GROUPING SETS

An ordinary GROUP BY works out one level of grouping. But a manager may need a report with **the detail** as well as totals per channel, per status, and overall. PostgreSQL supports ROLLUP, CUBE and GROUPING SETS for this.

**Note:** the Chalkline editor does not run GROUPING SETS, ROLLUP, CUBE or GROUPING yet. The examples below are for learning to read and understand the SQL; Practice does not ask you to run functions the editor does not support.

## 1. A sample set of transactions

| channel | status | amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Store | completed | 80 |
| Store | completed | 20 |
| Store | cancelled | 30 |

The set is written with VALUES and changes nothing in the database. The rows add up to 280. The statuses are here to illustrate grouping; they do not stand for officially recognised revenue.

## 2. GROUP BY and ROLLUP

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount
FROM sales
GROUP BY ROLLUP(channel, status)
ORDER BY GROUPING(channel), channel, GROUPING(status), status;
```

| channel | status | total_amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Online | NULL | 150 |
| Store | cancelled | 30 |
| Store | completed | 100 |
| Store | NULL | 130 |
| NULL | NULL | 280 |

ROLLUP(channel,status) makes the level `(channel,status)`, then the `(channel)` totals, then the grand total `()`. **The order of the columns in ROLLUP** decides which levels are produced.

## 3. GROUPING() tells a summary NULL apart

The `NULL` in the Online/NULL row means the total over every Online status; it is not necessarily source data whose status is NULL. `GROUPING(channel,status)` returns a bit code showing which columns were left out of the grouping level: 0 for detail, 1 for a per-channel total, 3 for the grand total. That is safer than guessing what a NULL means from the displayed cell.

## 4. CUBE — Every combination of dimensions

```sql
GROUP BY CUBE(channel, status)
```

Besides the levels of ROLLUP, CUBE also makes totals per status alone. In the example: completed = 200, placed = 50, cancelled = 30, plus the total of all rows, 280. With two dimensions there are four grouping sets: `(channel,status)`, `(channel)`, `(status)`, `()`; with n dimensions there are 2^n combinations (before looking at the data).

## 5. GROUPING SETS — Choosing the levels you need

```sql
GROUP BY GROUPING SETS ((channel), (status), ())
```

This works out only the per-channel totals, the per-status totals and the grand total; there are no `(channel,status)` detail rows. It suits cases where you do not want every combination CUBE produces.

## 6. A one-dimension ROLLUP on the real data

```sql
SELECT CASE WHEN GROUPING(status)=1 THEN 'All statuses'
            ELSE status END AS status_label,
       COUNT(*) AS order_count
FROM orders
GROUP BY ROLLUP(status)
ORDER BY GROUPING(status), status;
```

The result holds cancelled 26, completed 36, draft 1, placed 30, shipped 27, and a total row for all statuses = 120.

## 7. Choosing the right tool

Ordinary GROUP BY gives one level of grouping; ROLLUP gives hierarchical levels; CUBE gives every combination; GROUPING SETS gives the levels you name. There is no need for complex structures if the report only needs a count per status.

## Summary

ROLLUP, CUBE and GROUPING SETS extend GROUP BY to produce several levels of totals. GROUPING() helps you recognise subtotal and grand-total rows. This is standard PostgreSQL theory; it will become a required SQL exercise once the editor supports it.
