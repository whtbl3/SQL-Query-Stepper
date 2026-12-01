---
schema_version: 1
title: SELECT and FROM — Your first query
description: 'Lesson 04: SELECT and FROM — your first query, with examples on Chalkline Store and PostgreSQL 16.'
---

# SELECT and FROM — Your first query

In the previous chapter we opened customer 1’s record and found Alex Rivers with no email on file. The support team now wants a contact list so it can see which addresses are still missing. Each result row represents one account, including the accounts with a `NULL` email. First choose the table that stores those accounts, then choose the two pieces of information to display. Those decisions become `FROM` and `SELECT`.

## 1. What are SELECT and FROM for?

Here are a few customers in the `customers` table:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

The three records stay on their own rows. Pick out the two columns the list needs.

![All three input rows remain. SELECT name, email projects the two shaded columns and leaves out customer_id.](/images/lessons/sql-column-projection.svg)

The shaded columns are `name` and `email`. The source still has `customer_id`. Both Alex Rivers rows remain, and a missing email still reads NULL.

To get the name and email, write:

```sql runnable
SELECT name, email
FROM customers;
```

Read the SQL line by line:

- `SELECT name, email`: take the two columns `name` and `email`.
- `FROM customers`: take the data from the `customers` table.
- `;`: end the statement.

The result has two columns. From here on, the excerpts in this lesson are shown in source ID order so you can trace each record.

| name | email |
| --- | --- |
| Alex Rivers | NULL |
| Alex Rivers | NULL |
| Customer 4 | customer4@example.test |

`FROM customers` supplies the source records. This query reads one table and omits `WHERE`, so every row passes through. `SELECT name, email` picks two cells from each row, a step called **projection**. PostgreSQL treats this plain `SELECT` as `SELECT ALL` by default. Both `(Alex Rivers, NULL)` rows therefore remain even though their IDs are out of view.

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

Return to the contact list and reverse the two columns. Predict how many rows the three sample records contribute to `SELECT email, name FROM customers`.

```sql runnable
SELECT email, name
FROM customers;
```

| email | name |
| --- | --- |
| NULL | Alex Rivers |
| NULL | Alex Rivers |
| customer4@example.test | Customer 4 |

The sample still contributes three rows. The order in `SELECT` puts `email` before `name`.

## 3. Changing the table with FROM

When you need products instead of customers, switch to the `products` table:

```sql runnable
SELECT product_id, unit_price
FROM products;
```

Excerpt shown by product ID.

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

`*` expands to **every column** currently in the table. Here are the six headings and the row for store 1.

| store_id | store_code | name | city | opened_on | is_active |
| ---: | --- | --- | --- | --- | --- |
| 1 | STORE-NY | North Store | New York | 2020-01-01 | true |

That is handy for exploring data. But if you only need the store's ID and name, choose exactly those two columns:

```sql runnable
SELECT store_id, name
FROM stores;
```

| store_id | name |
| ---: | --- |
| 1 | North Store |

Naming the columns you need makes the query easier to understand and avoids fetching more information than you need.

## 5. AS — A clear name for a result column

Suppose you want the result to show the heading `customer_name` instead of `name`:

```sql runnable
SELECT customer_id, name AS customer_name
FROM customers;
```

Excerpt shown by customer ID.

| customer_id | customer_name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

When you select a column directly and leave out the alias, PostgreSQL uses the source column name as the heading. The keyword `AS` assigns an **alias** to the result column. The two `Alex Rivers` values stay the same while the heading changes from `name` to `customer_name`.

You can also write `unit_price AS listed_price` when you want the price column to appear as `listed_price`.

## 6. What determines row order?

When a query omits `ORDER BY`, PostgreSQL can return the rows in any order. The excerpts in this lesson are shown by ID so you can follow each source row. In Lesson 06 you will ask PostgreSQL to return results in a chosen order.

## 7. What if PostgreSQL says a column does not exist?

Suppose you write:

```sql
SELECT customer_name
FROM customers;
```

PostgreSQL reports an error because `customer_name` is not a column of the table. The real column is `name`. To display it as `customer_name`, write `name AS customer_name`.

When you hit this error, check the columns in the Database Explorer and correct the name. You do not need to memorize every table's structure from the start.

## 8. Turn a request into two choices

The sales team asks for “product IDs and names.” Before reading the SQL, choose the source table, predict the two headings in order, and decide how the row count will change compared with the ID-and-price list.

```sql runnable
SELECT product_id, name
FROM products;
```

Read `FROM products` to see that each row represents one product. The headings are `product_id` followed by `name`. Every product still contributes one row, so the count matches the ID-and-price list. The first two rows of the excerpt in ID order are `(1, Product 1)` and `(2, Product 2)`.

### When two result rows look alike

If two products share a name and the list shows only `name`, the default `ALL` keeps both rows. Keep `product_id` when you need to tell the products apart. Lesson 07 uses `DISTINCT` when the goal is to list each name once.

## Summary

A simple SELECT query answers two questions: **which columns?** and **from which table?** `SELECT` answers the first, `FROM` the second. Use `*` when you need to see every column, and `AS` when you want a clearer name in the output.

In Lesson 05 we will learn `WHERE`, to pick **exactly the rows** we need instead of taking every customer or product.
