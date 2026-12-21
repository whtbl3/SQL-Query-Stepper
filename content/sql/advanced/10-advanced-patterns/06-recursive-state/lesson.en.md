---
schema_version: 1
title: "Compute stateful sequences with recursive CTEs"
description: "A store has five days with forecast promotion gains of 4, 9, 4, 7 and 3"
---

# Compute stateful sequences with recursive CTEs

## When the next answer depends on the previous computed result

A store has five days with forecast promotion gains of 4, 9, 4, 7 and 3. Promotions cannot run on adjacent days. The report needs the maximum gain. Days 2 and 4 yield 16. Days 1, 3 and 5 yield 11. We need a way to solve longer sequences without enumerating every schedule manually.

![Each row carries two answers through that day. The 16 path takes day 4 and skips day 5.](/images/lessons/sql-advanced-recursive-state.svg)

## WITH RECURSIVE and GREATEST

### Carry exactly the two states the next decision needs

If we skip today, yesterday’s best schedule could have taken or skipped yesterday. Choose the larger. If we take today, yesterday must have been skipped, so add today’s gain to that state. Compute through day 3 on paper. Skip is 9 from taking day 2. Take is 4 from day 1 plus 4 on day 3, or 8. These two values suffice for day 4.

```sql
WITH RECURSIVE gains(day_no, gain) AS (
  VALUES (1, 4), (2, 9), (3, 4), (4, 7), (5, 3)
), states(day_no, skip_value, take_value) AS (
  SELECT 1, 0, gain FROM gains WHERE day_no = 1
  UNION ALL
  SELECT g.day_no, GREATEST(s.skip_value, s.take_value), s.skip_value + g.gain
  FROM states s JOIN gains g ON g.day_no = s.day_no + 1
)
SELECT day_no, GREATEST(skip_value, take_value) AS best_so_far
FROM states ORDER BY day_no;
```

Read both state columns before the final best value of 16. The sample needs consecutive indexes. Use `ROW_NUMBER` over real dates when adjacency means adjacent records. Choosing the two largest gains independently may violate adjacency. A voucher task uses the same reasoning but carries amount reached and voucher count as state rather than day. Exponential smoothing depends on yesterday’s **computed smoothed value**. `LAG` of raw observations provides yesterday’s measurement and cannot supply that state.

## States for denominations and capacity

### Change what the state carries while keeping the recurrence approach

With vouchers worth 1, 3, and 4, pay 6 using the fewest. Greedily taking the largest gives 4 + 1 + 1, using three vouchers. Two 3s are better. Carry amount reached and vouchers used. Start at (0, 0) and add a denomination per step without exceeding 6. Inspect states that reach 6, then minimize the number used. Positive denominations ensure progress and the target amount provides a bound.

For items (weight, value) (2, 6), (3, 7), (4, 8) and capacity 5, visit items in ID order. Each state carries the next position, weight used and total value. Branch into skipping or taking, advancing position in both branches. Take only within capacity. The first two items give the best value 13. Staying at the same position after a take would permit using an item multiple times. On larger inputs, consolidate states with the same position and weight, keeping the best value for each.

For vouchers, UNION can remove states with equal amount and voucher count. Keep both columns because reaching the same amount using two versus three vouchers produces distinct solution qualities. Read the amount = 6 rows before taking MIN.

```sql
WITH RECURSIVE denominations(value) AS (VALUES (1), (3), (4)),
states(amount, used) AS (
  SELECT 0, 0
  UNION
  SELECT s.amount + d.value, s.used + 1
  FROM states s CROSS JOIN denominations d
  WHERE s.amount + d.value <= 6
)
SELECT MIN(used) AS vouchers FROM states WHERE amount = 6;
```

For the bag, create two choices, 0 and 1, for every item. Skipping adds zero weight and value. Taking must respect capacity. Increment processed each time so the previous item cannot reappear. Before taking MAX, inspect final states with weight 5 and verify value 13.

```sql
WITH RECURSIVE items(id, weight, value) AS (VALUES (1, 2, 6), (2, 3, 7), (3, 4, 8)),
choices(take) AS (VALUES (0), (1)),
states(processed, weight_used, value_got) AS (
  SELECT 0, 0, 0
  UNION
  SELECT i.id, s.weight_used + c.take * i.weight, s.value_got + c.take * i.value
  FROM states s JOIN items i ON i.id = s.processed + 1
  CROSS JOIN choices c
  WHERE s.weight_used + c.take * i.weight <= 5
)
SELECT MAX(value_got) AS best_value FROM states WHERE processed = 3;
```

| processed | states (weight_used, value_got) |
| ---: | --- |
| 0 | (0, 0) |
| 1 | (0, 0), (2, 6) |
| 2 | (0, 0), (2, 6), (3, 7), (5, 13) |
| 3 | (0, 0), (2, 6), (3, 7), (4, 8), (5, 13) |

At step 2, state (5, 13) has taken both earlier items. At step 3, taking the next item would reach weight 9 and fail the bound, while skipping it preserves (5, 13). The third item can only produce (4, 8) from the empty state. Inspect the table to verify the option to **skip an item**. Omitting that branch can remove the optimal result. The final value is 13. This state space can grow quickly, so use the sample to check the logic on a small input.
