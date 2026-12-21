---
schema_version: 1
title: Indexes and SARGable predicates
description: 'Lesson 16: B-trees, selectivity, expression and composite indexes.'
---

# Lesson 16. Indexes — Writing queries that can search efficiently

Support frequently opens the order history for **one customer over one month**. Each row in the source represents one order. The screen needs one row per matching order, with its ID and timestamp. Apply the `WHERE` conditions and UTC month boundaries you already know. Then run the same query over 20,000 orders before and after creating an index. Predict which IDs should come back and use the plan to see how PostgreSQL reaches them.

## B-tree and the search range

### Put the month boundaries on the timestamp column

Customer 27 needs February 2026 orders in UTC. An order at exactly 00:00 on February 1 belongs to the report. An order at 00:00 on March 1 belongs to the next period. Write `>=` for the start of February and `<` for the start of March. The two adjacent months then count a boundary order once. Both bounds below are `timestamptz` with an explicit `+00` offset. For a local-time report, determine both month starts in the reporting time zone first, then compare them with `ordered_at`.

An **index** is a separate structure. A **B-tree** keeps search values, called *keys*, in order and links each entry to a row location in the table's main storage, called the *heap*. With the key pair `(customer_id, ordered_at)`, PostgreSQL can look up customer 27 by equality and then follow the timestamp range within that customer.

![B-tree search range for customer 27. Order 6227 is at the included start of February, 11627 is still inside, and 11827 is at the excluded start of March.](/images/lessons/sql-index-customer-month.svg)

In the diagram, `customer_id` and `ordered_at` are the two keys. The `order_id` column labels the referenced table rows. Trace three orders. **6226** is inside February but belongs to customer 26, so the search never enters its customer range. **6227** belongs to customer 27 and lands exactly on the inclusive lower bound. **11827** also belongs to 27 but lands exactly on the exclusive upper bound, where the scan stops.

## EXPLAIN ANALYZE before and after creating the index

### Retrieve the same 28 orders two ways

Run the SQL blocks in a single scratch PostgreSQL session, executing each statement on its own. This temporary table has 200 customers, each with one order per day for 100 days from January 1, 2026. All orders on January 1 are marked `paid`, and the pattern repeats every 10 days. Customer 27 has 28 February orders, from 6227 on February 1 to 11627 on February 28.

```sql
SET TIME ZONE 'UTC';


CREATE TEMP TABLE index_orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    ordered_at timestamptz NOT NULL,
    status text NOT NULL
);


INSERT INTO index_orders
SELECT n,
       (n - 1) % 200 + 1,
       TIMESTAMPTZ '2026-01-01 00:00:00+00' + ((n - 1) / 200) * INTERVAL '24 hours',
       CASE WHEN ((n - 1) / 200) % 10 = 0 THEN 'paid' ELSE 'placed' END
FROM generate_series(1, 20000) AS seq(n);


ANALYZE index_orders;
```

`PRIMARY KEY` already creates a unique B-tree on `order_id`. The history query filters by two different values, customer ID and timestamp. `ANALYZE index_orders` gathers data statistics for the planner, the part of PostgreSQL that estimates the cost of each way to read the data. The **selectivity** of a condition is the fraction of rows that match. Here the customer and month conditions together match `28 / 20,000 = 0.14%`.

In PostgreSQL 16, plain `EXPLAIN` shows the chosen plan without executing the query. The `ANALYZE` option executes it and includes actual row counts. `BUFFERS` is off by default. Turn it on to see page accesses. `TIMING OFF` skips measuring time at each node, so we can focus on rows and pages. A node is one operation in the plan.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

Now create an index for the history query. `CREATE INDEX` uses B-tree when you omit `USING` and allows duplicate key values when you omit `UNIQUE`.

```sql
CREATE INDEX idx_test_customer_month
ON index_orders (customer_id, ordered_at);
```

Rerun the same `EXPLAIN` with the index in place. The excerpts below come from PostgreSQL 16.15 with default planner settings. Long conditions are wrapped for readability.

```text
Seq Scan on index_orders  (cost=0.00..478.00 rows=28 width=12) (actual rows=28 loops=1)
  Filter: ((ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
            AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone)
            AND (customer_id = 27))
  Rows Removed by Filter: 19972
  Buffers: local hit=128
```

Before the index, `Seq Scan` scans the table sequentially. Its `Filter` tests all three conditions. The scan returns 28 orders and removes 19,972, accounting for all 20,000 rows.

