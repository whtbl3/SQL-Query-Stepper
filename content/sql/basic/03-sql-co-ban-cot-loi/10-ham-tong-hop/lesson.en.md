---
schema_version: 1
title: Aggregate functions — COUNT, SUM, AVG, MIN, MAX
description: 'Lesson 10: Aggregate functions — COUNT, SUM, AVG, MIN, MAX, with examples on Chalkline Store and PostgreSQL 16.'
---

# COUNT, SUM, AVG, MIN and MAX — Calculating across many rows

In Lesson 09 you used `LOWER` or `ROUND` to process one value in each row. But a manager also needs broader numbers: **how many customers are there? What is the average product price? What is the highest price?**

These questions need calculations over many rows of data. SQL has **aggregate functions** for that.

## 1. COUNT(*) — Counting rows

To count the customers in the `customers` table:

```sql runnable
SELECT COUNT(*) AS total_customers
FROM customers;
```

`COUNT(*)` counts the rows in the table. `AS total_customers` names the result column.

The difference from `SELECT customer_id, name` is that we no longer see each customer; the result has a single row holding the number of customers.

To count products instead of customers, just change the table:

```sql runnable
SELECT COUNT(*) AS total_products
FROM products;
```

## 2. COUNT(column) — Counting only non-NULL values

`COUNT(*)` and `COUNT(email)` are not the same. Look at three customers:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

These three rows are three customers, but only one of them has an email value.

Write a query that shows the difference:

```sql runnable
SELECT COUNT(*) AS total_customers,
       COUNT(email) AS customers_with_email
FROM customers
WHERE customer_id IN (1, 2, 4);
```

The result:

| total_customers | customers_with_email |
| ---: | ---: |
| 3 | 1 |

`COUNT(*)` counts all three rows. `COUNT(email)` counts only the rows whose email is **not NULL**.

So to count every customer, use `COUNT(*)`. To count the rows that have given an email, use `COUNT(email)`.

### COUNT(DISTINCT column)

You learned `DISTINCT` in Lesson 07. You can combine it with `COUNT` to count values without repeats:

```sql runnable
SELECT COUNT(DISTINCT name) AS distinct_names
FROM customers
WHERE customer_id IN (1, 2, 4);
```

The result is `2`, because these three customers have two different names: `Alex Rivers` and `Customer 4`.

That is the number of **different names**, not the number of customers. Two customers can still share a name.

## 3. SUM — Adding up

Look at the prices of the first six products:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

To add up the prices in this table:

```sql runnable
SELECT SUM(unit_price) AS total_listed_price
FROM products
WHERE product_id BETWEEN 1 AND 6;
```

The result:

| total_listed_price |
| ---: |
| 225.00 |

Because `75 + 30 + 40 + 50 + 10 + 20 = 225`.

**Note:** this is the total list price of six products, **not sales revenue**. To work out revenue, we need to know which products were sold, in what quantity, and the value of each transaction.

## 4. AVG — The average

With the same six products, the average price is the total divided by the number of products:

```sql runnable
SELECT ROUND(AVG(unit_price), 2) AS average_price
FROM products
WHERE product_id BETWEEN 1 AND 6;
```

The result:

| average_price |
| ---: |
| 37.50 |

Because `225 / 6 = 37.50`.

`AVG` ignores NULL values when averaging. It does not replace NULL with 0. In Chalkline Store, `products.unit_price` must have a value, so we meet no NULL in this column; the rule of ignoring NULL still matters a lot when you study other tables.

## 5. MIN and MAX — The smallest and largest values

To find the lowest and highest prices of the six products:

```sql runnable
SELECT MIN(unit_price) AS lowest_price,
       MAX(unit_price) AS highest_price
FROM products
WHERE product_id BETWEEN 1 AND 6;
```

The result:

| lowest_price | highest_price |
| ---: | ---: |
| 10.00 | 75.00 |

`MIN` takes the smallest value and `MAX` the largest. But `MIN(unit_price)` only returns **the price**; it does not return the ID of the product with that price.

To see **one** cheapest product with its ID, you can use:

```sql runnable
SELECT product_id, unit_price
FROM products
ORDER BY unit_price ASC, product_id ASC
LIMIT 1;
```

This query picks one row. If several products share the lowest price, only one appears because of `LIMIT 1`.

## 6. WHERE changes which rows are calculated

To average only the products priced 40 or more:

```sql runnable
SELECT COUNT(*) AS product_count,
       ROUND(AVG(unit_price), 2) AS average_price
FROM products
WHERE product_id BETWEEN 1 AND 6
  AND unit_price >= 40;
```

Among the first six products, only three prices remain: `75`, `40` and `50`.

| product_count | average_price |
| ---: | ---: |
| 3 | 55.00 |

`WHERE` picks the matching rows **before** PostgreSQL calculates `COUNT` and `AVG`. So changing the WHERE condition changes the aggregate result.

## 7. What if there are no rows to calculate?

Chalkline Store does not allow negative product prices. Try:

```sql runnable
SELECT COUNT(*) AS product_count,
       SUM(unit_price) AS total_listed_price
FROM products
WHERE unit_price < 0;
```

The result:

| product_count | total_listed_price |
| ---: | --- |
| 0 | NULL |

`COUNT(*)` returns `0` because no row meets the condition. `SUM` returns NULL because there is no value to add up. In the same way, `AVG`, `MIN` and `MAX` return NULL when there is no non-NULL value to process.

If a report really should show 0 instead of a NULL total, we can write `COALESCE(SUM(unit_price), 0)`. Use it only when 0 says correctly what you want to report.

## 8. What about counting per customer?

`SELECT COUNT(*) FROM orders;` gives you the total number of orders. But to know **how many orders each customer has**, one total is not enough.

We need to split the orders into groups by `customer_id`, then count each group. That is the subject of the next lesson.

## Summary

`COUNT` counts, `SUM` adds up, `AVG` averages, and `MIN` and `MAX` find the smallest and largest values. Before reading an aggregate result, be clear about **which rows are being counted or calculated** and **what the result means**.

Lesson 11 shows how to aggregate data **separately for each group** with `GROUP BY`.
