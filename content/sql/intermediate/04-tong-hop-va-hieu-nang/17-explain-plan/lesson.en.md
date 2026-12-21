---
schema_version: 1
title: EXPLAIN and the execution plan
description: 'Lesson 17: Cost, actual rows, scans, join strategies and measuring.'
---

# Lesson 17. EXPLAIN — Reading a query's execution plan

A count of completed orders gets slower as the table grows. In Chalkline Store’s `orders` table, each row is one order. The report needs a single row containing the total number of completed orders. The Index lesson showed two ways to retrieve the same orders. Here we’ll follow the nodes of a plan to see which path PostgreSQL chose, how many rows it examined, and how many reached the count.

## Read the plan tree from the source to the result

`SELECT COUNT(*) FROM orders WHERE status = 'completed'` returns 36. To find those 36 orders, PostgreSQL could scan the table sequentially or use an index. The *planner* estimates the cost of the available ways to run the query and chooses a plan based on those costs and how much of the result the query needs. `EXPLAIN` shows that choice. On PostgreSQL 16, it defaults to planning alone (`ANALYZE OFF`), showing cost estimates (`COSTS ON`), and printing a text tree (`FORMAT TEXT`).

The count example uses PostgreSQL 16.15 and the Chalkline Store sample data. Connect to a database where `datasets/sales_orders_v1/schema.sql` has been run, followed by `datasets/sales_orders_v1/seed.sql`. Run the setup below in the same session as the plan commands. `search_path` tells PostgreSQL to look for `orders` in the `sales_orders_v1` schema. The next two commands set the time zone to UTC and collect statistics for the table. SELECT examples with a Run button work in Chalkline.

```sql
SET search_path TO pg_catalog, sales_orders_v1;
SET TIME ZONE 'UTC';
ANALYZE orders;
```

```sql
EXPLAIN
SELECT COUNT(*) FROM orders WHERE status = 'completed';
```

```text
Aggregate  (cost=3.59..3.60 rows=1 width=8)
  ->  Seq Scan on orders  (cost=0.00..3.50 rows=36 width=0)
        Filter: (status = 'completed'::text)
```

![Seq Scan filters orders by completed status and passes matching rows up to Aggregate, which emits one row holding the count.](/images/lessons/sql-explain-plan-tree.svg)

Read from the indented branch up to the root. `Seq Scan on orders` reads the orders table sequentially. `Filter` tests the status on each row it sees. In the full run, the scan examines 120 orders, removes 84, and sends 36 along the arrow to `Aggregate`. The “→ 1” in the diagram marks one output row. That row contains the value 36.

### Cost, rows, and width

- `cost=0.00..3.50` is the `startup..total` pair. The first number estimates the work needed to return the first row. The second estimates the work needed to return all the output. The planner uses relative units for `cost` and displays measured milliseconds under `actual time`. The cost on `Aggregate` already includes the scan.
- `rows=36` on the scan predicts how many rows it **emits after filtering** if it runs to completion. The aggregate’s `rows=1` predicts one result row.
- `width` is the estimated average size of an output row in bytes. `COUNT(*)` only needs to know a row passed, so the scan shows `width=0`. The aggregate returns a `bigint` count and shows `width=8`.

## Measure the same count with EXPLAIN ANALYZE

`EXPLAIN (ANALYZE)` executes the statement, then prints the plan with measurements in place of the result rows. Measuring an `UPDATE` or `DELETE` still carries out the write. On PostgreSQL 16, turning on `ANALYZE` enables per-node timing and the summary by default. Add `BUFFERS` to see page accesses. This option defaults to off.

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) FROM orders WHERE status = 'completed';
```

This excerpt from the first measurement in a fresh session omits the planning buffer statistics.

```text
Aggregate  (cost=3.59..3.60 rows=1 width=8) (actual time=0.042..0.043 rows=1 loops=1)
  Buffers: shared read=2
  ->  Seq Scan on orders  (cost=0.00..3.50 rows=36 width=0) (actual time=0.018..0.038 rows=36 loops=1)
        Filter: (status = 'completed'::text)
        Rows Removed by Filter: 84
        Buffers: shared read=2
