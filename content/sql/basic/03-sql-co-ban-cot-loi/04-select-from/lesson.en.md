---
schema_version: 1
title: SELECT and FROM — Your first query
description: 'Lesson 04: SELECT and FROM — your first query, with examples on Chalkline Store and PostgreSQL 16.'
---

# SELECT and FROM — Your first query

We already know Chalkline Store keeps customer information in the `customers` table and product information in the `products` table. Now let's get some data out with SQL.

Say you need to see customers' names and emails. You do not need every column of the table; you only ask PostgreSQL to return those two pieces of information. The first two keywords to learn are **SELECT** and **FROM**.

## 1. What are SELECT and FROM for?

Here are a few customers in the `customers` table:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

To get the name and email, write:

```sql runnable
SELECT name, email
FROM customers;
```

Read the SQL line by line:

- `SELECT name, email`: take the two columns `name` and `email`.
- `FROM customers`: take the data from the `customers` table.
- `;`: end the statement.

The result has two columns:

| name | email |
| --- | --- |
| Alex Rivers | NULL |
| Alex Rivers | NULL |
| Customer 4 | customer4@example.test |

*The table above shows a few rows so they are easy to look at.*

Notice that `customer_id` no longer appears? That is because we did not choose it in `SELECT`. **SELECT takes only the columns you ask for; the data in the table stays as it is.**

## 2. How do you get more columns?

The first two customers are both called `Alex Rivers`. To tell them apart, take the customer ID as well:

```sql runnable
SELECT customer_id, name
FROM customers;
```

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Every column you want to see goes after `SELECT`, separated by commas. You can take one column, two, or many.

The order you list them in is also the order of the columns in the result. For example, `SELECT email, name` shows `email` before `name`.

## 3. Changing the table with FROM

When you need products instead of customers, switch to the `products` table:

```sql runnable
SELECT product_id, unit_price
FROM products;
```

A few rows of product data:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |

`product_id` is the product's ID; `unit_price` is the list price of one unit. We only change the table name and the column list; the shape of the SQL stays exactly the same:

```sql
SELECT column_name
FROM table_name;
```

In the practice environment, you can open the Database Explorer to find table and column names. Column names must be spelled correctly. For example, the `products` table has `unit_price`; there is no `price` column.

## 4. SELECT * — Every column

When you meet a new table and want to know what it holds, you can use `*`:

```sql runnable
SELECT *
FROM stores;
```

`*` means **every column** of the table. So the SQL above shows all the columns `stores` currently has.

That is handy for exploring data. But if you only need the store's ID and name, choose exactly those two columns:

```sql runnable
SELECT store_id, name
FROM stores;
```

Naming the columns you need makes the query easier to understand and avoids fetching more information than you need.

## 5. AS — A clear name for a result column

Suppose you want the result to show the heading `customer_name` instead of `name`:

```sql runnable
SELECT customer_id, name AS customer_name
FROM customers;
```

A few rows of the result:

| customer_id | customer_name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

The keyword `AS` gives the result column an **alias**. The column in the table is still `name`; we only change the name used for display.

You can also write `unit_price AS listed_price` when you want the price column to appear as `listed_price`.

## 6. Two things to remember when reading results

**First, SELECT does not sort the data by itself.** If you see customer IDs going up, that order is not guaranteed. Later we will use `ORDER BY` when we need sorting.

**Second, SELECT does not remove repeated values by itself.** In `customers`, two customers share the name `Alex Rivers`. So `SELECT name FROM customers;` may show that name twice. That is correct: each row is one customer record.

We will learn to get values without repeats using `DISTINCT` in Lesson 07.

## 7. What if PostgreSQL says a column does not exist?

Suppose you write:

```sql
SELECT customer_name
FROM customers;
```

PostgreSQL reports an error because `customer_name` is not a column of the table. The real column is `name`. To display it as `customer_name`, write `name AS customer_name`.

When you hit this error, check the columns in the Database Explorer and correct the name. You do not need to memorize every table's structure from the start.

## Summary

A simple SELECT query answers two questions: **which columns?** and **from which table?** `SELECT` answers the first, `FROM` the second. Use `*` when you need to see every column, and `AS` when you want a clearer name in the output.

In Lesson 05 we will learn `WHERE`, to pick **exactly the rows** we need instead of taking every customer or product.