```text
Bitmap Heap Scan on index_orders  (cost=4.64..73.98 rows=28 width=12) (actual rows=28 loops=1)
  Heap Blocks: exact=28
  Buffers: local hit=28 read=2
  ->  Bitmap Index Scan on idx_test_customer_month  (cost=0.00..4.64 rows=28 width=0) (actual rows=28 loops=1)
        Index Cond: ((customer_id = 27)
                      AND (ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
                      AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone))
        Buffers: local read=2
```

Read the indented child first. `Index Cond` shows the conditions checked in the index. `Bitmap Index Scan` gathers 28 matching row locations. `Bitmap Heap Scan` uses them to visit 28 heap pages and fetch the two output columns. Both plans return the same 28 orders. Use `ORDER BY ordered_at, order_id` if the screen needs a guaranteed display order. The key order describes how entries are stored within the B-tree.

`local` counts buffer accesses for temporary tables and indexes. A `hit` means the page was already in a PostgreSQL buffer. A `read` means PostgreSQL had to request the page after a buffer miss. The parent's total includes the child's accesses. Here the work goes from scanning 128 heap pages to reading two index pages and visiting 28 heap pages. Page counts and plan choices can vary with the data, settings, and buffer state.

## Index Cond, Filter, and SARGability

### Separate lookup conditions from filters on fetched rows

Now support asks for paid orders only. Add `AND status = 'paid'` and predict the result. The same index still has the two keys `customer_id` and `ordered_at`. Where can PostgreSQL test the status?

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00'
  AND status = 'paid';
```

```text
Bitmap Heap Scan on index_orders (actual rows=2 loops=1)
  Filter: (status = 'paid'::text)
  Rows Removed by Filter: 26
  ->  Bitmap Index Scan on idx_test_customer_month (actual rows=28 loops=1)
```

The index lookup still supplies 28 row locations. After visiting the heap, the bitmap heap scan uses `Filter` to check the status and discard 26 rows. To see the two result rows, remove the `EXPLAIN` line and append `ORDER BY ordered_at, order_id` before the semicolon.

| order_id | ordered_at (UTC) |
| ---: | --- |
| 8027 | 2026-02-10 00:00:00+00 |
| 10027 | 2026-02-20 00:00:00+00 |

A predicate is **SARGable** when it can serve as a lookup condition for a particular index key using an operator that the index supports. The planner still chooses the access path by estimated cost. Try expressing the original all-status month condition by converting each timestamp to a UTC calendar date before comparing it. The original index holds the timestamp, so PostgreSQL can look up customer 27 and then calculate and test the date for each retrieved row.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND (ordered_at AT TIME ZONE 'UTC')::date >= DATE '2026-02-01'
  AND (ordered_at AT TIME ZONE 'UTC')::date < DATE '2026-03-01';
```

```text
Bitmap Heap Scan on index_orders (actual rows=28 loops=1)
  Filter: ((((ordered_at AT TIME ZONE 'UTC'::text))::date >= '2026-02-01'::date)
            AND (((ordered_at AT TIME ZONE 'UTC'::text))::date < '2026-03-01'::date))
  Rows Removed by Filter: 72
  ->  Bitmap Index Scan on idx_test_customer_month (actual rows=100 loops=1)
        Index Cond: (customer_id = 27)
```

| Read on the original composite index | Locations from the index | Rows returned after reading the heap |
| --- | ---: | ---: |
| Customer and timestamp bounds | 28 | 28 |
| Same bounds with `status = 'paid'` | 28 | 2 |
| Customer and bounds on the computed UTC date | 100 | 28 |

The last plan visits 100 heap pages and uses `Filter` to remove 72 orders outside February. The two month expressions should return the same IDs. Check both directions with `FULL JOIN` on the unique order ID. An ID present on only one side leaves a NULL on the other, so the count below should be **0**.

```sql
WITH timestamp_bounds AS (
    SELECT order_id
    FROM index_orders
    WHERE customer_id = 27
      AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
      AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00'
), utc_dates AS (
    SELECT order_id
    FROM index_orders
    WHERE customer_id = 27
      AND (ordered_at AT TIME ZONE 'UTC')::date >= DATE '2026-02-01'
      AND (ordered_at AT TIME ZONE 'UTC')::date < DATE '2026-03-01'
)
SELECT COUNT(*) AS differing_orders
FROM timestamp_bounds
FULL JOIN utc_dates USING (order_id)
WHERE timestamp_bounds.order_id IS NULL OR utc_dates.order_id IS NULL;
```

### Check what changes with the session time zone

The explicit `+00` in the bounds anchors them in UTC. A `timestamptz` literal without a UTC offset uses the session's `TimeZone` to interpret the written clock time. Casting `timestamptz` directly to `date` also uses the session's time zone. Try the instant one microsecond before March with the session still in UTC.