Planning Time: 0.940 ms
Execution Time: 0.180 ms
```

On `Seq Scan`, compare the estimated `rows=36` with `rows=36` in the `actual` parentheses. Add the 36 qualifying rows to the 84 in `Rows Removed by Filter` to account for all 120 examined rows. `loops=1` means the node ran once. When there are multiple loops, the row count and both times in the `actual` field are averages per loop. The text plan rounds output and removal counts.

`actual time=0.018..0.038` shows that this scan took 0.018 milliseconds to produce its first row and 0.038 milliseconds to finish its work for the loop. The time on `Aggregate` already includes getting rows from the scan. `Planning Time` measures plan preparation. `Execution Time` measures the whole execution stage, including executor setup and cleanup. Use `TIMING OFF` to keep row and loop counts while skipping per-node timing. `Execution Time` still appears with `SUMMARY` enabled.

The parent’s `Buffers: shared read=2` already includes the two page loads reported by the child. Read that total once at the parent. `shared hit` means PostgreSQL found the page in its own buffers. With `shared read`, PostgreSQL had to load the page into those buffers, and the operating system can still serve it from its own cache.

### When the parent needs only two rows

Ask for any two completed order IDs. Predict how many rows the scan will pass up when `LIMIT 2` sits directly above it.

```sql
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT order_id FROM orders WHERE status = 'completed' LIMIT 2;
```

```text
Limit  (cost=0.00..0.19 rows=2 width=4) (actual rows=2 loops=1)
  ->  Seq Scan on orders  (cost=0.00..3.50 rows=36 width=4) (actual rows=2 loops=1)
        Filter: (status = 'completed'::text)
```

The scan still estimates 36 output rows if it runs to completion. This time, after receiving the second match, `Limit` stops asking for rows. The scan emits just two. Check for a stopping condition in the parent before diagnosing an estimate in the child. A suitable outer `ORDER BY` guarantees the result order and lets you specify *which two orders* you want. That ordering requirement can change the plan.

## Different access paths for the same 28 orders

Build the Index lesson’s 20,000-row temporary table `index_orders` in a single PostgreSQL 16.15 session. After `ANALYZE index_orders`, measure the read for customer 27’s February 2026 orders in UTC, before and after adding the B-tree index `idx_test_customer_month (customer_id, ordered_at)`. Each result row represents one order. The two excerpts retain the execution nodes and wrap long conditions for readability.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

```text
Seq Scan on index_orders  (cost=0.00..478.00 rows=28 width=12) (actual rows=28 loops=1)
  Filter: ((ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
      AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone)
      AND (customer_id = 27))
  Rows Removed by Filter: 19972
  Buffers: local hit=128

Bitmap Heap Scan on index_orders  (cost=4.64..73.98 rows=28 width=12) (actual rows=28 loops=1)
  Recheck Cond: ((customer_id = 27)
      AND (ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
      AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone))
  Heap Blocks: exact=28
  Buffers: local hit=28 read=2
  ->  Bitmap Index Scan on idx_test_customer_month  (cost=0.00..4.64 rows=28 width=0) (actual rows=28 loops=1)
        Index Cond: ((customer_id = 27)
            AND (ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
            AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone))
        Buffers: local read=2
```

Before the composite index exists, read `Seq Scan` and its `Filter`. It examines 20,000 rows, removes 19,972, and emits 28. With the index, read from the child up. `Bitmap Index Scan` uses `Index Cond` to create a bitmap of matching locations, 28 in this case. `Bitmap Heap Scan` uses the bitmap to reach the pages holding those table rows. It emits 28 rows from 28 table pages in this run, compared with 128 table pages in the sequential scan. `Recheck Cond` shows the index condition the node may need to test again when retrieving table rows. A separate condition on retrieved rows appears under `Filter`, as in the date example at the end of the lesson. `local` identifies buffers for the temporary table and its indexes.

### When you see Index Scan and Index Only Scan

On the same table, look up `order_id = 6227` through the primary key index. First select `status`. Then run `VACUUM index_orders` and select just `order_id`. These scan nodes were measured with `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)`.

```text
Index Scan using index_orders_pkey on index_orders (actual rows=1 loops=1)
  Index Cond: (order_id = 6227)

