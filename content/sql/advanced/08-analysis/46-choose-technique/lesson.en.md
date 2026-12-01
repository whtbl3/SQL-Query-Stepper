---
schema_version: 1
title: "Top N per Group and Pivot"
description: "Preserve zero-order customers, count orders, then rank the resulting customer rows."
---

# Top N per Group and Pivot

The manager wants to know how many orders each customer has and where each customer ranks by order count. Before joining or ranking, settle whether customers with no orders stay in the report and how equal counts are handled. Those two decisions tell you at which step each tool belongs.

## Start with the output contract

One row per customer; customers without orders still appear with a count of 0; equal counts share a rank; within a rank, rows display in a stable customer ID order. These decisions lead to LEFT JOIN, COUNT on the order key, aggregation per customer and then DENSE_RANK.

Read the example as two intermediate results. First, each customer needs the correct order count. Then, on a table that already has one row per customer, compare the counts to rank them.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id) AS (VALUES (101, 1), (102, 1), (103, 2)),
counts AS (
    SELECT c.customer_id, COUNT(o.order_id) AS order_count
    FROM customers AS c
    LEFT JOIN orders AS o ON o.customer_id = c.customer_id
    GROUP BY c.customer_id
)
SELECT customer_id, order_count,
       DENSE_RANK() OVER (ORDER BY order_count DESC) AS order_rank
