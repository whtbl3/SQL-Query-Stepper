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

## 2. Sorting product prices

The `products` table holds product prices in `unit_price`. Look at the first six products:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

To sort these products by price from highest to lowest:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY unit_price DESC;
```

The result:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 3 | 40.00 |
| 2 | 30.00 |
| 6 | 20.00 |
| 5 | 10.00 |

We still get the same six products, but now in order of price.

## 3. What if two products cost the same?

In Chalkline Store, products 3 and 8 both cost `40.00`. If you only write `ORDER BY unit_price DESC`, PostgreSQL does not have to put those two in any particular order.

To have the smaller ID come first when prices are equal, add a second column:

```sql runnable
SELECT product_id, unit_price
FROM products
ORDER BY unit_price DESC, product_id ASC;
```

PostgreSQL sorts by price, descending, first. When prices are equal, it uses `product_id`, ascending, to decide the order.

A simple way to remember it: **the first column is the main criterion; the second is used when the first one ties**. For lists that need a stable order, adding an identifier as the last criterion is often very useful.

## 4. LIMIT — Taking only the first rows

If you only want the three most expensive of the first six products:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY unit_price DESC, product_id ASC
LIMIT 3;
```

The result:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 3 | 40.00 |

`LIMIT 3` means take **at most the first three rows** after sorting. If the query only finds two rows, the result has only two.

What matters: `LIMIT 3` does not know about “the three most expensive”. It is `ORDER BY unit_price DESC` that decides which products come first; `LIMIT` only caps the number of rows.

## 5. OFFSET — Skipping the first rows

Suppose you want to show the product list in pages of three products each.

**Page 1:**

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY product_id
LIMIT 3 OFFSET 0;
```

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |

**Page 2:**

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY product_id
LIMIT 3 OFFSET 3;
```

| product_id | unit_price |
| ---: | ---: |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

`OFFSET 3` means skip the first three rows; then `LIMIT 3` takes at most the next three. This is one simple way to page through results.

If products are added or deleted while someone is moving between pages, though, the rows' positions can shift. Large systems also use other paging techniques; here you only need to understand how `LIMIT` and `OFFSET` work.

## 6. Sorting when there is NULL

In `customers`, a few people have no email address. When sorting by email ascending, PostgreSQL puts NULL last by default. To put NULL first, you can write:

```sql runnable
SELECT customer_id, name, email
FROM customers
ORDER BY email ASC NULLS FIRST, customer_id ASC;
```

`NULLS FIRST` brings the rows with no email to the front. `NULLS LAST` sends them to the end. Here, `customer_id` is a secondary criterion, so rows with the same email are sorted clearly.

## 7. Putting it together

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