Index Only Scan using index_orders_pkey on index_orders (actual rows=1 loops=1)
  Index Cond: (order_id = 6227)
  Heap Fetches: 0
```

`Index Scan` finds the key in the index, then visits the table row to read `status`. With `Index Only Scan`, the requested value is available in the index. PostgreSQL checks the *visibility map* to see whether the table page is marked as having all its rows visible to every transaction. If the page lacks that mark, for example after a write, PostgreSQL must check the row in the table. `Heap Fetches: 0` shows that this run after `VACUUM` needed no visits to table rows.

PostgreSQL 16 allows these access paths by default. The planner considers whether the index supports the predicates, how selective they are based on statistics, and the estimated cost. A sequential scan can do less work when the table is small or the query needs most of it. A suitable outer `ORDER BY` is what guarantees SQL result order. [PostgreSQL 16 · Index-only scans](https://www.postgresql.org/docs/16/indexes-index-only-scans.html)

## InitPlan, SubPlan and loops

### Put the store average next to every product

Return to the five products from the Subquery lesson. This time the purchasing team wants all five products, with each original price next to the store average. We will measure where PostgreSQL calculates the average and how often it does that work. Each SQL block names the sample catalog with `WITH assortment AS (...)`. Here `assortment` is a read-only, nonrecursive CTE and calls no volatile function such as `random()`. In PostgreSQL 16, a CTE like this defaults to one shared result when referenced more than once. Each `CTE Scan` reads that result.

| product_id | category_id | unit_price |
| ---: | ---: | ---: |
| 101 | 10 | 20 |
| 102 | 10 | 40 |
| 103 | 10 | 60 |
| 201 | 20 | 15 |
| 202 | 20 | 25 |

`SELECT AVG(unit_price) FROM assortment` adds the five prices to get 160 and divides by 5 to get 32. Put that query in parentheses in the `SELECT` list to add a `store_avg` cell to every result row.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.unit_price,
       (SELECT AVG(unit_price) FROM assortment) AS store_avg
FROM assortment AS p
ORDER BY p.product_id;
```

| product_id | unit_price | store_avg |
| ---: | ---: | ---: |
| 101 | 20 | 32 |
| 102 | 40 | 32 |
| 103 | 60 | 32 |
| 201 | 15 | 32 |
| 202 | 25 | 32 |

Moving from product 101 to 102 changes the price in the second column. The inner query still reads the same five prices because it refers to no column from `p`. This is an *uncorrelated subquery*. PostgreSQL can calculate 32 once and reuse it for every `store_avg` cell. Seeing the same value five times only tells us what the query returned. We need a measurement to see how PostgreSQL produced it.

### InitPlan — locate the one calculation of 32

Run the following statement in PostgreSQL. `ANALYZE` executes the query, and `BUFFERS` asks for page access information. The other options hide estimated costs, per-node timing, and the summary so we can focus on rows and loops.

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.unit_price,
       (SELECT AVG(unit_price) FROM assortment) AS store_avg
FROM assortment AS p
ORDER BY p.product_id;
```

This excerpt from PostgreSQL 16.15 omits the `Values Scan` that creates the five rows once and the final sort by product ID.

```text
  InitPlan 2 (returns $1)
    ->  Aggregate (actual rows=1 loops=1)
          ->  CTE Scan on assortment (actual rows=5 loops=1)
  ->  CTE Scan on assortment p (actual rows=5 loops=1)
