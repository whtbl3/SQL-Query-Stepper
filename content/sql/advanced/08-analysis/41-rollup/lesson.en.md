---
schema_version: 1
title: "ROLLUP and ordered subtotal levels"
description: "Predict the detail, subtotals, and grand total before reading the query."
---

# ROLLUP and ordered subtotal levels

North has sales of 10 on the web and 20 in the store. South has 5 on the web. The report needs each detail group, each region's total, and the grand total.

## ROLLUP

```sql
WITH sales(region, channel, amount) AS (
    VALUES ('North', 'web', 10), ('North', 'store', 20),
           ('South', 'web', 5)
)
SELECT region, channel, SUM(amount) AS revenue,
       GROUPING(region) AS region_total,
       GROUPING(channel) AS channel_total
FROM sales
GROUP BY ROLLUP(region, channel)
ORDER BY region_total, region, channel_total, channel;
```

| region | channel | revenue | region_total | channel_total |
| --- | --- | ---: | ---: | ---: |
| North | store | 20 | 0 | 0 |
| North | web | 10 | 0 | 0 |
| North | NULL | 30 | 0 | 1 |
| South | web | 5 | 0 | 0 |
| South | NULL | 5 | 0 | 1 |
| NULL | NULL | 35 | 1 | 1 |

Select the two rows with flags `(0, 1)` to read the region totals. South has amount 5 at both channel and region level because there is only one transaction in that region. The amounts are equal while the rows still describe different levels.

The detail rows are 10, 20 and 5. Grouping by region alone yields North 30 and South 5. Removing the region dimension yields 35. The regional subtotals have `channel_total = 1` because channel was not used in those grouping sets.

![Each sale contributes to multiple grouping levels. Repeated connectors point to the same North subtotal and grand total, which each appear once in the SQL output.](/images/lessons/sql-advanced-41-rollup.svg)

`ROLLUP(region, channel)` includes the full pair, its prefix `(region)`, and the empty grouping set. Reverse the columns and the subtotal changes from region to channel. If you need both subtotal types, ask for those grouping sets explicitly.

An omitted grouping column and a source NULL can look the same. Keep GROUPING flags to identify each level. When summing rows from the report, select a single level to avoid counting each transaction more than once.

## GROUPING and subtotal levels

### Follow one sale across three report levels

The North web sale of 10 contributes to its detail group, the North subtotal of 30 and the grand total of 35. ROLLUP requests several sets of groups, so a sale can contribute to several output rows. Reconcile one level at a time. The details 10 + 20 + 5 give 35. Adding subtotals 30 and 5 and grand total 35 would count every sale three times.

Reverse the order to ROLLUP(channel, region) and predict the middle level. The report now subtotals web and store rather than North and South. To interpret a null channel, read GROUPING(channel). Flag 1 marks an omitted grouping dimension. Flag 0 keeps the dimension, so null may come from missing source data.

Add a North sale with a null channel and amount 4. The report now has North, `NULL`, 4 with `GROUPING`(channel) = 0 and North, `NULL`, 34 with `GROUPING`(channel) = 1. Both display a null channel, but 4 is sales with an unknown channel and 34 is the sum across North channels.

With the amounts 10, 20 and 5 above, detail already sums to 35. Region totals give 30 + 5 = 35, and the grand total is 35. Summing all six rows gives 105 because each amount is counted three times. Reconcile one level or read the single grand-total row.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/queries.html)
