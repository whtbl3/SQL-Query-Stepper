---
schema_version: 1
title: CROSS JOIN — Making every combination
description: 'Lesson 06: The Cartesian product, N × M rows, and combinations that are not real relationships.'
---

# Lesson 06. CROSS JOIN — Making every combination

Unlike a JOIN on keys, CROSS JOIN **does not look for records that are already related**. It makes every pair between two sets of data. For example, a manager planning distribution wants a list of every possible store–product pair.

## CROSS JOIN

### Pair each store with every product

The first two stores are North Store and East Store; the first two products are Product 1 and Product 2.

Write down the products for store 1 first. Then repeat the full list for store 2. You can predict the output size before looking at the query.

Read a row as a store and a column as a product. Each cell is one output pair, including when the IDs on its two sides differ. Predict `2 × 2 = 4` rows from the two rows and two columns.

![The two-store by two-product matrix contains (1,1), (1,2), (2,1), and (2,2).](/images/lessons/sql-cross-join-grid.svg)

The cells become the rows the query will display in store and product order. Add one product column and each store row receives one new cell.

```sql runnable
SELECT s.store_id, s.name AS store_name,
       p.product_id, p.name AS product_name
FROM stores AS s
CROSS JOIN products AS p
WHERE s.store_id IN (1, 2)
  AND p.product_id IN (1, 2)
ORDER BY s.store_id, p.product_id;
```

| store_id | store_name | product_id | product_name |
|---:|---|---:|---|
| 1 | North Store | 1 | Product 1 |
| 1 | North Store | 2 | Product 2 |
| 2 | East Store | 1 | Product 1 |
| 2 | East Store | 2 | Product 2 |

Store 1 makes pairs `(1, 1)` and `(1, 2)`. Store 2 makes pairs `(2, 1)` and `(2, 2)`. The `WHERE` conditions restrict the two lists of IDs. The cross join pairs every store in its list with every product in its list. Add one product and you get one more row for each store, for six rows in total. A pair says that the combination was listed. A stock record would be needed to show that the product is actually present there.

Read across the row for store 1 to find both product pairs. Store 2 does the same, making four pairs.

## The N × M row count

Chalkline Store has four stores and 30 products. A CROSS JOIN of the two whole tables makes 120 combinations:

```sql runnable
SELECT COUNT(*) AS combination_count
FROM stores AS s CROSS JOIN products AS p;
```

| combination_count |
|---:|
| 120 |

The formula counts input rows, including repeats. Two identical input rows each pair with every row on the other side. Logically, the product has `N × M` rows before an outer filter. Try changing the first query's product filter to `p.product_id IN (1, 2, 3)` to get six rows. If either input is empty, there are zero possible pairs.

## A combination is not a real relationship

A `North Store – Product 1` row made by CROSS JOIN only means the pair was listed. It **does not prove** that the store stocks the product or has ever sold it. To analyse real relationships, you need the table that holds them, joined on the right keys.

Stores A and B crossed with months 1 and 2 produce four combinations, including (B, 2) with no sales. That combination is a report cell to measure. A left join to sales can show that it has no matching activity. The combination’s presence does not establish that a sale occurred.

## Forgetting the JOIN condition

With two sources, `A CROSS JOIN B`, `A INNER JOIN B ON TRUE`, and `FROM A, B` all pair every row from A with every row from B. If you remove `ON` from an ordinary `A JOIN B ON ...`, PostgreSQL reports a syntax error. In the comma form, leaving out a matching condition in `WHERE` is valid SQL and leaves the full product.

Try the comma form on two sample customers and three orders. One column shows the customer from the left side and another shows the customer ID stored on the order.

```sql runnable
WITH sample_customers(customer_id) AS (
    VALUES (1), (2)
), sample_orders(order_id, customer_id) AS (
    VALUES (101, 1), (102, 1), (103, 2)
)
SELECT c.customer_id, o.order_id,
       o.customer_id AS order_customer_id
FROM sample_customers AS c, sample_orders AS o
ORDER BY c.customer_id, o.order_id;
```

