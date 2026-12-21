---
schema_version: 1
title: ORDER BY, LIMIT and OFFSET
description: 'Lesson 06: ORDER BY, LIMIT and OFFSET, with examples on Chalkline Store and PostgreSQL 16.'
---

# ORDER BY, LIMIT and OFFSET — Sorting and limiting results

You already know how to use `WHERE` to find the rows you need. But when a table has many products, a manager may want to see **the most expensive first**, or only **five rows per page**. That is the job of `ORDER BY`, `LIMIT` and `OFFSET`.

## 1. ORDER BY — Sorting by a column

Here are a few customers in Chalkline Store:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

To have smaller customer IDs come first, write:

```sql runnable
SELECT customer_id, name
FROM customers
ORDER BY customer_id ASC;
```

`ORDER BY customer_id` asks for the rows sorted by customer ID. `ASC` is short for *ascending*. You can leave `ASC` out, since it is the default direction.

The other way round, to have larger IDs first:

```sql runnable
SELECT customer_id, name
FROM customers
ORDER BY customer_id DESC;
```

For the three rows above, the descending order is:

| customer_id | name |
| ---: | --- |
| 4 | Customer 4 |
| 2 | Alex Rivers |
| 1 | Alex Rivers |

`DESC` means descending. Remember that without `ORDER BY`, PostgreSQL **does not guarantee the order of the rows it returns**. So when order matters, you have to say so in the SQL.

## 2. Sort by price and break ties

The `products` table stores prices in `unit_price`. Use the eight Chalkline Store products with IDs 1 through 8 for the sorting and paging examples.

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |
| 7 | 30.00 |
| 8 | 40.00 |

Products 3 and 8 both cost 40. With just `ORDER BY unit_price DESC`, PostgreSQL puts them after 50 and before 30. Either product can come before the other. Add a **secondary sort key**, a rule for breaking ties on price. Use the smaller product ID first.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 8
ORDER BY unit_price DESC, product_id;
```

PostgreSQL compares prices from highest to lowest. It compares IDs only when prices tie. Each key has its own direction. Because we omit the direction for `product_id`, that key defaults to `ASC` even though price uses `DESC`. Here are the positions in the sorted list.

| Position | product_id | unit_price |
| ---: | ---: | ---: |
| 1 | 1 | 75.00 |
| 2 | 4 | 50.00 |
| 3 | 3 | 40.00 |
| 4 | 8 | 40.00 |
| 5 | 2 | 30.00 |
| 6 | 7 | 30.00 |
| 7 | 6 | 20.00 |
| 8 | 5 | 10.00 |

## 3. LIMIT — Take the first three rows

Add `LIMIT 3` to take at most the first three of the eight products we just sorted. Before running the query, predict which product will be third if you change only the secondary key to `product_id DESC`.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 8
ORDER BY unit_price DESC, product_id
LIMIT 3;
```

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 3 | 40.00 |

With ascending IDs, product 3 takes the third position. Change to `product_id DESC` and product 8 takes it, giving IDs `1, 4, 8`. The prices in the three positions are still 75, 50, and 40. `ORDER BY` sets the order and `LIMIT` stops after at most three rows.

## 4. OFFSET — Skip the first rows

