---
schema_version: 1
title: ROLLUP, CUBE and GROUPING SETS
description: 'Lesson 15: Subtotals, grand totals and grouping on several dimensions.'
---

# Lesson 15. ROLLUP, CUBE and GROUPING SETS

A report needs the amount for each channel and status, together with total rows to check against. Read each row of the sample data and choose for yourself which total levels should appear. From there we will decide whether to use `ROLLUP` to get totals level by level, or to list the levels directly with `GROUPING SETS`.

**Note:** the Chalkline editor does not run `GROUPING SETS`, `ROLLUP`, `CUBE` or `GROUPING` yet. The examples below are for learning to read and understand the SQL; Practice does not ask you to run functions the editor does not support.

## A sample set of transactions

| channel | status | amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Store | completed | 80 |
| Store | completed | 20 |
| Store | cancelled | 30 |

The set is written with VALUES and changes nothing in the database. The rows add up to 280. The statuses are here to illustrate grouping; they do not stand for officially recognised revenue.

## GROUP BY and ROLLUP

Work out the `Store` channel by hand. Its two `completed` transactions are 80 and 20, so the detail row for that status is 100. Adding the `cancelled` transaction of 30 gives the channel total of 130. The report wants to see both levels, so it creates groups per pair and groups per channel.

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

`ROLLUP(channel, status)` creates the groups `(channel, status)`, then `(channel)`, then the overall group `()`. That is why the Store 130 row has `NULL` in its status cell: at the channel-total level, status takes no part in the grouping. Store 130 plus Online 150 gives 280. If you also added the detail rows under the two channel totals, you would count transactions that are already inside those totals.

The `ORDER BY` line uses `GROUPING(col)`, a function explained in detail in the next section. For now: it is 1 on a row where that column has been dropped from the group, that is, a total row, and 0 on a row where the column takes part in the group. The sort is needed because PostgreSQL makes no promise about where total rows appear. Run the query above without `ORDER BY` and PostgreSQL 16 returns the 280 row first and puts the two channel totals, 130 and 150, last. Sorting on `GROUPING(channel)` pushes the grand total to the bottom of the table. Within each channel, sorting on `GROUPING(status)` places the channel total below that channel's detail rows.

A `NULL` cell can carry a different meaning when the source data itself is missing a status. To tell whether you are looking at a total or at a group whose value is missing, read the flag of the grouped column.

## GROUPING()

### Tell a missing status apart from an all-status total

Remove the status from the Online transaction worth 50. The result now has **two** Online rows with `status = NULL`. One groups the 50 transaction whose status is missing. The other is the Online subtotal of 150, which combines 100 and 50.

Add `GROUPING(status)` to the `SELECT` list to see whether status belongs to the grouping level. It returns 0 when status participates, including when the source value is `NULL`. It returns 1 when the current level omits status. The query below keeps the `ROLLUP` from above, only changes `'placed'` to `NULL`, and adds a flag column `status_flag`.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online',NULL,50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount,
       GROUPING(status) AS status_flag
FROM sales
GROUP BY ROLLUP(channel, status)
ORDER BY GROUPING(channel), channel, GROUPING(status), status;
```

| channel | status | total_amount | status_flag |
|---|---|---:|---:|
| Online | completed | 100 | 0 |
| Online | NULL | 50 | 0 |
| Online | NULL | 150 | 1 |
| Store | cancelled | 30 | 0 |
| Store | completed | 100 | 0 |
| Store | NULL | 130 | 1 |
| NULL | NULL | 280 | 1 |

The two Online rows with a `NULL` status sit next to each other, but their flags differ. The 50 row has flag 0: status takes part in the group, and the value is simply missing in the data. The 150 row has flag 1: at the channel-total level, status has been dropped from the group. The 280 row also has flag 1 because the grand-total level drops both columns.

When you pass several columns, `GROUPING` combines the flags into one binary number. Each column is one bit, the first argument is the highest bit, and the code is the sum of the weights of the dropped columns. In `GROUPING(channel, status)`, the `channel` bit has weight 2 and the `status` bit has weight 1. Dropping status gives code 1, dropping channel gives code 2, dropping both gives 2 + 1 = 3, and a detail row keeps both columns, so its code is 0. With three columns, `GROUPING(a, b, c)`, the weights are 4, 2 and 1; a level that drops `a` and `c` gives 4 + 1 = 5. The CUBE below produces all four cases for two columns.

## CUBE

### See the amount by status across all channels

The manager also wants the total for `completed` across Online and Store. In the original sample, add Online's 100 and Store's 80 and 20 to get 200. `ROLLUP(channel, status)` did not include that total because it dropped the last column, and then dropped both. `CUBE(channel, status)` also considers the combination that drops `channel` and keeps `status`.

Each kind of row below has a `level_code`. Look for `NULL, completed, 200, 2`. Its channel cell is empty because level 2 groups status across every channel. The Online subtotal of 150 has a missing status and code 1 because that level groups by channel.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount,
       GROUPING(channel, status) AS level_code
FROM sales
GROUP BY CUBE(channel, status)
ORDER BY level_code, channel, status;
```

