---
schema_version: 1
title: "Churn, growth and revenue by cohort age"
description: "A service has active subscribers A and B in January"
---

# Churn, growth and revenue by cohort age

## Identify who can be lost at the start of a period

In the retention lesson, we froze the signup cohort before counting who came back. Keep that habit here and set the denominator before joining. This time the population is **everyone active at the start of the period**, and the question is how many of those people left.

A service has active subscribers A and B in January. February has A and C. Management asks how many of the opening customers were lost. Each monthly_active row is one active subscriber in a closed month. A appears in both, B only in January and C only in February. February lost B, retained A and added C. The headline count stays at two while membership changes.

![A is retained, B leaves the opening population and C appears only at the end.](/images/lessons/sql-advanced-growth-value.svg)

## LEFT JOIN and the opening population

### Count churn and distinguish first-time from returning customers

Keep A and B on the left and match the same person in February. C can add to growth but could not leave January’s population. Predict start_count = 2, lost_count = 1, and churn = 50%. To determine whether C is new or resurrected, look up their first observed month. With activity in December, none in January, and a return in February, C is resurrected. The end of this section has a query that does this classification.

```sql
WITH monthly_active(user_id, active_month) AS (
  VALUES ('A', DATE '2026-01-01'), ('B', DATE '2026-01-01'),
         ('A', DATE '2026-02-01'), ('C', DATE '2026-02-01')
), opening AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-01-01'
), closing AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-02-01'
)
SELECT COUNT(*) AS start_count,
       COUNT(*) FILTER (WHERE c.user_id IS NULL) AS lost_count,
       ROUND(100.0 * COUNT(*) FILTER (WHERE c.user_id IS NULL)
             / NULLIF(COUNT(*), 0), 1) AS churn_pct
FROM opening o LEFT JOIN closing c USING (user_id);
```

### Why is C outside the denominator?

Read C in the hypothetical activity table below. C appears in February, but the churn report starts from January’s active users. Each joined row represents a person in `opening`. B has an empty closing side and contributes to the lost count. C does not appear in the join because C was absent at the start.

| user_id | in_january | in_february | counted_as_lost |
| --- | --- | --- | --- |
| A | true | true | false |
| B | true | false | true |
| C | false | true | false |

| start_count | lost_count | churn_pct |
| ---: | ---: | ---: |
| 2 | 1 | 50.0 |

Change the opening month to a month with no active users. The aggregate still returns one row with zero opening and lost counts. A `SELECT` with aggregate functions and no `GROUP BY` treats the whole input as one group, so it always returns exactly one row, even when the input is empty. The rate is `NULL` because `NULLIF` prevents division by zero and there is no opening population. With raw events, build one row per user and month before joining so multiple events do not repeat the same user.

Using `INNER JOIN` removes B before counting and produces 0/1. Keep the lost customer so the denominator still represents the two people who started the period.

### Classify the people at the end of the period

Churn starts from the opening population. Questions about new customers start from the closing population, and each person active in February falls into one of three groups. Someone in the opening population is **retained**. Someone absent in January whose earliest active month is February is **new**. Someone absent in January who was active at some earlier time is **resurrected**. To show all three groups, the data below adds D, who was active in December, absent in January and back in February. The opening population is still A and B, so the churn result above does not change.

`first_month` reduces each person's full history to one row with `MIN(active_month)`. `closing` sits on the left so every closing person stays, and the `LEFT JOIN` to `opening` shows who was present at the start. The `CASE` tests retained first. A's earliest month is also before February, so with that branch later A would be misclassified as resurrected.

