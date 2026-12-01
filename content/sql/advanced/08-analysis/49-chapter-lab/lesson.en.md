---
schema_version: 1
title: "Build a multi-level sales report"
description: "Show regional and grand totals even when channel data is missing."
---

# Build a multi-level sales report

A report needs sales by region and channel, regional subtotals, and a grand total. One sale has no channel on record. Looking only at channel, we see null both for the missing channel and for the regional subtotal. The two rows need different labels.

## ROLLUP and GROUPING

### Distinguish missing values from subtotals

```sql
WITH sales(region, channel, amount) AS (
  VALUES ('North', 'web', 60), ('North', NULL, 40), ('South', 'web', 30)
)
SELECT
  CASE WHEN GROUPING(region) = 1 THEN 'ALL'
       ELSE region END AS region_label,
  CASE WHEN GROUPING(channel) = 1 THEN 'ALL'
       ELSE COALESCE(channel, 'UNKNOWN') END AS channel_label,
  SUM(amount) AS amount,
  GROUPING(region, channel) AS grouping_mask
FROM sales
GROUP BY ROLLUP (region, channel)
ORDER BY GROUPING(region, channel), region_label, channel_label;
```

Find the two North rows labeled UNKNOWN and ALL. The first has amount 40 and grouping mask 0 because SQL still groups by channel. The second has amount 100 and mask 1 because channel is omitted at that level. The grand total is 130 with mask 3 because both region and channel are omitted.

![Both North rows can show a null channel before labels are applied. The grouping flag distinguishes their origins.](/images/lessons/sql-advanced-49-chapter-lab.svg)

If accounting only needs detail and a grand total, replace the grouping clause with GROUPING SETS ((region, channel), ()). Check that the two regional subtotals disappear and the detail with a missing channel still shows 40.

**Initial result**

| region_label | channel_label | amount | grouping_mask |
| --- | --- | --- | --- |
| North | UNKNOWN | 40 | 0 |
| North | web | 60 | 0 |
| South | web | 30 | 0 |
| North | ALL | 100 | 1 |
| South | ALL | 30 | 1 |
| ALL | ALL | 130 | 3 |

## GROUPING and subtotal reconciliation

### Identify the level of each row before labeling

Write North’s output before running. North web is 60, North with missing channel is 40, and the North subtotal is 100. COALESCE(channel, 'ALL') incorrectly labels both 40 and 100 as ALL. Read GROUPING(channel) first. Flag 1 marks a level without channel, while flag 0 keeps channel as a grouping dimension and can represent missing input.

When switching to `GROUPING SETS`, count rows per level before reconciling amounts. Omitting regional subtotals keeps three detail rows and the grand total 130. If the 40 disappears, inspect filters that removed null channel data before aggregation.