| channel | status | total_amount | level_code |
| --- | --- | ---: | ---: |
| Online | completed | 100 | 0 |
| Online | placed | 50 | 0 |
| Store | cancelled | 30 | 0 |
| Store | completed | 100 | 0 |
| Online | NULL | 150 | 1 |
| Store | NULL | 130 | 1 |
| NULL | cancelled | 30 | 2 |
| NULL | completed | 200 | 2 |
| NULL | placed | 50 | 2 |
| NULL | NULL | 280 | 3 |

## GROUPING SETS

### Ask explicitly for the levels the report needs

Suppose the report needs channel totals, status totals, and the grand total. Specify `GROUPING SETS ((channel), (status), ())`. The empty set `()` creates one grand-total group for the input. The four detail rows with code 0 from the CUBE output disappear. The six rows with code 1, 2, or 3 keep the same amounts. Omit `()` too and the total of 280 disappears.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount,
       GROUPING(channel, status) AS level_code
FROM sales
GROUP BY GROUPING SETS ((channel), (status), ())
ORDER BY level_code, channel, status;
```

| channel | status | total_amount | level_code |
| --- | --- | ---: | ---: |
| Online | NULL | 150 | 1 |
| Store | NULL | 130 | 1 |
| NULL | cancelled | 30 | 2 |
| NULL | completed | 200 | 2 |
| NULL | placed | 50 | 2 |
| NULL | NULL | 280 | 3 |

Compared with the CUBE table, these are exactly its last six rows. The set `(channel)` gives the two code-1 rows, the set `(status)` gives the three code-2 rows, and the set `()` gives the code-3 row.

To check the amounts, sum **just the code-1 rows**. Their 150 + 130 agrees with the grand total of 280. Summing just the code-2 rows also gives 280. Adding both levels together would count the same transactions twice.

## A one-dimension ROLLUP on the real data

```sql
SELECT CASE WHEN GROUPING(status)=1 THEN 'All statuses'
            ELSE status END AS status_label,
       COUNT(*) AS order_count
FROM orders
GROUP BY ROLLUP(status)
ORDER BY GROUPING(status), status;
```

The result holds cancelled 26, completed 36, draft 1, placed 30, shipped 27, and a total row for all statuses = 120.

## Choosing the right tool

Ordinary GROUP BY gives one level of grouping; ROLLUP gives hierarchical levels; CUBE gives every combination; GROUPING SETS gives the levels you name. There is no need for complex structures if the report only needs a count per status.

For totals per store and across all stores, ROLLUP(`store_id`) yields both levels. For independent totals by store and by month, use `GROUPING SETS` ((`store_id`), (month)). The latter request does not need one detail row per store and month. List the desired groups before choosing syntax.

## Design the report levels before choosing ROLLUP or CUBE

A manager wants three levels: sales for each region–channel pair, a total for each region, and a total for the whole store. ROLLUP(region, channel) creates exactly those three levels: (region, channel), (region), (). Switching the order to ROLLUP(channel, region) creates a total for each channel instead, which is a different report.

CUBE(region, channel) also adds the (channel) level. That helps when you need to see both dimensions independently, but it produces extra rows if the request only needs totals by region. GROUPING SETS lets you write exactly the list of levels you want.

### One NULL, two origins

Suppose some transactions have no region recorded, so region really is NULL. After ROLLUP, the grand-total row also carries a NULL region. Writing `COALESCE(region, 'All regions')` puts the same label on both kinds of row and gives the report the wrong meaning.

Check `GROUPING(region)` instead: 1 means region takes no part in the current grouping level; 0 means the column does take part, even though the group's data value may be NULL. You can build the label in this order: if GROUPING is 1, show All regions; if region IS NULL, show Unknown region; otherwise show region.

### Do not add up every row of a multi-level report

One transaction has already contributed to a detail row, a region total and the grand total. Running SUM over the whole result column once more counts it repeatedly. Keep the GROUPING flags or a level column so that later tools know which rows are detail and which are subtotals. A total row is there to be read at its own level; it is not a new transaction.

## Summary

ROLLUP, CUBE and GROUPING SETS extend GROUP BY to produce several levels of totals. GROUPING() helps you recognise subtotal and grand-total rows. This is standard PostgreSQL theory; it will become a required SQL exercise once the editor supports it.
