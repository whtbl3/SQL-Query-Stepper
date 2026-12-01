---
schema_version: 1
title: "Median and percentiles with frequency data"
description: "A shop stores compressed basket counts"
---

# Median and percentiles with frequency data

## A frequency-table row can represent many people

A shop stores compressed basket counts. One order contains 1 item, three orders contain 2, and two orders contain 5. Each row is an item-count level with its frequency, rather than one order. Expand it on paper to 1, 2, 2, 2, 5, 5. Six observations place the middle at positions 3 and 4. Both are 2, so the median is 2.

![Baskets with two items occupy positions 2 through 4. Both middle ranks lie in that one span.](/images/lessons/sql-advanced-weighted-percentiles.svg)

## SUM OVER and filtered MIN

### Locate target positions with cumulative counts

Sort by items and accumulate frequencies. The ends relation has cumulative counts 1, 4, and 6, with total n = 6. Find the smallest item count whose cumulative frequency reaches each target position. That is why filtered `MIN` works. Formulas (n + 1) / 2 and (n + 2) / 2 intentionally use integer division to find the middle positions. Use numeric when averaging the selected values.

Read the hypothetical table in item-count order. At two items the cumulative count moves from 1 to 4, so that value occupies positions 2, 3 and 4. Each row of `ends` still represents one item count. The column `n` is identical across rows because it counts all orders, rather than the number of item counts.

| items | n_orders | cume | n | covered_positions |
| ---: | ---: | ---: | ---: | --- |
| 1 | 1 | 1 | 6 | 1 |
| 2 | 3 | 4 | 6 | 2–4 |
| 5 | 2 | 6 | 6 | 5–6 |

```sql
WITH frequency(items, n_orders) AS (VALUES (1, 1), (2, 3), (5, 2)),
ends AS (
  SELECT items, SUM(n_orders) OVER (ORDER BY items) AS cume,
         SUM(n_orders) OVER () AS n
  FROM frequency
  WHERE n_orders > 0
)
SELECT (MIN(items) FILTER (WHERE cume >= (n + 1) / 2)
      + MIN(items) FILTER (WHERE cume >= (n + 2) / 2)) / 2.0 AS median
FROM ends;
```

| median |
| ---: |
| 2 |

The sample median is 2. A useful test keeps the item counts but changes the frequencies to 1, 1 and 2. Now positions 2 and 3 contain 2 and 5, giving a median of 3.5. That differs from a discrete percentile, which must return an observed value. If all frequencies are zero, exclude them before accumulating so there is no observation at any rank. `MIN` over no rows returns `NULL`. Negative frequencies in real data need a separate data-quality check.

AVG(items) over the three frequency rows gives items 1, 2 and 5 equal weight. The true mean is (1 × 1 + 2 × 3 + 5 × 2) / 6 = 17/6. Median and mean answer separate questions. Nearest-rank percentile uses position CEIL(p × n). The continuous percentile can interpolate between values. For a rolling median, first assemble the observations for each requested window and then compute the median on that subset.

## Find the median from several count summaries

In Practice, find a store that has multiple summaries for the same basket size. Group them first to get one row per store and size. Order the sizes, accumulate frequencies, and locate store 1’s two middle positions by hand. Then reduce to one output row per store.

Check an odd order count and a store with zero total frequency. An odd count gives the same middle position twice. With zero observations there is no middle position. If your Interview library includes sp-median-03, reuse cumulative positions to solve the frequency problem without expanding it into order rows.

<!-- dc:exercise id="sql-advanced-weighted-percentiles-ex1" -->