```

Read the branch under `InitPlan` from the bottom up. `CTE Scan on assortment` passes five prices into `Aggregate`. `Aggregate` computes `AVG` and produces one row. Its `loops=1` tells us it ran once. In this plan, PostgreSQL computes the value when it is needed and passes it through the internal parameter `$1`, as shown by `returns $1`. Here the parameter holds 32. The `CTE Scan on assortment p` branch supplies five outer product rows, each using that same value.

### SubPlan — identify what changes with the outer row

The purchasing team now wants the average for **each product's own category**. With product 103 as the outer row, `p.category_id` is 10. The inner condition selects 101, 102, and 103, giving `(20 + 40 + 60) / 3 = 40`. With product 202 as the outer row, the category passed in is 20. Two prices contribute, giving `(15 + 25) / 2 = 20`.

Here are all five evaluations to compare with the plan. The table lists them by product ID for readability. The final `ORDER BY` determines display order in the SQL result.

| Outer product | Value of p.category_id | Rows that pass the inner condition | AVG result |
| ---: | ---: | --- | ---: |
| 101 | 10 | 101, 102, 103 | 40 |
| 102 | 10 | 101, 102, 103 | 40 |
| 103 | 10 | 101, 102, 103 | 40 |
| 201 | 20 | 201, 202 | 20 |
| 202 | 20 | 201, 202 | 20 |

Keep the inner query in the `SELECT` list and add `WHERE s.category_id = p.category_id` so it takes the category from the outer row. A subquery that refers to data from its surrounding query is a *correlated subquery*.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.category_id, p.unit_price,
       (SELECT AVG(s.unit_price)
        FROM assortment AS s
        WHERE s.category_id = p.category_id) AS category_avg
FROM assortment AS p
ORDER BY p.product_id;
```

| product_id | category_id | unit_price | category_avg |
| ---: | ---: | ---: | ---: |
| 101 | 10 | 20 | 40 |
| 102 | 10 | 40 | 40 |
| 103 | 10 | 60 | 40 |
| 201 | 20 | 15 | 20 |
| 202 | 20 | 25 | 20 |

Prefix that same query with the previous EXPLAIN options.

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.category_id, p.unit_price,
       (SELECT AVG(s.unit_price)
        FROM assortment AS s
        WHERE s.category_id = p.category_id) AS category_avg
FROM assortment AS p
ORDER BY p.product_id;
```

In this excerpt, the averaging branch appears below `CTE Scan on assortment p`, with the label `SubPlan 2`.

```text
  ->  CTE Scan on assortment p (actual rows=5 loops=1)
        SubPlan 2
          ->  Aggregate (actual rows=1 loops=5)
                ->  CTE Scan on assortment s (actual rows=3 loops=5)
                      Filter: (category_id = p.category_id)
                      Rows Removed by Filter: 2
```

Start with `Filter`. It compares a category from `assortment s` with the category supplied by `p`. That is where the 10 or 20 from the five-row trace is used. `Aggregate (actual rows=1 loops=5)` reports five executions of the node, each producing one row on average. Here each execution produced one average, for five averages in all.

The line below shows the input to the calculation. `CTE Scan on assortment s (actual rows=3 loops=5)` reports the average rows returned **per execution**, rounded in this text plan. Three category-10 executions returned three rows each. Two category-20 executions returned two each. In all, 13 rows passed the filter across five executions, so the unrounded average was 2.6. Multiplying the displayed 3 by 5 would give 15 and overcount.

In this plan, each inner scan considers the entire five-row catalog before filtering. Of 25 rows considered across the five scans, 13 pass and 12 are removed. `Rows Removed by Filter: 2` is also a rounded average per loop. Twelve divided by five is 2.4. The trace identifies the repeated work. Products 101, 102, and 103 each calculate 40 from the same three prices. Products 201 and 202 each calculate 20 from the same two prices.

### GROUP BY and JOIN — calculate at the category level

There are only two categories. Build a result with **one row per category** first. `GROUP BY category_id` divides the five products into two groups. `AVG` reads three prices for group 10 and two for group 20.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT category_id, AVG(unit_price) AS category_avg
FROM assortment
GROUP BY category_id
ORDER BY category_id;
```

| category_id | category_avg |
| ---: | ---: |
| 10 | 40 |
| 20 | 20 |