```sql
WITH sample(ordered_at) AS (
    VALUES (TIMESTAMPTZ '2026-02-28 23:59:59.999999+00')
)
SELECT (ordered_at AT TIME ZONE 'UTC')::date AS utc_day,
       ordered_at::date AS session_day,
       TIMESTAMPTZ '2026-03-01 00:00:00' AT TIME ZONE 'UTC' AS implicit_bound_utc
FROM sample;
```

Run `SET TIME ZONE 'Asia/Ho_Chi_Minh';` as a separate statement, then rerun the same `SELECT`. The last column displays the offset-free literal after converting it into a UTC clock time.

| Session `TimeZone` | utc_day | session_day | implicit_bound_utc |
| --- | --- | --- | --- |
| `UTC` | 2026-02-28 | 2026-02-28 | 2026-03-01 00:00:00 |
| `Asia/Ho_Chi_Minh` | 2026-02-28 | 2026-03-01 | 2026-02-28 17:00:00 |

With the session in Vietnam time, the direct cast puts the instant in March and the offset-free bound cuts February seven hours early for a UTC report. Repeat the ID check in this session to see that the explicit UTC forms still give 0 differences. Run `SET TIME ZONE 'UTC';` again before the next example.

### Store the computed day in an expression index

We can make that same UTC-date predicate usable for lookup. An **expression index** stores the computed value as a key. For order 6227 the new key is `(27, 2026-02-01)`, with the second component of type `date`. PostgreSQL requires functions and operators in the index definition to be `IMMUTABLE`, meaning the same inputs must always produce the same result. Even after `SET TIME ZONE 'UTC'`, a command such as `CREATE INDEX idx_test_session_day ON index_orders ((ordered_at::date));` fails with `functions in index expression must be marked IMMUTABLE`. Another session can cast the same timestamp to a different day. Fix the time zone in the indexed expression itself.

```sql
CREATE INDEX idx_test_customer_utc_day
ON index_orders (customer_id, ((ordered_at AT TIME ZONE 'UTC')::date));
```

Rerun the unchanged `EXPLAIN` with the two computed UTC date bounds. Both date bounds now appear in `Index Cond`.

```text
Index Scan using idx_test_customer_utc_day on index_orders (actual rows=28 loops=1)
  Index Cond: ((customer_id = 27)
                AND (((ordered_at AT TIME ZONE 'UTC'::text))::date >= '2026-02-01'::date)
                AND (((ordered_at AT TIME ZONE 'UTC'::text))::date < '2026-03-01'::date))
```

The lookup now finds 28 candidates, down from 100, and returns the same 28 orders. This lookup is available for a matching expression. Storing the computed keys takes space and PostgreSQL maintains them as it writes the corresponding index entries.

## Column order in a composite index

B-tree defaults to ascending order for each key, in the order the keys are declared. In PostgreSQL 16, equality conditions on consecutive leading keys, followed by bounds on the next key, limit the span to scan. With `(customer_id, ordered_at)`, the target span is the 28 consecutive February keys for customer 27. Switching the order of the `AND` clauses leaves the index's key order intact.

To see the other order on the same data, drop the two test indexes and create one with time first. Go back to the first `EXPLAIN` with customer 27 and the two timestamp bounds.

```sql
DROP INDEX idx_test_customer_utc_day;
DROP INDEX idx_test_customer_month;

CREATE INDEX idx_test_month_customer ON index_orders (ordered_at, customer_id);
```

```text
Index Scan using idx_test_month_customer on index_orders (actual rows=28 loops=1)
  Index Cond: ((ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
                AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone)
                AND (customer_id = 27))
```

Look at three orders placed at exactly February 1, 00:00 UTC. With time first, the customer ID breaks the tie between the three timestamps, so the entries are consecutive in the order shown.

| order_id | customer_id | With customer first | With time first |
| ---: | ---: | --- | --- |
| 6226 | 26 | Outside customer 27's span | Inside February. The index rejects customer 26. |
| 6227 | 27 | Inside the 28-key span | Inside February. The index keeps customer 27. |
| 6228 | 28 | Outside customer 27's span | Inside February. The index rejects customer 28. |

With time first, the lookup traverses a February span of `28 × 200 = 5,600` keys. The customer condition is checked inside the index, so the scan only fetches the 28 matching orders from the heap. The `actual rows=28` in this excerpt counts rows emitted, while the width of the span follows from the key order and the data.

