---
schema_version: 1
title: CTEs — Writing a query in steps
description: 'Lesson 09: WITH, several CTEs, how they compare with derived tables, their scope, and a calendar-grid anti-join.'
---

# Lesson 09. CTEs — Common Table Expressions

When a query holds several nested subqueries, its logic can be hard to follow. A **CTE** lets you name intermediate results at the top of the statement with `WITH`, splitting the problem into clear steps.

## WITH

### Name the counts before filtering them

To see the statuses with at least 30 orders, we could write a subquery in FROM. Or we can write a CTE:

Start inside `WITH`. Once the orders have been grouped by status, imagine a small table with the two columns `status` and `order_count`.

![status_counts contains five counts. The outer SELECT reads that result and keeps 36 and 30.](/images/lessons/sql-cte.svg)

Follow `order_count` from the named intermediate result into the outer filter. The diagram shows the result used to reason about the query. PostgreSQL can fold a CTE into the main query when planning execution.

```sql runnable
WITH status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
)
SELECT status, order_count
FROM status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

The CTE contains all five status counts. The outer query sees `order_count` as an existing column and keeps 36 for `completed` and 30 for `placed`. If the result surprises you, keep the `WITH` definition and first select from `status_counts` without the filter. The name makes a separate stage visible within the same SQL statement.

Follow `order_count` from the grouping of `orders` to the filter on `status_counts`. The outer query can use the count as a column.

## Two CTEs, one built on the other

Suppose we want the stock value of the first five products, and then keep only those worth 4,000 USD or more:

Follow product 3 through both stages. First work out its inventory value from its price and stock. Then see whether the second CTE keeps it.

```sql runnable
WITH inventory_values AS (
    SELECT product_id, name,
           unit_price * stock_quantity AS inventory_value
    FROM products
    WHERE product_id BETWEEN 1 AND 5
), high_inventory AS (
    SELECT product_id, name, inventory_value
    FROM inventory_values
    WHERE inventory_value >= 4000
)
SELECT product_id, name, inventory_value
FROM high_inventory
ORDER BY inventory_value DESC, product_id;
```

| product_id | name | inventory_value |
|---:|---|---:|
| 1 | Product 1 | 7575.00 |
| 4 | Product 4 | 5200.00 |
| 3 | Product 3 | 4120.00 |

Product 3 has price 40 and stock 103, giving 4,120 in `inventory_values`. The next CTE keeps it because it clears 4,000. Product 2, valued at 3,060, stops there. If the threshold changes, look in `high_inventory`. If the definition of inventory value changes, look in `inventory_values` and check the effect on the rows that cross the threshold.

## CTEs with GROUP BY

```sql runnable
WITH selected_orders AS (
    SELECT order_id, status FROM orders WHERE order_id BETWEEN 1 AND 5
), status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM selected_orders GROUP BY status
)
SELECT status, order_count
FROM status_counts
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 3 |
| placed | 1 |
| shipped | 1 |

Here the scope is **the first five orders**, not all 120. A query should state its scope clearly so no one draws the wrong conclusion.

## CTEs, derived tables and views

A derived table is a subquery in a query's FROM. A CTE is a temporary named result that lives within one statement. A **view** is a database object whose query definition is stored for reuse. A CTE does not exist once the statement has finished.

Suppose two reports need `paid_counts`. WITH `paid_counts` AS (...) names a result within the statement; FROM (...) AS `paid_counts` names it at the join site. A second report cannot see either temporary name. Creating a `paid_counts` view gives both statements a database object they can query.

## How PostgreSQL executes a CTE

### Two steps in the query, one place to apply the filters

Return to the first five orders in Chalkline Store. We need the completed orders in that set. `small_order_set` gives us two steps to read. First restrict the IDs to 1 through 5. Then check the status of orders within that range.

```sql runnable
WITH small_order_set AS (
    SELECT order_id, status
    FROM orders
    WHERE order_id BETWEEN 1 AND 5
)
SELECT order_id, status
FROM small_order_set
WHERE status = 'completed'
ORDER BY order_id;
```

