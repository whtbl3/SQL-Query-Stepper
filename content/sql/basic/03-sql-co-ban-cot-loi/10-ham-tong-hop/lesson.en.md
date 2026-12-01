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

Each input row represents a customer. Without `GROUP BY`, PostgreSQL treats all the rows that reach the aggregate as one group. Here the result is a single row holding the number of customers.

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

Mark the rows for each count before running the query. Customers 1 and 2 have records with missing emails.

![COUNT(*) marks IDs 1, 2 and 4. COUNT(email) marks only ID 4.](/images/lessons/sql-count-rows-values.svg)

The first count includes every record. The second adds a mark only where email has a value. The columns total 3 and 1.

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

Keep customers 1, 2 and 4. `COUNT(name)` counts all three names, including both copies of `Alex Rivers`. `COUNT(DISTINCT name)` counts each different non-NULL name once. Predict both counts, then work out how many different non-NULL emails these three customers have.

```sql runnable
SELECT COUNT(name) AS names_present,
       COUNT(DISTINCT name) AS distinct_names,
       COUNT(DISTINCT email) AS distinct_emails
FROM customers
WHERE customer_id IN (1, 2, 4);
```

| names_present | distinct_names | distinct_emails |
| ---: | ---: | ---: |
| 3 | 2 | 1 |

The three names reduce to two different values, `Alex Rivers` and `Customer 4`. For email, customers 1 and 2 have `NULL` and customer 4 supplies the only value, so `COUNT(DISTINCT email)` gives 1. Run `SELECT DISTINCT email` on those same three customers and count the rows it displays:

```sql runnable
SELECT DISTINCT email
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY email NULLS LAST;
```

| email |
| --- |
| customer4@example.test |
| NULL |

`SELECT DISTINCT` combines the two `NULL` emails into one displayed row. `COUNT(DISTINCT email)` counts only the present value, so it returns 1 even though the distinct list has two rows.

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

All six prices contribute to the average because `products.unit_price` requires a value. We will use sample scores below to see what `AVG` does when some values are missing.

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

To get **one lowest-priced product row** from the same six products, sort by price in ascending order and keep the first row.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id BETWEEN 1 AND 6
ORDER BY unit_price ASC, product_id ASC
LIMIT 1;
```

| product_id | unit_price |
| ---: | ---: |
| 5 | 10.00 |

If products tie at the lowest price, `product_id ASC` puts the one with the smallest ID first. `LIMIT 1` then keeps that product’s row.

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

## 7. Which values contribute to a total or average?

A score report has three records, with scores of 10, 20 and `NULL`. The third record has yet to be graded. `SUM`, `AVG`, `MIN` and `MAX` skip its missing score. The two known scores give a sum of 30, an average of `30 / 2 = 15`, a minimum of 10 and a maximum of 20.

What happens if the reporting rule says an ungraded score should count as zero? `COALESCE(score, 0)` converts the missing score to 0 before `AVG` reads it. Compare the two averages on the same three records.

```sql runnable
SELECT SUM(score) AS total_score,
       AVG(score) AS average_score,
       MIN(score) AS lowest_score,
       MAX(score) AS highest_score,
       AVG(COALESCE(score, 0)) AS average_with_zero
FROM (VALUES (10), (20), (NULL)) AS sample(score);
```

| total_score | average_score | lowest_score | highest_score | average_with_zero |
| ---: | ---: | ---: | ---: | ---: |
| 30 | 15 | 10 | 20 | 10 |

The sum of the scores stays 30, and the denominator goes from two to three. This gives `30 / 3 = 10`. Use the replacement before `AVG` when the report defines missing scores as zero.

### Compare no rows, a missing value, and a recorded zero

Use two test records, holding `NULL` and 0, to isolate three inputs. `WHERE FALSE` keeps neither record. Run the query, then change only its last line to `WHERE x IS NULL;` for the missing value and `WHERE x = 0;` for the recorded zero. Which test will give a positive `row_count` and zero `value_count`?

```sql runnable
SELECT COUNT(*) AS row_count,
       COUNT(x) AS value_count,
       SUM(x) AS total,
       AVG(x) AS average
FROM (VALUES (NULL), (0)) AS sample(x)
WHERE FALSE;
```

| Filter | Input | row_count | value_count | total | average |
| --- | --- | ---: | ---: | ---: | ---: |
| `WHERE FALSE` | `[]` | 0 | 0 | NULL | NULL |
| `WHERE x IS NULL` | `[NULL]` | 1 | 0 | NULL | NULL |
| `WHERE x = 0` | `[0]` | 1 | 1 | 0 | 0 |

Each run of this aggregate query without `GROUP BY` produces one result row. With `WHERE x IS NULL`, there is a record to count but no known value to sum or average. With `WHERE x = 0`, the recorded zero counts as a value and participates in both calculations.

If a report uses zero to display a missing total, write `COALESCE(SUM(x), 0)`. That applies a display rule after the sum and makes the first two totals look like the third.

## 8. What about counting per customer?

`SELECT COUNT(*) FROM orders;` gives you the total number of orders. But to know **how many orders each customer has**, one total is not enough.

We need to split the orders into groups by `customer_id`, then count each group. That is the subject of the next lesson.

Three orders have customer IDs 1, 1, and 2. `COUNT(*)` over the whole set gives 3. With `GROUP BY` `customer_id`, customer 1 gets 2 and customer 2 gets 1. Decide whether the result needs one row for the store or one row per customer before adding `GROUP BY`.

## Summary

`COUNT` counts, `SUM` adds up, `AVG` averages, and `MIN` and `MAX` find the smallest and largest values. Before reading an aggregate result, be clear about **which rows are being counted or calculated** and **what the result means**.

Lesson 11 shows how to aggregate data **separately for each group** with `GROUP BY`.