```sql runnable
WITH monthly_active(user_id, active_month) AS (
  VALUES ('A', DATE '2026-01-01'), ('B', DATE '2026-01-01'),
         ('A', DATE '2026-02-01'), ('C', DATE '2026-02-01'),
         ('D', DATE '2025-12-01'), ('D', DATE '2026-02-01')
), first_month AS (
  SELECT user_id, MIN(active_month) AS first_active_month
  FROM monthly_active GROUP BY user_id
), opening AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-01-01'
), closing AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-02-01'
)
SELECT c.user_id, f.first_active_month,
       CASE WHEN o.user_id IS NOT NULL THEN 'retained'
            WHEN f.first_active_month = DATE '2026-02-01' THEN 'new'
            ELSE 'resurrected'
       END AS closing_status
FROM closing AS c
JOIN first_month AS f ON f.user_id = c.user_id
LEFT JOIN opening AS o ON o.user_id = c.user_id
ORDER BY c.user_id;
```

| user_id | first_active_month | closing_status |
| --- | --- | --- |
| A | 2026-01-01 | retained |
| C | 2026-02-01 | new |
| D | 2025-12-01 | resurrected |

C is new because C's earliest month is February. D is resurrected because D's history includes December. This classification is only correct when the source reaches far enough into the past. If the data started in January, D would be misclassified as new.

## Net Revenue Retention and Gross Revenue Retention

### Keep the opening customers and measure how much revenue remains

Give the same customers monthly payments. A and B each pay 100 in January. In February A rises to 130, B stops paying, and C contributes 200. Overall revenue rises from 200 to 330. Did revenue from A and B grow as well? Start with the opening customer population before comparing amounts.

The `opening` branch supplies A and B and their January revenue. A `LEFT JOIN` to February gives A 130 and B `NULL` because B has no February row. In this example, a missing row means no revenue, so `COALESCE` records zero for B. C stays outside this calculation because C was absent at the start.

The last column tries another way to count February revenue. For A, retain at most the January amount of 100. For B, retain zero. When we sum this column, A's expansion does not offset the lost revenue from B.

| user_id | opening_revenue | closing_revenue | capped_closing_revenue |
| --- | ---: | ---: | ---: |
| A | 100 | 130 | 100 |
| B | 100 | 0 | 0 |

*Net revenue retention* (NRR) is `(130 + 0) / 200 = 65%`. *Gross revenue retention* (GRR) is `(100 + 0) / 200 = 50%`. The measures handle A's extra 30 differently before summing. Both divide by the same 200 from the opening population.

```sql runnable
WITH monthly_revenue(user_id, revenue_month, revenue) AS (
    VALUES ('A', DATE '2026-01-01', 100), ('B', DATE '2026-01-01', 100),
           ('A', DATE '2026-02-01', 130), ('C', DATE '2026-02-01', 200)
), opening AS (
    SELECT user_id, revenue
    FROM monthly_revenue
    WHERE revenue_month = DATE '2026-01-01'
), paired AS (
    SELECT o.user_id, o.revenue AS opening_revenue,
           COALESCE(c.revenue, 0) AS closing_revenue
    FROM opening AS o
    LEFT JOIN monthly_revenue AS c
      ON c.user_id = o.user_id AND c.revenue_month = DATE '2026-02-01'
)
SELECT SUM(opening_revenue) AS opening_revenue,
       SUM(closing_revenue) AS closing_revenue,
       ROUND(100.0 * SUM(closing_revenue)
             / NULLIF(SUM(opening_revenue), 0), 1) AS nrr_pct,
       ROUND(100.0 * SUM(CASE WHEN closing_revenue > opening_revenue
                             THEN opening_revenue ELSE closing_revenue END)
             / NULLIF(SUM(opening_revenue), 0), 1) AS grr_pct
FROM paired;
```

| opening_revenue | closing_revenue | nrr_pct | grr_pct |
| ---: | ---: | ---: | ---: |
| 200 | 130 | 65.0 | 50.0 |

For overall revenue growth, include C's 200 in February. Revenue rises to 330 even though NRR for the opening population is 65%. The measures describe different customer populations.

## Cumulative revenue by cohort age

### Keep the acquisition population in the denominator

Suppose A and B also joined the service in January. For their cohort, January is age 0 and February is age 1. Age 0 has 200 from A and B. Age 1 adds 130 from A. B remains a member of the original population without a new payment. C joined later, so C's revenue is outside the January cohort.