| order_id | status |
| ---: | --- |
| 1 | completed |
| 2 | completed |
| 3 | completed |

We can replace the last query with `SELECT * FROM small_order_set ORDER BY order_id` to inspect all five rows before the status check. That is useful for debugging the SQL. At execution time, PostgreSQL can apply the ID and status conditions directly against `orders`. It need not assemble five rows and read that separate result to filter them. Folding the CTE into the main query is also called *inlining*.

### When two parts of the report use the same result

Suppose a report wants both the number of orders with IDs 1 through 5 and the number of those that are completed. If two counts read `small_order_set`, the first needs five rows and the second keeps three. In PostgreSQL 16, a non-recursive `SELECT` CTE without volatile functions is folded by default when referenced once. A *volatile* function can return a different value on each call even with the same input, for example `random()`. If `small_order_set` also had a column `random() AS r`, folding the CTE could make each reader call `random()` separately and see different values of `r`, so PostgreSQL does not fold such a CTE. With several references it is computed separately by default so all readers can share its result. This is *materialization*. A filter belonging to one reader, such as `status = 'completed'`, cannot narrow the shared result because the other reader still needs all five rows.

For a CTE that PostgreSQL can fold, `AS MATERIALIZED` requests a separate calculation and `AS NOT MATERIALIZED` requires folding into each place that reads it, even when the CTE is referenced several times. Folding can move a reader's filter closer to the source table, but it can also repeat work at each reference. After the EXPLAIN lesson, run `EXPLAIN` on the example above and compare the plan after changing `AS (` to `AS MATERIALIZED (`. Look for whether the status condition sits on the scan of `orders` or the scan of the named result. [PostgreSQL 16 — CTE materialization](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-CTE-MATERIALIZATION)

## Recursive CTEs

PostgreSQL supports `WITH RECURSIVE` for category trees or management chains of many levels. **The Chalkline editor does not run recursive CTEs yet**, so the practice exercises here use only non-recursive CTEs.

Maya manages Leo, and Leo manages Ava. One join from Maya finds Leo. To reach Ava, use Leo’s row as the input of the next pass. A recursive CTE repeats that step until there are no new reports.

## CTEs and inspecting intermediate results

### Find shoppers with at least two completed orders

Orders 101 and 102 are completed for customer 1. Customer 2 has one completed order and a draft. Completed order 105 is a guest checkout. For a report about registered shoppers, first keep 101, 102 and 103. Counting by shopper gives two for ID 1 and one for ID 2. The threshold of two keeps customer 1.

| Step | Row grain | Expected check |
| --- | --- | --- |
| completed_orders | One completed order with a customer | 101, 102, 103 |
| customer_counts | One customer with a completed order | (1, 2), (2, 1) |
| Final SELECT | One customer meeting the threshold | (1, 2) |

```sql runnable
WITH purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'),
           (103, 2, 'completed'), (104, 2, 'draft'),
           (105, NULL, 'completed')
), completed_orders AS (
    SELECT order_id, customer_id
    FROM purchases
    WHERE status = 'completed' AND customer_id IS NOT NULL
), customer_counts AS (
    SELECT customer_id, COUNT(*) AS order_count
    FROM completed_orders GROUP BY customer_id
)
SELECT customer_id, order_count
FROM customer_counts
WHERE order_count >= 2
ORDER BY customer_id;
```

If ID 2 appears, temporarily replace the last statement with `SELECT` * `FROM` `completed_orders` `ORDER BY` `order_id`. Seeing 104 pinpoints the draft filter. If that preview is correct, inspect `customer_counts`. Keep the original WITH when reading each stage because the names are scoped to one statement. This locates the failing step before changing the entire query.

## Generated grids and anti-joins

Chalkline Store reconciles payments daily. The operations team needs to see which monitored payment methods had no successful charge on which day. The example uses five illustrative transactions with columns from `payments`. The report needs one row per **missing UTC day and method**. A failed transaction or a refund does not fill a cell.

### Define the methods and calendar