To return a slice from the middle of the list, use `OFFSET` to skip rows at the start and `LIMIT` to set how many rows to take. Omitting `OFFSET` defaults to 0. Omitting `LIMIT` returns every row that remains. Before running the query, use the **Position** column in the sorted list to predict which two rows follow positions 1 and 2.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 8
ORDER BY unit_price DESC, product_id
LIMIT 2 OFFSET 2;
```

| Clause after `ORDER BY` | Positions kept | Product IDs |
| --- | --- | --- |
| `LIMIT 2 OFFSET 2` | 3, 4 | 3, 8 |
| `LIMIT 3 OFFSET 6` | 7, 8 | 6, 5 |
| `OFFSET 2` | 3–8 | 3, 8, 2, 7, 6, 5 |

`LIMIT 2 OFFSET 2` keeps the two products priced at 40. With `LIMIT 3 OFFSET 6`, only the last two rows remain. With just `OFFSET 2` and no `LIMIT`, six rows remain, starting at product 3 and ending at product 5 in the displayed order.

The diagram below shows the same slicing rule with the five products whose IDs are 1–5, this time sorted by ascending price. Skip the positions for products 5 and 2, then take products 3 and 4.

![Sort the five prices, skip 10 and 30, and return 40 and 50.](/images/lessons/sql-sort-slice.svg)

### When a product appears between page requests

Reuse the prices of the eight products above to simulate a changing list. `VALUES` supplies sample rows inside the query. `AS sample_products(product_id, unit_price)` names the source and its two columns. The `SELECT` reads the whole sample, so we can add a row to `VALUES` without writing to Chalkline Store.

```sql runnable
SELECT product_id, unit_price
FROM (VALUES
    (1, 75.00), (2, 30.00), (3, 40.00), (4, 50.00),
    (5, 10.00), (6, 20.00), (7, 30.00), (8, 40.00)
) AS sample_products(product_id, unit_price)
ORDER BY unit_price ASC, product_id
LIMIT 3;
```

On the first request, page 1 returns `5, 6, 2`. Products 2 and 7 both cost 30, so ID 2 comes first and takes the last spot on the page. To simulate a new product appearing before you open page 2, add `, (31, 5.00)` after `(8, 40.00)` in `VALUES`, then change the final line to `LIMIT 3 OFFSET 3;`. Compare the sorted positions before and after adding the row.

| Sorted positions | Before the addition (8 products) | After the addition (9 products) |
| --- | --- | --- |
| 1–3 (`LIMIT 3`) | 5, 6, **2** | 31, 5, 6 |
| 4–6 (`LIMIT 3 OFFSET 3`) | 7, 3, 8 | **2**, 7, 3 |
| 7 onward | 4, 1 | 8, 4, 1 |

The price of 5 puts ID 31 first and moves ID 2 from position 3 to position 4. `OFFSET 3` skips the first three rows of the current result, now `31, 5, 6`. A reader who opened page 1 before the addition sees ID 2 again on page 2. A unique secondary key keeps the order stable when the input stays fixed.

## 5. NULLS FIRST and NULLS LAST

### Choose where missing values appear

Customers 1 and 2 have no email. Customer 4 has `customer4@example.test`. Suppose a contact report needs descending email order with missing emails at the end. With just `ORDER BY email DESC`, PostgreSQL puts `NULL` first by default. The second sort key puts customer 1 before customer 2 among the two rows with missing email.

```sql runnable
SELECT customer_id, email
FROM customers
WHERE customer_id = 1 OR customer_id = 2 OR customer_id = 4
ORDER BY email DESC, customer_id;
```

| Email ordering in PostgreSQL | Customer IDs in result order |
| --- | --- |
| `email ASC, customer_id` | 4, 1, 2 |
| `email DESC, customer_id` | 1, 2, 4 |
| `email DESC NULLS LAST, customer_id` | 4, 1, 2 |

The `ASC` default is `NULLS LAST`. The `DESC` default is `NULLS FIRST`. To meet the report's requirement, add `NULLS LAST` after `email DESC` in the query above. Customer ID still places the two rows with no email in a consistent order. [PostgreSQL 16 — Sorting rows](https://www.postgresql.org/docs/16/queries-order.html)

## 6. Putting it together

Read this query:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE unit_price >= 40
ORDER BY unit_price DESC, product_id ASC
LIMIT 5;
```

It asks: **find the products priced 40 or more, sort them from most expensive down, and take at most five**.

`WHERE` picks the rows that qualify; `ORDER BY` puts them in order; `LIMIT` sets how many rows are shown. Three parts, three different jobs.

## Summary

Use `ORDER BY` when you need sorting, `LIMIT` when you only need the first few rows, and `OFFSET` when you want to skip the rows before them. When taking the top products or paging, sort explicitly so you do not depend on whatever order the result happens to come in.

The next lesson shows how to **remove repeated rows from a result** with `DISTINCT`.
