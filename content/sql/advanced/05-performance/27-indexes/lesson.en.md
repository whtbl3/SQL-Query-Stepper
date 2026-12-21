---
schema_version: 1
title: "Indexes and access patterns"
description: "Follow a search condition to a range of keys and compare that range with the chosen plan."
---

# Indexes and access patterns

An order history page asks for one customer's activity within a month. An index ordered by customer and then time can describe that search as a segment of adjacent keys.

## CREATE INDEX

```sql
CREATE TEMP TABLE demo_events (
    event_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    occurred_at timestamp NOT NULL
);
INSERT INTO demo_events VALUES
    (1, 10, TIMESTAMP '2026-01-01'),
    (2, 10, TIMESTAMP '2026-02-01'),
    (3, 20, TIMESTAMP '2026-01-02');
CREATE INDEX demo_events_customer_time
ON demo_events (customer_id, occurred_at);
EXPLAIN SELECT event_id
FROM demo_events
WHERE customer_id = 10
  AND occurred_at >= TIMESTAMP '2026-01-01'
  AND occurred_at < TIMESTAMP '2026-02-01';
```

Arrange the three keys first by customer and then by timestamp. Customer 10's January event qualifies, its February event reaches the excluded upper boundary, and customer 20's January event belongs to a different part of the index. The result contains event 1.

![The composite index groups by customer before sorting by time inside each customer range. The exclusive upper bound removes February 1.](/images/lessons/sql-advanced-27-indexes.svg)

The example is small, so EXPLAIN can show a sequential scan even when an index matches the predicate. The plan is the optimizer's choice, while the row criteria determine the result.

Without a fixed customer, one month's dates can be in several key ranges. Choose the order of columns for a real access pattern. Inserts and updates also maintain the index, so the expected read benefit matters.

## Evaluate indexes across the reads that share the table

Take the Intermediate index example. Support needs 28 February orders for customer 27. Finance needs 5,600 February orders across all 200 customers. The customer-first key groups one customer’s rows. The time-first key groups the whole month. Adding the second index depends on report frequency, the amount of data retrieved and the write rate.

To test it, use the temporary `index_orders` table from the [Intermediate index lesson](/#/lesson/sql-intermediate-index-sargable/learn). Create another index on `ordered_at` and inspect the month-only plan. It still produces 5,600 rows. Look for pages read and whether `Index Cond` uses the date bounds. A table physically close to date order may behave differently from shuffled imports, so record the setup as well as timing.

```sql
CREATE INDEX idx_test_month ON index_orders (ordered_at);

EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT COUNT(*)
FROM index_orders
WHERE ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

The Aggregate returns **one summary row**. Its child supplies 5,600 rows to count. Reading actual rows = 1 only at the root understates the work below. If the plans touch a similar number of pages, the matching column alone is insufficient evidence that another index pays off for the workload.

## B-tree and composite key ranges

### Use both conditions to narrow the index range

Sort the three keys by (`customer_id`, occurred_at). Customer 10’s rows are adjacent in date order, January 1 then February 1. January for customer 10 starts at (10, January 1) and ends before (10, February 1). Customer 20 lies in another key range. Without the customer predicate, January dates are spread across customer ranges. The database can choose a different scan without changing the query meaning.

With only three rows the planner can scan the whole table cheaply. A Seq Scan on the small sample does not measure index value on a large table. Compare cardinality and read Index Cond versus Filter. Index Cond identifies the range usable for lookup, while Filter can apply after fetching candidate rows. A function wrapped around the timestamp may call for a date range predicate or an appropriate expression index.

A new event with ID 4, customer 10 and date 2026-01-15 belongs between (10, 01-01) and (10, 02-01) in index order. PostgreSQL writes the event and an index entry that points to that row. Changing event 4’s date also changes its logical position in the index. The lookup index adds work on the write path.

Looking up customer 10 during order processing may touch only a few rows. A report counting every event by month needs all customers. An index beginning with `customer_id` narrows the lookup case. The monthly report has no small customer range, so PostgreSQL may choose a table scan.

## Can the index supply the selected columns?

Support displays order time and status on its history cards. The key already narrows the search to 28 orders. Putting status in `INCLUDE` supplies every column the query needs. Status is payload and does not become a B-tree search key. Use the same 20,000-row Intermediate fixture in one isolated PostgreSQL session. Run `VACUUM` outside an explicit transaction after loading the data to establish a measurement baseline.

```sql
CREATE INDEX idx_customer_date_cover
    ON index_orders (customer_id, ordered_at) INCLUDE (status);

VACUUM (ANALYZE) index_orders;

EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT ordered_at, status
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

| Projection | Scan chosen in the controlled PostgreSQL 16 sample | Rows |
| --- | --- | ---: |
| ordered_at, status | Index Only Scan, Heap Fetches: 0 | 28 |
| order_id, ordered_at, status | Bitmap Heap Scan, Heap Blocks: exact=28 | 28 |

Repeat EXPLAIN after adding `order_id` to SELECT. In the measured plan, PostgreSQL visited the heap because this index does not contain that identifier. The output count stays at 28 because the filter has not changed. If a page is not marked all-visible, even an Index Only Scan may need heap visits. Read `Heap Fetches` and compare representative workloads before adding payload. A wider index also costs space and work on writes.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/indexes.html)
