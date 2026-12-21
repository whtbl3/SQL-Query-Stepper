---
schema_version: 1
title: "Build state timelines and handle missing observations"
description: "History has one row per person per observed day"
---

# Build state timelines and handle missing observations

## Turn daily snapshots into validity intervals

History has one row per person per observed day. A is bronze on days 1 and 2, gold on day 3, and bronze again on day 4. The output needs one row per continuous validity period. Bronze occurs in two separate intervals. Decide what a missing day means before compressing the history. Complete daily snapshots identify the observed change day. A sparse table needs an explicit carry-forward assumption or a narrower claim about when the change was observed.

![The second bronze period is separate because gold appears in between.](/images/lessons/sql-advanced-state-history.svg)

## LAG and LEAD

### Keep state starts and find the next boundary

First read prior_tier next to the current tier. Keep the initial day and each observed change. `LEAD` supplies the next start as the exclusive end. Inspect starts before adding `LEAD`. The periods are [1,3), [3,4), and [4, infinity). A transaction on day 3 matches only gold because the right endpoint is exclusive.

These snapshots are hypothetical. Read the input rows before merging them. On day 1, `prior_tier` is absent because there is no earlier row. The first-row rule opens an interval even if the first tier is `NULL`. For the later rows compare the current tier with the prior tier.

| customer_id | day_no | tier | prior_tier | starts |
| --- | ---: | --- | --- | --- |
| A | 1 | bronze | NULL | true |
| A | 2 | bronze | bronze | false |
| A | 3 | gold | bronze | true |
| A | 4 | bronze | gold | true |

```sql
WITH snapshots(customer_id, day_no, tier) AS (
  VALUES ('A', 1, 'bronze'), ('A', 2, 'bronze'),
         ('A', 3, 'gold'), ('A', 4, 'bronze')
), compared AS (
  SELECT *, LAG(tier) OVER (PARTITION BY customer_id ORDER BY day_no) AS prior_tier,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY day_no) AS seq
  FROM snapshots
), starts AS (
  SELECT customer_id, day_no AS valid_from, tier FROM compared
  WHERE seq = 1 OR tier IS DISTINCT FROM prior_tier
)
SELECT *, LEAD(valid_from) OVER (PARTITION BY customer_id ORDER BY valid_from) AS valid_to
FROM starts ORDER BY customer_id, valid_from;
```

| customer_id | valid_from | tier | valid_to |
| --- | ---: | --- | ---: |
| A | 1 | bronze | 3 |
| A | 3 | gold | 4 |
| A | 4 | bronze | NULL |

A transaction on day 3 meets `day_no >= valid_from` and `day_no < valid_to` in the gold interval. A `NULL` right edge on the last interval means no later change has been observed. When joining, check `valid_to IS NULL OR day_no < valid_to` alongside the lower bound. If you wait until after `LEAD` to drop day 2, that day has already become the wrong upper bound for bronze.

`GROUP BY` tier collapses bronze across the intervening gold day. To build current state from CDC, rank changes, take the latest row for each key, **then** filter tombstones. Dropping deletes first resurrects an old record. For forward fill, build the calendar and find the most recent observed time at or before each calendar row, then take the value measured there. A running `MAX` over the value itself keeps the highest measurement and is wrong after a drop.

## Build tier history with NULL values

In Practice, start at customer–day grain and write the prior tier beside the current tier. Mark each customer’s first day and actual changes. Two consecutive NULL tiers share one opening mark. After keeping the period starts, find each end from the next period start for the same customer.

Check a transaction on the change day to verify the exclusive end. Then try [Membership tier history from daily snapshots](/#/practice/interviews/cl-tier-history). That task uses completed runs as observations. A member missing from a completed snapshot breaks the period; a present member with a NULL tier follows the stated tier rule.

<!-- dc:exercise id="sql-advanced-state-history-ex1" -->
