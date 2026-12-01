---
schema_version: 1
title: "Measure a funnel in event order"
description: "The store wants to count how many people moved from view to cart to pay in that order"
---

# Measure a funnel in event order

## From product view to payment

The store wants to count how many people moved from view to cart to pay in that order. Each input row records one person’s event at a time. A views at 09:00, adds to cart at 09:05 and pays at 09:10. B views at 09:00, pays at 09:03 and only adds to cart at 09:05. C only views. The report counts **people who reach each step**, giving 3 entries, 2 carts and 1 completed path.

![A completes all three steps at 09:00, 09:05 and 09:10. B reaches the cart at 09:05, but the payment cell is empty because the 09:03 payment came before the cart. C only views, so both later cells are empty.](/images/lessons/sql-advanced-ordered-funnel.svg)

## MIN and LEFT JOIN

### Take the earliest valid time at each step

Start from each person’s first view. Join only to cart events strictly later than that time and take their minimum. Continue from the cart to payment. `LEFT JOIN` preserves users without a cart as rows with a missing time, so they still count at the view step. A person can add to cart several times, but `MIN` with `GROUP BY` on `user_id` reduces all of that person's valid carts to one time. That is why each intermediate result ends at one row per user. Check the times before counting.

Use the hypothetical events above, where `t` is minutes after 09:00. Each stage retains one row per viewer. `viewed` contains the view time. `carted` finds a cart after the view, and `paid` finds a payment after the cart. Put all three times beside one another to verify each user before counting.

| user_id | t_view | t_cart | t_pay |
| --- | ---: | ---: | ---: |
| A | 0 | 5 | 10 |
| B | 0 | 5 | NULL |
| C | 0 | NULL | NULL |

```sql
WITH events(user_id, step, t) AS (
  VALUES ('A', 'view', 0), ('A', 'cart', 5), ('A', 'pay', 10),
         ('B', 'view', 0), ('B', 'pay', 3), ('B', 'cart', 5),
         ('C', 'view', 0)
), viewed AS (
  SELECT user_id, MIN(t) AS t_view FROM events WHERE step = 'view' GROUP BY user_id
), carted AS (
  SELECT v.user_id, MIN(e.t) AS t_cart
  FROM viewed v LEFT JOIN events e
    ON e.user_id = v.user_id AND e.step = 'cart' AND e.t > v.t_view
  GROUP BY v.user_id
), paid AS (
  SELECT c.user_id, MIN(e.t) AS t_pay
  FROM carted c LEFT JOIN events e
    ON e.user_id = c.user_id AND e.step = 'pay' AND e.t > c.t_cart
  GROUP BY c.user_id
)
SELECT COUNT(*) AS viewed, COUNT(t_cart) AS carted, COUNT(t_pay) AS paid
FROM carted JOIN paid USING (user_id);
```

| viewed | carted | paid |
| ---: | ---: | ---: |
| 3 | 2 | 1 |

B reaches the cart even though the payment in the source does not fit the required path. C still counts as a viewer. These are counts of people at each step: 1/3 paid among viewers, while 1/2 paid among those who reached the cart.

Follow C to see how one missing time carries into the next step. In `carted`, none of C's events meets the cart condition, so `LEFT JOIN` keeps C with `NULL` in the columns from `e`, and `MIN(e.t)` for that group returns `NULL`. In `paid`, C's condition `e.t > c.t_cart` becomes `e.t > NULL`. A comparison with `NULL` yields UNKNOWN rather than true, so no payment matches and C's `t_pay` is `NULL` as well. In the final `SELECT`, `COUNT(*)` counts every row, which means all three viewers. `COUNT(t_cart)` and `COUNT(t_pay)` skip `NULL`, so they count only the people with a time at that step.

The `>` comparison is strict. A payment with the same timestamp as the cart is not accepted. If the business treats two steps at the same time as being in order, switch to `>=` and record that rule next to the report.

The condition `e.step = 'cart' AND e.t > v.t_view` must stay in `ON`. `ON` decides which `events` rows attach to each person, and a person with no matching row is still kept with `NULL`. `WHERE` runs after the join and filters the joined rows themselves. Try leaving `ON e.user_id = v.user_id` and moving the other two conditions to the `WHERE` clause of `carted`. C's only joined row is the view, `e.step = 'cart'` is false, and C drops out of `carted`. The final count reads from `carted`, so C also disappears from the view step.