| customer_id | order_id | order_customer_id |
| ---: | ---: | ---: |
| 1 | 101 | 1 |
| 1 | 102 | 1 |
| 1 | 103 | 2 |
| 2 | 101 | 1 |
| 2 | 102 | 1 |
| 2 | 103 | 2 |

Customer 1 gets paired with order 103, even though that order belongs to customer 2. Add `WHERE c.customer_id = o.customer_id` before `ORDER BY` to keep only the three pairs with equal IDs. An explicit `JOIN ... ON c.customer_id = o.customer_id` expresses the same key relationship.

## Right and wrong multiplication of rows

An order with three lines gives three rows when you JOIN orders to order_items: that is **the right grain**. CROSS JOIN makes every pair, whether a real link exists or not. When the row count looks odd, check the grain and the JOIN condition before reaching for DISTINCT.

Two stores times three months gives six valid rows when the report requests one per store and month. If one order appears six times in an order-level report, that expansion is wrong. Trace one ID to see whether each output row represents a requested combination or an existing record.

## Build a report grid for shifts with no sales

The store reports revenue by channel and shift. A cell stands for one channel and shift, including shifts with no recorded sale. Use this self-contained sample with two channels (`web` and `store`) and three shifts (`morning`, `afternoon`, and `evening`). First build all six cells.

```sql runnable
WITH channels(channel) AS (
    VALUES ('web'), ('store')
), shifts(shift) AS (
    VALUES ('morning'), ('afternoon'), ('evening')
)
SELECT channel, shift
FROM channels CROSS JOIN shifts
ORDER BY channel, shift;
```

| channel | shift |
| --- | --- |
| store | afternoon |
| store | evening |
| store | morning |
| web | afternoon |
| web | evening |
| web | morning |

Now add four sample transactions. Each transaction contributes an amount to one cell.

| channel | shift | amount |
| --- | --- | ---: |
| web | morning | 30 |
| web | morning | 50 |
| web | afternoon | 40 |
| store | evening | 20 |

Group by both `channel` and `shift` to get at most one total per cell. The two web morning transactions combine to give 80. The grouped table `sales` has three rows.

| channel | shift | revenue |
| --- | --- | ---: |
| store | evening | 20 |
| web | afternoon | 40 |
| web | morning | 80 |

Keep all six cells with LEFT JOIN. The condition compares both keys, so `(web, evening)` finds no match and gets `NULL` in `revenue`. Predict what would happen if you joined by channel alone. The web evening cell would pick up two rows, one for each of the other web shifts with sales.

```sql runnable
WITH channels(channel) AS (
    VALUES ('web'), ('store')
), shifts(shift) AS (
    VALUES ('morning'), ('afternoon'), ('evening')
), transactions(channel, shift, amount) AS (
    VALUES ('web', 'morning', 30), ('web', 'morning', 50),
           ('web', 'afternoon', 40), ('store', 'evening', 20)
), sales AS (
    SELECT channel, shift, SUM(amount) AS revenue
    FROM transactions
    GROUP BY channel, shift
)
SELECT c.channel, s.shift, sales.revenue
FROM channels AS c
CROSS JOIN shifts AS s
LEFT JOIN sales ON sales.channel = c.channel AND sales.shift = s.shift
ORDER BY c.channel, s.shift;
```

| channel | shift | revenue |
| --- | --- | ---: |
| store | afternoon | NULL |
| store | evening | 20 |
| store | morning | NULL |
| web | afternoon | 40 |
| web | evening | NULL |
| web | morning | 80 |

If the store has a complete transaction record and defines no sales as zero revenue, the report can use `COALESCE(sales.revenue, 0)`. Keep `NULL` when an absent record may mean the data has yet to arrive.

### Limit the inputs for a large grid

A grid of 100 products, 365 days, and 20 stores gives 730,000 cells before adding any sales figures. Restrict the inputs to the report's scope before making the combinations.

In the CTE lesson we will combine a list of tracked entities with UTC days, then check both the key and the time range against transactions.

## Summary

CROSS JOIN makes every combination. Before any outer filter, the number of rows is the product of the two sides' row counts. Use it on purpose, and do not mistake a combination for a real transaction.