A **missing entity** question might ask which methods have never recorded a payment. This report asks which method is missing **on which day**. A bank transfer on Friday can coexist with a missing Thursday. Start by defining both lists before reading the transactions.

The business supplies the watch list. Each row of `methods` is one monitored method, including any method absent from the transactions.

| method |
| --- |
| bank_transfer |
| card |

The `calendar` CTE is the report's **calendar spine**: one row per expected day. Its two columns mark the start of that day and the start of the next, in UTC. Each range is `[start_utc, end_utc)`: midnight at the start belongs to this range, and the next midnight belongs to the next range.

| start_utc | end_utc |
| --- | --- |
| 2025-01-02 00:00+00 | 2025-01-03 00:00+00 |
| 2025-01-03 00:00+00 | 2025-01-04 00:00+00 |

### Form expected cells with CROSS JOIN

Pair every method with every day. January 2 includes a bank transfer cell even though the sample has no bank transfer that day. Starting from `payments` would leave out the cell we need to check. Two days and two methods give four rows in `expected_grid`. Each row represents a method and day and also carries `end_utc` for the time comparison.

| start_utc | method |
| --- | --- |
| 2025-01-02 00:00+00 | bank_transfer |
| 2025-01-02 00:00+00 | card |
| 2025-01-03 00:00+00 | bank_transfer |
| 2025-01-03 00:00+00 | card |

### Decide which actual transactions can fill a cell

Of the five sample rows in the query, drop 704 because it failed. The remaining rows form `actual_transactions`, with one row per successful charge. Rows 701 and 702 fill the same cell. Row 703 occurs exactly at the start of January 3. Row 705 passes the status filter, but it is outside both report days.

| payment_id | method | processed_at |
| ---: | --- | --- |
| 701 | card | 2025-01-02 00:00+00 |
| 702 | card | 2025-01-02 23:59+00 |
| 703 | bank_transfer | 2025-01-03 00:00+00 |
| 705 | bank_transfer | 2025-01-04 00:00+00 |

Put the four expected cells next to their eligible matches. Look for a cell that exists even though no transaction produced it. The ∅ symbol marks a missing cell.

![Method-by-day matrix. The January 2 card cell has 701 and 702. The January 3 transfer cell has 703. The other two cells are empty.](/images/lessons/sql-payment-reconciliation-grid.svg)

The January 2 card cell is still a single cell with two matches. The next step reads whether each cell has any match.

### Find each unfilled cell with NOT EXISTS

Take one row of `expected_grid` and ask whether any transaction matches **both the method and the interval**. For January 2 card, either 701 or 702 suffices. January 2 bank transfer remains because 703 is exactly at its upper bound. The strict `<` gives 703 to January 3. The final result never multiplies a cell based on how many transactions match, because the subquery only tests whether a match exists.

```sql runnable
WITH methods(method) AS (
    VALUES ('card'), ('bank_transfer')
), calendar(start_utc, end_utc) AS (
    VALUES (TIMESTAMPTZ '2025-01-02 00:00:00+00', TIMESTAMPTZ '2025-01-03 00:00:00+00'),
           (TIMESTAMPTZ '2025-01-03 00:00:00+00', TIMESTAMPTZ '2025-01-04 00:00:00+00')
), payment_sample(payment_id, method, processed_at, type, status) AS (
    VALUES (701, 'card', TIMESTAMPTZ '2025-01-02 00:00:00+00', 'charge', 'succeeded'),
           (702, 'card', TIMESTAMPTZ '2025-01-02 23:59:00+00', 'charge', 'succeeded'),
           (703, 'bank_transfer', TIMESTAMPTZ '2025-01-03 00:00:00+00', 'charge', 'succeeded'),
           (704, 'card', TIMESTAMPTZ '2025-01-03 12:00:00+00', 'charge', 'failed'),
           (705, 'bank_transfer', TIMESTAMPTZ '2025-01-04 00:00:00+00', 'charge', 'succeeded')
), expected_grid AS (
    SELECT m.method, c.start_utc, c.end_utc
    FROM methods AS m CROSS JOIN calendar AS c
), actual_transactions AS (
    SELECT payment_id, method, processed_at
    FROM payment_sample
    WHERE type = 'charge' AND status = 'succeeded'
)
SELECT CAST(g.start_utc AT TIME ZONE 'UTC' AS date) AS reconciliation_day,
       g.method
FROM expected_grid AS g
WHERE NOT EXISTS (
    SELECT 1
    FROM actual_transactions AS a
    WHERE a.method = g.method
      AND a.processed_at >= g.start_utc
      AND a.processed_at < g.end_utc
)
ORDER BY reconciliation_day, g.method;
```