| Cart condition placed in | viewed | carted | paid |
| --- | ---: | ---: | ---: |
| `ON` (query above) | 3 | 2 | 1 |
| `WHERE` | 2 | 2 | 1 |

With the condition in `WHERE`, the paid share of viewers becomes 1/2 instead of 1/3, because people who never reached the cart have left the denominator.

Counting distinct users independently by event type includes B at pay because it loses the order of steps. For same-session funnels, match session_id too. If each stage has a separate deadline, such as pay within ten minutes of any cart, keep the candidate carts. The earliest cart can miss a valid path through a later one.

### When the earliest milestone is no longer sufficient

Change the requirement to a payment within ten minutes of **any** eligible cart, meaning a cart after the view. When the requirement only constrains order, the earliest cart is a safe anchor, since any payment after a later cart also comes after the earliest one. A time limit breaks that argument. The new hypothetical log has two people. A views at minute 0, adds a cart at minutes 5 and 30, then pays at minute 35. B views at minute 0, adds a cart at minute 5 and pays at minute 20. Keeping only A's cart at minute 5 before looking for a payment leaves a 30-minute gap, so A would not complete. The query below lists every cart–payment pair in order, with the cart after the view, and records the gap for each pair.

```sql
WITH events(user_id, step, t) AS (
  VALUES ('A', 'view', 0), ('A', 'cart', 5), ('A', 'cart', 30), ('A', 'pay', 35),
         ('B', 'view', 0), ('B', 'cart', 5), ('B', 'pay', 20)
), viewed AS (
  SELECT user_id, MIN(t) AS t_view FROM events WHERE step = 'view' GROUP BY user_id
)
SELECT v.user_id, c.t AS t_cart, p.t AS t_pay, p.t - c.t AS elapsed_minutes,
       p.t - c.t <= 10 AS within_10_minutes
FROM viewed AS v
JOIN events AS c ON c.user_id = v.user_id AND c.step = 'cart' AND c.t > v.t_view
JOIN events AS p ON p.user_id = c.user_id AND p.step = 'pay' AND p.t > c.t
ORDER BY v.user_id, t_cart;
```

| user_id | t_cart | t_pay | elapsed_minutes | within_10_minutes |
| --- | ---: | ---: | ---: | --- |
| A | 5 | 35 | 30 | false |
| A | 30 | 35 | 5 | true |
| B | 5 | 20 | 15 | false |

A's pair 5→35 is 30 minutes apart and fails. The pair 30→35 is 5 minutes apart and passes, so A completes through the later cart. B has one pair, 15 minutes apart, so B does not complete. One person can have several passing pairs, for example if A added to cart again at minute 32. So do not count rows of the pair table. For each viewer, ask whether at least one passing pair exists. `EXISTS` is true when its subquery returns at least one row.

```sql
WITH events(user_id, step, t) AS (
  VALUES ('A', 'view', 0), ('A', 'cart', 5), ('A', 'cart', 30), ('A', 'pay', 35),
         ('B', 'view', 0), ('B', 'cart', 5), ('B', 'pay', 20)
), viewed AS (
  SELECT user_id, MIN(t) AS t_view FROM events WHERE step = 'view' GROUP BY user_id
)
SELECT COUNT(*) AS viewed,
       COUNT(*) FILTER (WHERE EXISTS (
         SELECT 1
         FROM events AS c
         JOIN events AS p
           ON p.user_id = c.user_id AND p.step = 'pay'
          AND p.t > c.t AND p.t <= c.t + 10
         WHERE c.user_id = v.user_id AND c.step = 'cart' AND c.t > v.t_view
       )) AS paid_within_10
FROM viewed AS v;
```

| viewed | paid_within_10 |
| ---: | ---: |
| 2 | 1 |

The subquery runs for each row of `viewed` and uses that row's `v.user_id` and `v.t_view`. `FILTER (WHERE EXISTS (...))` only asks yes or no, so A contributes exactly 1 however many pairs pass, and B contributes 0. Another approach is to group the pair table by `user_id` and count the people with at least one `within_10_minutes` row that is true.