Create the two observed ages in `months` and use `CROSS JOIN` to pair them with both opening members. Each age has two cells, one for A and one for B. Attach revenue with a `LEFT JOIN`. B's cell at age 1 has no payment and still remains. `by_age` adds the revenue at each age and counts both members.

The final query uses `SUM(...) OVER` to accumulate revenue from age 0 through the current age. At age 1, observed revenue totals 330. Divide by the original two users to get 165 in revenue per acquired user (*observed LTV* through age 1). Dividing February revenue by that month's paying users gives 130, a measure with a different denominator and time range.

```sql runnable
WITH monthly_revenue(user_id, revenue_month, revenue) AS (
    VALUES ('A', DATE '2026-01-01', 100), ('B', DATE '2026-01-01', 100),
           ('A', DATE '2026-02-01', 130), ('C', DATE '2026-02-01', 200)
), opening AS (
    SELECT user_id, revenue
    FROM monthly_revenue
    WHERE revenue_month = DATE '2026-01-01'
), months(cohort_age, revenue_month) AS (
    VALUES (0, DATE '2026-01-01'), (1, DATE '2026-02-01')
), by_age AS (
    SELECT m.cohort_age, COUNT(*) AS cohort_size,
           COALESCE(SUM(r.revenue), 0) AS period_revenue
    FROM months AS m CROSS JOIN opening AS o
    LEFT JOIN monthly_revenue AS r
      ON r.user_id = o.user_id AND r.revenue_month = m.revenue_month
    GROUP BY m.cohort_age
)
SELECT cohort_age, cohort_size, period_revenue,
       SUM(period_revenue) OVER (
           ORDER BY cohort_age ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS cumulative_revenue,
       ROUND(SUM(period_revenue) OVER (
           ORDER BY cohort_age ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) / cohort_size, 2) AS observed_ltv
FROM by_age
ORDER BY cohort_age;
```

| cohort_age | cohort_size | period_revenue | cumulative_revenue | observed_ltv |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 2 | 200 | 200 | 100.00 |
| 1 | 2 | 130 | 330 | 165.00 |

The division by `cohort_size` keeps its fraction because of data types, not because of `ROUND`. The `revenue` column is `integer`. `SUM` of an `integer` returns `bigint`, so `period_revenue` is `bigint`. `SUM(period_revenue) OVER (...)` adds a `bigint` column and returns `numeric`. Dividing a `numeric` by `cohort_size`, a `bigint` from `COUNT(*)`, is decimal division, so 330 / 2 gives 165.00. With only one level of `SUM` over an `integer` column, the division is `bigint / bigint`, and PostgreSQL drops the fraction before rounding. With revenue of 201 for two people, `ROUND(SUM(revenue) / COUNT(*), 2)` prints 100.00 instead of 100.50, which is wrong yet still looks like two decimal places. Write `1.0 * SUM(...)` or `SUM(...)::numeric` so the division does not depend on the source column's type, as with `100.0 *` in the retention lesson.

Compare cohorts at the same observed age. The report closes at the end of February, which is why `months` excludes March. Adding age 2 with zero would treat a month we have yet to observe as a completed month with no revenue.

## Projected LTV by acquisition channel

### Align the units of AOV, frequency and lifetime

Suppose acquisition channel X has 3 customers, 6 orders and revenue of 300 in one month, and the model uses an expected four-month buying lifetime. AOV is 300/6 = 50 per order. Frequency is 6/3 = 2 orders per customer per month. Multiplying 50 × 2 × 4 gives 400 per customer over the projected life. This estimate assumes frequency and order value persist. A lifetime measured in years needs conversion to the same units as frequency.

Build the inputs at the same window and channel, verify eligible purchases, and join to a lifespan estimate with one row per channel. Inspect AOV and frequency separately before multiplying. Dividing 300 by three customers already gives 100 per customer per month. Treating 100 as AOV would count order frequency twice.

LTV by channel tells us where investment may pay off. With one row per channel, there is still no contact list. The RFM lesson goes back to individual orders to find each customer’s order count, total spend, and latest order.
