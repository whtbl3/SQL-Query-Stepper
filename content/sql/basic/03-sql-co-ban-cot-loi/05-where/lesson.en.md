---
schema_version: 1
title: WHERE — Filtering rows by a condition
description: 'Lesson 05: WHERE — filtering rows by a condition, with examples on Chalkline Store and PostgreSQL 16.'
---

# WHERE — Filtering rows by a condition

In Lesson 04 you learned to take names and emails from the `customers` table. But if you only want the customers named `Alex Rivers`, there is no need to look through the whole list. Let PostgreSQL find them with **WHERE**.

## 1. WHERE picks the rows that meet a condition

Look at the customers table:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

To find the customers named `Alex Rivers`, write:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE name = 'Alex Rivers';
```

Of the three customers above, the matching rows are:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

`WHERE name = 'Alex Rivers'` means **pick only the rows whose name equals Alex Rivers**. `Customer 4` does not appear because the name does not match.

Note that the query returns two customers with the same name. They are two people with different IDs, not one record repeated by mistake.

## 2. The comparison operators you will use most

Besides `=`, SQL has these operators:

| Operator | Meaning | Example |
| --- | --- | --- |
| `=` | Equal to | `unit_price = 40` |
| `<>` | Not equal to | `unit_price <> 40` |
| `>` | Greater than | `unit_price > 40` |
| `<` | Less than | `unit_price < 40` |
| `>=` | Greater than or equal to | `unit_price >= 40` |
| `<=` | Less than or equal to | `unit_price <= 40` |

Look at the prices of the first six products in Chalkline Store:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

Suppose we want the products **with IDs 1 to 6** and a price **greater than 40**:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND unit_price > 40;
```

The result within these six products:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |

Product 3 costs exactly 40, so it is not picked. With the condition `unit_price >= 40`, it would appear too. Telling `>` apart from `>=` keeps you from missing values that sit right on the boundary.

## 3. AND — Every condition must hold

In the example above we used `AND` to combine several conditions. Each product kept must meet **all** of them: an ID no less than 1, an ID no more than 6, and a price greater than 40.

Let's change the request: among the first six products, find those priced **from 30 up to, but not including, 50**.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND unit_price >= 30
  AND unit_price < 50;
```

The result:

| product_id | unit_price |
| ---: | ---: |
| 2 | 30.00 |
| 3 | 40.00 |

The price 30 is picked because the condition uses `>= 30`; the price 50 is not, because the condition uses `< 50`.

## 4. OR — One condition is enough

Now find the products in that group priced **below 20, or at 50 and above**:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND (unit_price < 20 OR unit_price >= 50);
```

The result:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 5 | 10.00 |

`OR` lets a row be picked when **at least one condition is true**. Product 5 costs less than 20; products 1 and 4 cost 50 or more.

## 5. Parentheses keep a condition from being misread

Read this condition:

```sql
WHERE customer_id = 1
   OR customer_id = 2
  AND order_id > 10
```

In SQL, `AND` binds before `OR`. So the condition above is read as:

```sql
WHERE customer_id = 1
   OR (customer_id = 2 AND order_id > 10)
```

Every order of customer 1 matches, but an order of customer 2 must have an ID greater than 10.

If you want **orders with an ID greater than 10 from either customer**, write:

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE (customer_id = 1 OR customer_id = 2)
  AND order_id > 10;
```

The parentheses make `order_id > 10` apply to both customers. That is why SQL with correct syntax can still give a result you did not mean, if the conditions are put together the wrong way.

## 6. NOT — Negating a condition

`NOT` reverses a condition. For example:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE NOT (unit_price >= 40);
```

For prices that have a known value, this picks the products priced below 40. In a simple case like this, you could also write `unit_price < 40`.

We usually use `NOT` to say that a condition is **not met**, especially when the condition is more complex than a single comparison.

## 7. Finding NULL with IS NULL

In Lesson 03 we saw that the email of both `Alex Rivers` customers is NULL. Let's find the customers who have no email.

The easy mistake is to write:

```sql
WHERE email = NULL
```

That is not the right way. NULL is not an ordinary value to compare with `=`.

Use:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email IS NULL;
```

In Chalkline Store, the two rows with a NULL email are:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

To find the customers who **do have an email**, change it to `WHERE email IS NOT NULL`.

In the same way, this SQL finds the orders that have no registered customer ID:

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE customer_id IS NULL;
```

## 8. Is finding no rows an error?

Not necessarily. If you ask for a price no product has, PostgreSQL may return an empty result. That simply means no row matches the condition.

When a result is not what you expected, check that you used the right `>`, `>=`, `AND`, `OR` and parentheses. Do not only check that the SQL runs; check that it answers your question.

## Summary

`WHERE` picks rows by a condition. Use comparison operators to test values, `AND` when every condition must hold, `OR` when one is enough, `NOT` to negate, and parentheses to make the grouping clear. For NULL, use `IS NULL` or `IS NOT NULL`.

The next lesson shows how to **sort a result and take only as many rows as you need**.