For a report on all customers, keep just the two timestamp comparisons in `WHERE`. With the February bounds, the time-leading index finds exactly the requested time range. In this run a bitmap plan returned 5,600 orders. Keep the same query and widen the bounds to January 2 through April 10, using the exclusive upper bound on April 11.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE ordered_at >= TIMESTAMPTZ '2026-01-02 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-04-11 00:00:00+00';
```

```text
Seq Scan on index_orders (actual rows=19800 loops=1)
  Filter: ((ordered_at >= '2026-01-02 00:00:00+00'::timestamp with time zone)
            AND (ordered_at < '2026-04-11 00:00:00+00'::timestamp with time zone))
  Rows Removed by Filter: 200
```

That interval keeps 19,800 of the 20,000 orders, or 99%. With almost every page needed, the planner estimated a sequential scan would cost less than following the index.

## Partial indexes and INCLUDE

### Index just the paid orders

`CREATE INDEX` indexes the whole table when you omit `WHERE`. A **partial index** has a `WHERE` clause in its definition and stores entries only for rows that satisfy that condition. The 10 paid days in our sample yield `10 × 200 = 2,000` entries. Restore the original full composite index and add the paid-only index.

```sql
DROP INDEX idx_test_month_customer;

CREATE INDEX idx_test_customer_month
ON index_orders (customer_id, ordered_at);

CREATE INDEX idx_test_paid_customer_month
ON index_orders (customer_id, ordered_at)
INCLUDE (order_id)
WHERE status = 'paid';
```

Repeat the two timestamp-bound reads for customer 27. The planner checks **at planning time** whether the query's conditions imply the partial index's condition. The literal `status = 'paid'` in the paid query supplies that guarantee. The all-status query also needs placed orders such as 6227, which has no entry in the partial index.

| Additional condition on the same customer and timestamp bounds | Output | Index used in the sample before `VACUUM` |
| --- | --- | --- |
| `AND status = 'paid'` | 2 orders, 8027 and 10027 | `idx_test_paid_customer_month` |
| None | 28 orders, including placed order 6227 | `idx_test_customer_month` |

### Return the order ID from the index

The original composite index lacks the value of `order_id`. `INCLUDE (order_id)` stores it for output and leaves the two lookup keys as `customer_id` and `ordered_at`. The paid-only index can supply both output columns, and its entries already guarantee the status. This makes an `Index Only Scan` possible.

Before `VACUUM`, the paid query still uses a bitmap plan in this run. The partial index supplies just two locations and the heap scan visits their two pages.

```text
Bitmap Heap Scan on index_orders (actual rows=2 loops=1)
  Heap Blocks: exact=2
  ->  Bitmap Index Scan on idx_test_paid_customer_month (actual rows=2 loops=1)
```

PostgreSQL also has to confirm that a row is visible to the running query. It checks a **visibility map** with an all-visible flag for each heap page. If the flag is set, an index-only scan can use the values in the index without fetching the heap row to check visibility. `VACUUM` can set that flag when all rows on the page qualify. Run it as a separate statement outside a transaction block, then rerun the same `EXPLAIN` for paid orders.

```sql
VACUUM index_orders;
```

```text
Index Only Scan using idx_test_paid_customer_month on index_orders (actual rows=2 loops=1)
  Heap Fetches: 0
```

The two output orders are unchanged. This time `Heap Fetches: 0` shows that the scan needed no heap visits for visibility. Writes to a page can clear its flag, so a later run can require heap fetches. When comparing indexes for a workload, check the returned IDs, lookup conditions, and buffers as well as the storage and maintenance you add.

## Read a time range on Chalkline Store

The read below runs in the lesson editor and selects March 2024 orders in UTC. Run the temporary table setup and plan comparisons in a separate scratch PostgreSQL session.

```sql runnable
SELECT order_id, ordered_at
FROM orders
WHERE ordered_at >= TIMESTAMPTZ '2024-03-01 00:00:00+00'
  AND ordered_at <  TIMESTAMPTZ '2024-04-01 00:00:00+00'
ORDER BY ordered_at, order_id;
```

Predict what happens to order 3 on February 29 and order 5 on April 1. They both fall outside the interval. The order on March 31 passes both bounds.

| order_id | ordered_at (UTC) |
| ---: | --- |
| 4 | 2024-03-31 10:00:00+00 |

[PostgreSQL 16 — CREATE INDEX](https://www.postgresql.org/docs/16/sql-createindex.html)

[PostgreSQL 16 — EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html)

[PostgreSQL 16 — Multicolumn indexes](https://www.postgresql.org/docs/16/indexes-multicolumn.html)

[PostgreSQL 16 — Partial indexes](https://www.postgresql.org/docs/16/indexes-partial.html)

[PostgreSQL 16 — Index-only scans](https://www.postgresql.org/docs/16/indexes-index-only-scans.html)