FROM counts
ORDER BY order_rank, customer_id;
```

| customer_id | order_count | order_rank |
| ---: | ---: | ---: |
| 1 | 2 | 1 |
| 2 | 1 | 2 |
| 3 | 0 | 3 |

Customer 3 has no matching order. LEFT JOIN keeps the customer with a NULL order ID, and COUNT on that order ID returns zero. COUNT(*) would include the preserved row. At this point the counts are 2, 1, and 0 for customers 1, 2, and 3.

![The join preserves customers. Counting returns to one row per customer before ranking.](/images/lessons/sql-advanced-46-choose-technique.svg)

The window function adds ranks 1, 2, and 3 to the customer rows without changing the row count. Add one order for customer 2. Both customers with two orders receive rank 1 and customer 3 receives rank 2. The outside `ORDER BY order_rank, customer_id` displays the tied customers by ID, while the expression inside `OVER` still decides ties by order count.

## Choose the tool for the job

JOIN brings in data from related records. EXISTS only asks yes or no, so it avoids producing detail you do not use. GROUP BY changes the grain to aggregate. A window keeps the current grain and computes across related rows. A CTE names a step within one statement; a temporary table keeps a result for several statements within the scope you design.

A CTE is not by itself a stored table or an optimization. A temporary table costs time to create, write, read, gather statistics for and manage over its lifetime; it is worth using only when the benefit of reuse or control over processing justifies that cost.

The two tools also differ in lifetime. A CTE exists only inside the statement that contains it. As the [CTE](/#/lesson/sql-intermediate-cte/learn) lesson showed, PostgreSQL 16 can fold a CTE that is read once into the main query and plan them together. `CREATE TEMP TABLE` creates a table that only the current session can see. Without an `ON COMMIT` clause, the temporary table lives until the session ends. `ON COMMIT DROP` drops the table at the end of the transaction, and `ON COMMIT DELETE ROWS` keeps the table but removes its rows.

“Statistics” are the figures the planner uses to estimate how many rows each step produces, such as a table's row count and the distribution of values in a column. The `ANALYZE` command collects them. For ordinary tables, autovacuum runs `ANALYZE` automatically after enough data changes. Autovacuum cannot read temporary tables, so after loading one, run `ANALYZE` yourself if later statements join or filter on it.

```sql
CREATE TEMP TABLE customer_counts AS
SELECT c.customer_id, COUNT(o.order_id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id;

ANALYZE customer_counts;
```

After these two commands, every other statement in the same session can read `customer_counts` without counting again. If only one statement needs the counts, the `counts` CTE from the first example is enough and skips the table write.

## Change the requirement to test your understanding

If you only need customers with an order, EXISTS can be enough and no aggregation is needed. To keep each order row alongside its customer's count, a window can fit after you select the right set of orders. Selecting exactly two top customers needs a different tie-breaking policy from keeping the two highest order counts.

On the sample, “who has never ordered?” returns only customer 3. A `NOT EXISTS` with the customer key in the subquery expresses the test.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id) AS (VALUES (101, 1), (102, 1), (103, 2))
SELECT c.customer_id
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;
```

| customer_id |
| ---: |
| 3 |

For each customer row, the subquery looks for an order with the same `customer_id`. Customers 1 and 2 have orders and are excluded; customer 3 has none and stays. The question only needs yes or no. If you use `JOIN` for the opposite question, “who has ordered?”, each order produces a row and the result is 1, 1, 2, because customer 1 has two orders. `EXISTS` returns each customer at most once: 1, 2.

“Who ranks second by order count?” needs the count table before ranking and selecting customer 2. The required intermediate data differs: membership in the first case and the size of each count in the second.

## COUNT and DENSE_RANK

### Separate counting from ranking

Read the requirement as ranking customers by order count while preserving those with no orders. Establish the eligible population from customers on the left. Count per customer before ranking. Running `DENSE_RANK` directly on joined but ungrouped rows ranks the wrong grain, with customer 1 still present twice. Read counts separately and verify three rows.

Suppose customer 4 also has one order. Decide whether ties share a rank or whether a cutoff needs a unique position. `DENSE_RANK` gives customers 2 and 4 rank 2 and leaves customer 3 at rank 3. Selecting exactly two customers needs a tiebreaker. Choose the technique after deciding whether the output is a leaderboard or a fixed-size selection.

## Top N per Group

### Rank the first two products in each category

The next report needs a separate ranking for each category. The input is already aggregated to one row per product within a category. In stationery, pen sold 8, while book and ruler both sold 5. Decide whether the report needs exactly two slots or should keep both products tied in second place.

```sql
WITH product_sales(category, product, units_sold) AS (
  VALUES ('stationery', 'pen', 8), ('stationery', 'book', 5),
         ('stationery', 'ruler', 5), ('bags', 'tote', 6), ('bags', 'pouch', 4)
), ranked AS (
  SELECT category, product, units_sold,
         ROW_NUMBER() OVER (
           PARTITION BY category ORDER BY units_sold DESC, product
         ) AS slot,
         DENSE_RANK() OVER (
           PARTITION BY category ORDER BY units_sold DESC
         ) AS sales_rank
  FROM product_sales
)
SELECT category, product, units_sold, slot, sales_rank
FROM ranked
WHERE sales_rank <= 2
ORDER BY category, slot;
```

| category | product | units_sold | slot | sales_rank |
| --- | --- | ---: | ---: | ---: |
| bags | tote | 6 | 1 | 1 |
| bags | pouch | 4 | 2 | 2 |
| stationery | pen | 8 | 1 | 1 |
| stationery | book | 5 | 2 | 2 |
| stationery | ruler | 5 | 3 | 2 |

Tote ranks first in bags even though it sold fewer units than pen, because `PARTITION BY` starts a separate ranking. Ruler takes slot 3 and shares sales rank 2. Changing the filter to `WHERE slot <= 2` keeps book and drops ruler under the chosen alphabetical tie-break. Adding the product name to the `DENSE_RANK` order would split the tie and violate the shared-rank requirement.

## Pivot

### Put first and second place in separate columns

The screen needs one row per category and two product columns. Reuse the ranked rows above. A category has exactly one `slot` 1 and one `slot` 2 if it has enough products. For stationery, put pen in the first column and book in the second under the stated tie-breaking rule.

Group by `category`. For the first column, `FILTER (WHERE slot = 1)` passes just the name at position 1 to `MAX`. The function sees one name and returns it. The second column does the same for position 2. Remove pouch to try a category with only one product. In bags, the second calculation now receives an empty input and returns `NULL`.

```sql runnable
WITH product_sales(category, product, units_sold) AS (
  VALUES ('stationery', 'pen', 8), ('stationery', 'book', 5),
         ('stationery', 'ruler', 5), ('bags', 'tote', 6), ('bags', 'pouch', 4)
), ranked AS (
  SELECT category, product, units_sold,
         ROW_NUMBER() OVER (
           PARTITION BY category ORDER BY units_sold DESC, product
         ) AS slot,
         DENSE_RANK() OVER (
           PARTITION BY category ORDER BY units_sold DESC
         ) AS sales_rank
  FROM product_sales
)
SELECT category,
       MAX(product) FILTER (WHERE slot = 1) AS first_product,
       MAX(product) FILTER (WHERE slot = 2) AS second_product
FROM ranked
GROUP BY category
ORDER BY category;
```

| category | first_product | second_product |
| --- | --- | --- |
| bags | tote | pouch |
| stationery | pen | book |

If we use `sales_rank = 2` for the second column, both book and ruler enter `MAX`. `MAX` returns the greatest name in text order, so the stationery cell becomes `ruler` and book disappears. The kept name depends on alphabetical position, not on any business policy. A report that must include both tied products can keep one row per product or put a list of both names in the cell.

## Summary

Choose the technique from the shape of the answer, then check it on a small set with NULLs, duplicates, non-matches and ties. Once the meaning is right, use the plan and measurements to decide on optimization. You should be able to explain why each step exists for a requirement, not only because it is syntax you just learned.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/queries.html)