The grouped result has no product IDs. Name it `category_prices` and match each product to the average with the same category ID. Use a `LEFT JOIN` so a product remains if no key matches. Grouping gives `category_prices` at most one row per key. The join therefore keeps exactly one row per product.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
), category_prices AS (
    SELECT category_id, AVG(unit_price) AS category_avg
    FROM assortment
    GROUP BY category_id
)
SELECT p.product_id, p.category_id, p.unit_price, g.category_avg
FROM assortment AS p
LEFT JOIN category_prices AS g ON g.category_id = p.category_id
ORDER BY p.product_id;
```

Product 103 receives 40 from the category-10 row. Product 202 receives 20 from the category-20 row. All five rows agree with the subquery result we checked above. Add `EXPLAIN` before the full query to see how PostgreSQL groups and joins the data.

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
), category_prices AS (
    SELECT category_id, AVG(unit_price) AS category_avg
    FROM assortment
    GROUP BY category_id
)
SELECT p.product_id, p.category_id, p.unit_price, g.category_avg
FROM assortment AS p
LEFT JOIN category_prices AS g ON g.category_id = p.category_id
ORDER BY p.product_id;
```

The excerpt begins with the join, below the final sort.

```text
  ->  Hash Left Join (actual rows=5 loops=1)
        Hash Cond: (p.category_id = g.category_id)
        ->  CTE Scan on assortment p (actual rows=5 loops=1)
        ->  Hash (actual rows=2 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 9kB
              ->  Subquery Scan on g (actual rows=2 loops=1)
                    ->  HashAggregate (actual rows=2 loops=1)
                          Group Key: assortment.category_id
                          Batches: 1  Memory Usage: 24kB
                          ->  CTE Scan on assortment (actual rows=5 loops=1)
```

`HashAggregate` receives all five prices in one execution and emits two rows. `Hash` builds a hash table from the two averages, keyed by category ID. Once the hash table is ready, `Hash Left Join` probes it with each row from the product branch. Product 103 supplies the key 10 to `Hash Cond`, finds the average 40, and yields a row with its price 60 next to the average 40. The join emits five rows in all. The sort above it arranges them for the report.

| Work in the measured plans | Correlated category average | GROUP BY then LEFT JOIN |
| --- | --- | --- |
| Read prices to calculate the averages | 5 scans, each considering 5 rows | 1 scan of all 5 rows |
| AVG results calculated | 5, recalculating for repeated categories | 2, one for each category |
| Product rows returned | 5 | 5 |

### Check a product with no category ID

Add `(401, NULL, 70)` to the `VALUES` in both category-average queries. Predict what will happen to 401 before running them. `GROUP BY` creates another group with `category_id = NULL` and an average of 70. When processing product 401, both queries compare the keys with `=`. Comparing with `NULL` returns unknown, even when both sides are `NULL`.

| Approach | What happens to product 401? | Additional output row |
| --- | --- | --- |
| Subquery with `AVG` | The filter keeps zero prices. `AVG` over an empty input returns `NULL`. | `(401, NULL, 70, NULL)` |
| `GROUP BY` then `LEFT JOIN` | The `NULL` group has an average of 70, but equality yields no match. `LEFT JOIN` keeps 401 and fills the average with `NULL`. | `(401, NULL, 70, NULL)` |
| `GROUP BY` then `INNER JOIN` | 401 needs a matching average row to appear. | None |

## Follow a Nested Loop and a Merge Join

`INNER JOIN`, `LEFT JOIN`, and `FULL JOIN` determine which rows the query must keep. Nested Loop, Hash, and Merge are algorithms for finding matches. PostgreSQL 16 allows all three by default and chooses among them based on the join condition, the data, and the estimated cost.