| reconciliation_day | method |
| --- | --- |
| 2025-01-02 | bank_transfer |
| 2025-01-03 | card |

Each final row is one missing reconciliation cell. `reconciliation_day` is an output alias from the final SELECT, available in `ORDER BY`. For `WHERE` and the matching conditions, use the source columns `g.start_utc` and `g.end_utc`. To filter on an alias in another stage, define the column in an earlier CTE and read it from there.

### Check the join and NULL behavior

The same grid also works with a `LEFT JOIN`, followed by a check for a missing right-hand row. Put all three match conditions in `ON`. For the missing check, pick a column guaranteed to be populated for a real match. Here that column is `payment_id`.

```sql
FROM expected_grid AS g
LEFT JOIN actual_transactions AS a
    ON a.method = g.method
   AND a.processed_at >= g.start_utc
   AND a.processed_at < g.end_utc
WHERE a.payment_id IS NULL
```

Putting the right-side time tests in `WHERE` can discard an unmatched cell: its timestamp is `NULL` and the comparisons become UNKNOWN. Similarly, evaluate `'card' NOT IN ('bank_transfer', NULL)`. It returns UNKNOWN and cannot pass WHERE. A `NOT EXISTS` check with the full key and interval states the intended question directly.

### Inspect the joined rows for each cell

If the difference between a join and an anti-join is unclear, keep the same CTEs and write the full-key join without `WHERE a.payment_id IS NULL`. This replaces the last SELECT:

```sql
SELECT CAST(g.start_utc AT TIME ZONE 'UTC' AS date) AS reconciliation_day,
       g.method, a.payment_id
FROM expected_grid AS g
LEFT JOIN actual_transactions AS a
    ON a.method = g.method
   AND a.processed_at >= g.start_utc
   AND a.processed_at < g.end_utc
ORDER BY reconciliation_day, g.method, a.payment_id;
```

| reconciliation_day | method | payment_id |
| --- | --- | ---: |
| 2025-01-02 | bank_transfer | NULL |
| 2025-01-02 | card | 701 |
| 2025-01-02 | card | 702 |
| 2025-01-03 | bank_transfer | 703 |
| 2025-01-03 | card | NULL |

The four input cells become five joined rows because the January 2 card cell matches two successful charges. Restore `WHERE a.payment_id IS NULL` to keep exactly the two missing cells. Matching only on method would let payment 703 fill both bank-transfer days and let 701 cover the January 3 card cell. A complete match uses both the method and the day interval. With real `payments` rows, decide which values of `type` and `status` qualify before applying the same join.

### Check each stage before opening Practice

Keep the two days and add `cash` to the method list. Before editing the query, count the expected cells and predict how many of the new cells will be missing.

1. Read `expected_grid` on its own, before writing the anti-join. Does each day have all three methods?
2. Read `actual_transactions`. Do any eligible cash transactions appear? What must be matched besides time?
3. Run the final SELECT. If a cash cell disappears, check which source each method column belongs to in the correlation.

In the Practice tab, **Reconcile daily charges by payment method** uses Chalkline Store's `payments` table with a different date range. In [SQL Interviews](/#/practice/interviews), `sp-antijoin-04` is available when the local catalog is enabled. It uses a grid of stores and months, with a calendar generator supported by its Interview environment.

## Summary

A CTE names the steps of your processing, making a query easier to read and maintain. It does not replace every subquery, and it is not a lasting stored table.
