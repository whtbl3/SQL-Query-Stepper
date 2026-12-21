---
schema_version: 1
title: "Attribution and experiment rates"
description: "A campaign uses channels X and Y"
---

# Attribution and experiment rates

## Revenue attribution and rate comparison start from different populations

A campaign uses channels X and Y. Customer A touches X, then X again, then Y before order 101 worth 90. Customer B makes order 102 worth 60 with no eligible touch. Orders has one row per purchase and touchpoints one row per contact. The attribution report must reconcile to total revenue of 150.

![Order 101 splits across two distinct channels. Order 102 retains all 60 under the unattributed category.](/images/lessons/sql-advanced-attribution-experiments.svg)

## DISTINCT and COUNT OVER

### Allocate each purchase exactly once

For last touch, rank by descending touch time within each order and break ties using touch ID. Y gets 90. For linear attribution by channel, first produce one row per order and channel. X and Y each get 45. An equal split per touch would give each touch 30 and X a total of 60. State the requested unit before deciding on `DISTINCT`.

```sql
WITH orders(order_id, customer_id, order_t, amount) AS (
  VALUES (101, 'A', 9, 90), (102, 'B', 9, 60)
), touches(customer_id, t, channel) AS (
  VALUES ('A', 1, 'X'), ('A', 3, 'X'), ('A', 6, 'Y')
), paths AS (
  SELECT DISTINCT o.order_id, o.amount, t.channel
  FROM orders o LEFT JOIN touches t ON t.customer_id = o.customer_id AND t.t < o.order_t
), credits AS (
  SELECT COALESCE(channel, 'unattributed') AS channel,
         amount::numeric / COUNT(*) OVER (PARTITION BY order_id) AS credit
  FROM paths
)
SELECT channel, SUM(credit) AS revenue FROM credits GROUP BY channel ORDER BY channel;
```

## GROUP BY on assigned participants

### Get the A/B denominator from assignments

Experiment rates answer a different question. A has two assigned users, one of whom purchases twice. B has three users, two of whom purchase. Reduce purchases to one flag per person and left join from assignments. A has 1/2 and B has 2/3. Starting from purchases removes non-buyers from the denominator. Detect a user exposed to both variants with `COUNT`(`DISTINCT` variant) > 1 per experiment and person. Whether to flag or exclude them depends on the experiment design.

## SUM and SUM(x × x) in experiments

### Keep nonbuyers when preparing revenue statistics

An account-level experiment needs count, revenue sum, and sum of squared account revenues by variant. Suppose A has three accounts with revenues 0, 20, and 40. Their sum is 60 and squared sum is 0 + 400 + 1,600 = 2,000. If the final account made transactions of 10 and 30, squaring each transaction would give 100 + 900 instead of 1,600. Aggregate to one row per account first.

Before aggregating, predict three rows after a left join from assignments and use COALESCE when nonbuyers count as zero revenue. Group by variant and use COUNT(*), SUM(revenue), and SUM(revenue * revenue). Sample variance then follows from (2,000 − 60 × 60 / 3) / (3 − 1) = 400. Sample variance is undefined for n below 2.