Reuse the five products. This time the report lists products for categories 10, 20, and 30, including empty categories. Predict the number of output rows when one category matches several products.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
), categories(category_id) AS (
    VALUES (10), (20), (30)
)
SELECT c.category_id, p.product_id
FROM categories AS c
LEFT JOIN assortment AS p ON p.category_id = c.category_id
ORDER BY c.category_id, p.product_id;
```

| category_id | product_id |
| ---: | ---: |
| 10 | 101 |
| 10 | 102 |
| 10 | 103 |
| 20 | 201 |
| 20 | 202 |
| 30 | NULL |

To see both algorithms on the same query, we measured with `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)` in a scratch transaction. After `BEGIN`, use `SET LOCAL enable_hashjoin = off` to see the Merge plan. Then also set `SET LOCAL enable_mergejoin = off` and measure again to see Nested Loop. `ROLLBACK` ends the transaction and clears both local settings. These excerpts from PostgreSQL 16.15 begin at the join and omit the report’s final sort and memory details. In both plans, `"*VALUES*"` supplies the three categories and `"*VALUES*_1"` supplies the five products.

```text
  ->  Nested Loop Left Join (actual rows=6 loops=1)
        Join Filter: ("*VALUES*_1".column2 = "*VALUES*".column1)
        Rows Removed by Join Filter: 10
        ->  Values Scan on "*VALUES*" (actual rows=3 loops=1)
        ->  Materialize (actual rows=5 loops=3)
              ->  Values Scan on "*VALUES*_1" (actual rows=5 loops=1)
```

With **Nested Loop**, the outer branch supplies three category IDs, one for each pass. The inner branch supplies five products per pass. `Materialize` saves the products for all three passes, while the node that creates the five rows runs once. For 10, three of the five pairs pass the join filter. For 20, two pass. For 30, all five pairs are rejected. That accounts for the 10 of 15 rejected pairs shown in the plan. The five matches and the row `LEFT JOIN` keeps for category 30 give six output rows.

```text
  ->  Merge Left Join (actual rows=6 loops=1)
        Merge Cond: ("*VALUES*".column1 = "*VALUES*_1".column2)
        ->  Sort (actual rows=3 loops=1)
              Sort Key: "*VALUES*".column1
              ->  Values Scan on "*VALUES*" (actual rows=3 loops=1)
        ->  Sort (actual rows=5 loops=1)
              Sort Key: "*VALUES*_1".column2
              ->  Values Scan on "*VALUES*_1" (actual rows=5 loops=1)
```

With **Merge Join**, two `Sort` nodes prepare the inputs in join key order. The category side has keys 10, 20, 30. The product side has 10, 10, 10, 20, 20. When the keys differ, the node can advance the side with the smaller key because the other side has already reached a larger one. When both inputs reach 10, the node pairs category 10 with all three products at that key, then advances to 20. After pairing the two products at 20, it has exhausted the product side. Category 30 still appears with `product_id = NULL`. For table data, a suitable index scan can also supply the order Merge needs.

## Sort, Aggregate, and WindowAgg

The `COUNT(*)` at the start uses an `Aggregate` on the entire input. Even if the filter keeps zero rows, for example after adding `AND order_id = -1`, the count still returns one row. That row holds 0.

With `GROUP BY category_id`, PostgreSQL produces one row per category. The measured plan for attaching category averages uses `HashAggregate` to find groups by key. Measuring the standalone grouping query above, with its `ORDER BY category_id`, using `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)` produces this excerpt.

```text
GroupAggregate (actual rows=2 loops=1)
  Group Key: "*VALUES*".column2
  ->  Sort (actual rows=5 loops=1)
        Sort Key: "*VALUES*".column2
        ->  Values Scan on "*VALUES*" (actual rows=5 loops=1)
```

`Sort Key` is the key a `Sort` node uses to order its output. Here `column2` is `category_id`. The five sorted rows enter `GroupAggregate` with each category’s rows adjacent. When the key changes from 10 to 20, the node has all three prices and emits `(10, 40)`. At the end of the input, it emits `(20, 20)`. The planner can group with a hash table, use input that already has a suitable order, or add a `Sort` as it did here.

Now keep each product row and calculate the average as a window function. `PARTITION BY category_id` puts products in the same category into one partition. With no `ORDER BY` inside `OVER`, the default frame is the entire partition. Product 103 gets 40 from the three prices 20, 40, and 60. Predict the value for 201 before reading the table.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT product_id, category_id, unit_price,
       AVG(unit_price) OVER (PARTITION BY category_id) AS category_avg
FROM assortment
ORDER BY product_id;
```

