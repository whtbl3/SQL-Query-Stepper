---
schema_version: 1
title: CROSS JOIN — Making every combination
description: 'Lesson 06: The Cartesian product, N × M rows, and combinations that are not real relationships.'
---

# Lesson 06. CROSS JOIN — Making every combination

Unlike a JOIN on keys, CROSS JOIN **does not look for records that are already related**. It makes every pair between two sets of data. For example, a manager planning distribution wants a list of every possible store–product pair.

## 1. Making combinations from two sets

The first two stores are North Store and East Store; the first two products are Product 1 and Product 2.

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

There are 2 stores and 2 products, so we get 2 × 2 = 4 rows. CROSS JOIN needs no ON.

## 2. The N × M row count

Chalkline Store has four stores and 30 products. A CROSS JOIN of the two whole tables makes 120 combinations:

```sql runnable
SELECT COUNT(*) AS combination_count
FROM stores AS s CROSS JOIN products AS p;
```

| combination_count |
|---:|
| 120 |

If one table has 1,000 rows and the other 1,000 rows, the result has 1,000,000 rows **before any filtering**. So estimate the size before you use a CROSS JOIN.

## 3. A combination is not a real relationship

A `North Store – Product 1` row made by CROSS JOIN only means the pair was listed. It **does not prove** that the store stocks the product or has ever sold it. To analyse real relationships, you need the table that holds them, joined on the right keys.

## 4. CROSS JOIN versus INNER JOIN

```sql
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
```

The ON condition only pairs an order with the customer it is linked to. If you replace it with a CROSS JOIN, every order is combined with every customer, and the result no longer describes who placed which order.

## 5. Forgetting the JOIN condition

The comma syntax `FROM stores s, products p` also makes a Cartesian product. If you list two tables by mistake without a join condition, the number of rows can balloon. Use `CROSS JOIN` when you mean to make combinations; use a JOIN with ON when you are following a relationship.

## 6. Right and wrong multiplication of rows

An order with three lines gives three rows when you JOIN orders to order_items: that is **the right grain**. CROSS JOIN makes every pair, whether a real link exists or not. When the row count looks odd, check the grain and the JOIN condition before reaching for DISTINCT.

## Summary

CROSS JOIN makes every combination. Before any outer filter, the number of rows is the product of the two sides' row counts. Use it on purpose, and do not mistake a combination for a real transaction.
