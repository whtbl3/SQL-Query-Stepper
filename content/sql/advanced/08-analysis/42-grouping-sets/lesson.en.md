---
schema_version: 1
title: "GROUPING SETS, CUBE, and subtotal NULLs"
description: "Select the required report levels and distinguish a source NULL from an omitted grouping column."
---

# GROUPING SETS, CUBE, and subtotal NULLs

The report needs totals by region, totals by channel, and the grand total. One transaction has amount 5 and an unknown region. Follow it into all three result levels.

## GROUPING SETS

```sql
WITH sales(region, channel, amount) AS (
    VALUES ('North', 'web', 10), ('North', 'store', 20),
           (NULL, 'web', 5)
)
SELECT CASE
         WHEN GROUPING(region) = 1 THEN 'All regions'
         WHEN region IS NULL THEN 'Unknown region'
         ELSE region
       END AS region_label,
       channel, SUM(amount) AS revenue,
       GROUPING(region) AS region_total,
       GROUPING(channel) AS channel_total
FROM sales
GROUP BY GROUPING SETS ((region), (channel), ())
ORDER BY region_total, region_label, channel_total, channel;
```

| region_label | channel | revenue | region_total | channel_total |
| --- | --- | ---: | ---: | ---: |
| North | NULL | 30 | 0 | 1 |
| Unknown region | NULL | 5 | 0 | 1 |
| All regions | store | 20 | 1 | 0 |
| All regions | web | 15 | 1 | 0 |
| All regions | NULL | 35 | 1 | 1 |

Compare the unknown-region row with the total of 35. Both have a null channel, but the flag pairs differ. A consumer can identify the level from the flags even when the display labels are translated.

At the region level the amount belongs to the unknown region group. Since region is still a grouping key, `GROUPING(region)` is 0. At the channel level the amount joins the other web sale and contributes to 15. That grouping set omits region, so the flag is 1. The grand total across all three source rows is 35.

![The two dimensions are aggregated independently. Each row belongs to one grouping set, with no region-channel detail level.](/images/lessons/sql-advanced-42-grouping-sets.svg)

## CUBE and result labels

`CUBE(a, b)` also creates the detailed pair in addition to the two single-dimension totals and the grand total. The number of grouping sets with n dimensions is 2 to the power of n, while the result row count also depends on the data in each grouping set.

A display label such as “All regions” is useful for readers. Keep the grouping flag for downstream processing so a source value with that same text cannot be mistaken for a subtotal.

With North web 10 and store 20, CUBE(region, channel) adds detail rows (North, web, 10) and (North, store, 20) to the levels shown above. Those detail rows are outside the scope of a report that asks only for totals by region and by channel. Write out the four sets (region, channel), (region), (channel), and () before choosing CUBE.

The sample amount 5 has a source-null region but still belongs to the (region) level. Replacing every null with 'All regions' labels it the same as the grand total of 35. Check `GROUPING`(region) first. The 5 row’s flag is zero and gets 'Unknown region'. The 35 row belongs to () and gets 'All regions'.

## GROUPING SETS versus CUBE

### Select the reporting cuts explicitly

State the three business questions. How much by region? By channel? Overall? Translate them into (region), (channel) and (). North receives 10 + 20 = 30. Web combines 10 from North and 5 with a missing region, giving 15. The overall amount is 35. Check the channel-level rows before formatting totals.

CUBE(region, channel) adds the paired detail level. ROLLUP(region, channel) instead supplies pair detail and regional subtotals while omitting channel-only totals. List the grouping sets before choosing the shorthand. Use GROUPING(region) to distinguish an unknown region from a row that aggregates across regions.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/queries.html)