| product_id | category_id | unit_price | category_avg |
| ---: | ---: | ---: | ---: |
| 101 | 10 | 20 | 40 |
| 102 | 10 | 40 | 40 |
| 103 | 10 | 60 | 40 |
| 201 | 20 | 15 | 20 |
| 202 | 20 | 25 | 20 |

Prefix the full window query with the same measurement options. Both excerpts in this section come from PostgreSQL 16.15 with the `VALUES` input and omit sort memory details.

```text
Sort (actual rows=5 loops=1)
  Sort Key: "*VALUES*".column1
  ->  WindowAgg (actual rows=5 loops=1)
        ->  Sort (actual rows=5 loops=1)
              Sort Key: "*VALUES*".column2
              ->  Values Scan on "*VALUES*" (actual rows=5 loops=1)
```

The lower `Sort` orders the rows by `column2` (`category_id`) so each partition reaches `WindowAgg` together. If the window also specifies an order, the input needs those order keys after the partition keys. Here `WindowAgg` receives five rows and emits five rows with their averages. The upper `Sort` orders by `column1` (`product_id`) for the final `ORDER BY`.

## Diagnose a row-count gap and measure again

Return to customer 27’s February 2026 orders. Use the same temporary table, statistics, and `idx_test_customer_month` index as in the scan comparison. Run this measurement after adding that index in the Index lesson, before trying other indexes. This time compare the **converted UTC date** with the month’s two bounds.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND (ordered_at AT TIME ZONE 'UTC')::date >= DATE '2026-02-01'
  AND (ordered_at AT TIME ZONE 'UTC')::date < DATE '2026-03-01';
```

```text
Bitmap Heap Scan on index_orders  (cost=5.04..133.79 rows=1 width=12) (actual rows=28 loops=1)
  Recheck Cond: (customer_id = 27)
  Filter: ((((ordered_at AT TIME ZONE 'UTC'::text))::date >= '2026-02-01'::date)
      AND (((ordered_at AT TIME ZONE 'UTC'::text))::date < '2026-03-01'::date))
  Rows Removed by Filter: 72
  ->  Bitmap Index Scan on idx_test_customer_month  (cost=0.00..5.04 rows=100 width=0) (actual rows=100 loops=1)
        Index Cond: (customer_id = 27)
```

The excerpt omits the summary and page counts. Start at the bottom. The bitmap index node estimates 100 locations and finds exactly 100 for customer 27. The gap begins at the table-access node. It estimates **one output row after filtering**, considers 100 candidates and removes 72, so it emits 28. This scan runs to completion. Both date bounds appear under `Filter`.

Apply both UTC bounds directly to `ordered_at` again, as in the earlier query. Its bitmap plan shows both bounds and the customer ID in `Index Cond`. The index supplies 28 locations, down from 100, and the queries return the same 28 order IDs. The `LIMIT` example at the start shows a different cause of a gap. When a parent stops early, its child emits only as many rows as requested.

Use the same reading order on another query.

1. Check values and **what a result row represents** (its *grain*). This report needs one row per order. When changing the query, compare the order IDs and how many times each appears.
2. Find the first node whose estimated output diverges from the measurement. Check for early termination, inspect the selective predicates, and count how many records match each join key. `ANALYZE orders` collects statistics for the planner. `EXPLAIN (ANALYZE)` measures one execution.
3. Measure again with the same PostgreSQL version, data, parameters, statistics, and measurement options. Record the deliberate change and compare runs with similar cache conditions if using timings. The `VALUES` example shows the scan and AVG counts for the two measured plans. To compare runtimes for a real report, use the data and scope that report needs.

The PostgreSQL 16 documentation explains other fields you may see in a plan tree. [EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html) · [Using EXPLAIN](https://www.postgresql.org/docs/16/using-explain.html)
