---
schema_version: 1
title: Basic SQL functions
description: 'Lesson 09: Basic SQL functions, with examples on Chalkline Store and PostgreSQL 16.'
---

# Basic SQL functions — Processing and transforming data

The SQL so far has mostly returned data exactly as it is stored in the table. But sometimes you want customer names in capitals, want to know how many characters a name has, or want to show `Not provided` when a customer has no email.

SQL has **functions** for requests like these. They take an input value and return a new one.

## 1. A function takes values and returns a result

Try a very short piece of SQL:

```sql runnable
SELECT UPPER('Alex Rivers') AS display_name;
```

| display_name |
| --- |
| ALEX RIVERS |

`UPPER` is a function that turns text into capitals. `'Alex Rivers'` is the value passed to the function, and `display_name` is the name of the result column.

Here we used a ready-made string, so there is no need for `FROM`. When you pass a table column to a function, PostgreSQL works out the result for each row.

## 2. LOWER and UPPER — Lower and upper case

The first two functions are easy to remember:

- `UPPER(text)`: turns text into upper case.
- `LOWER(text)`: turns text into lower case.

For example:

```sql runnable
SELECT customer_id, name, LOWER(name) AS lowercase_name
FROM customers
WHERE customer_id <= 2
ORDER BY customer_id;
```

The result:

| customer_id | name | lowercase_name |
| ---: | --- | --- |
| 1 | Alex Rivers | alex rivers |
| 2 | Alex Rivers | alex rivers |

The function only changes how the data appears in the result. In the `customers` table, the names are still stored as before.

You can also use functions in `WHERE`, for example `WHERE LOWER(name) = 'alex rivers'` to compare after turning the name into lower case.

## 3. TRIM — Removing extra spaces at both ends

In Chalkline Store, customer 3's name is stored with spaces at the start and the end:

| customer_id | name |
| ---: | --- |
| 3 | `  ALEX RIVERS  ` |

Shown as it is, the extra spaces can be hard to notice. Use `TRIM`:

```sql runnable
SELECT customer_id, TRIM(name) AS cleaned_name
FROM customers
WHERE customer_id = 3;
```

| customer_id | cleaned_name |
| ---: | --- |
| 3 | ALEX RIVERS |

`TRIM` removes spaces at the **start and end** of a string. It does not remove the normal space between `ALEX` and `RIVERS`.

We can combine `TRIM` with `LOWER`:

```sql runnable
SELECT customer_id, name,
       LOWER(TRIM(name)) AS normalized_name
FROM customers
WHERE customer_id BETWEEN 1 AND 3
ORDER BY customer_id;
```

| customer_id | name | normalized_name |
| ---: | --- | --- |
| 1 | Alex Rivers | alex rivers |
| 2 | Alex Rivers | alex rivers |
| 3 | `  ALEX RIVERS  ` | alex rivers |

PostgreSQL works out `TRIM(name)` first, then applies `LOWER(...)` to that result. So all three ways of writing the name become `alex rivers` in the `normalized_name` column.

This is a way of handling text so it can be compared or shown consistently; **it does not mean the three customer IDs are the same person**.

## 4. LENGTH — Counting characters

To know how many characters a customer's name has, use `LENGTH`:

```sql runnable
SELECT customer_id, name, LENGTH(name) AS name_length
FROM customers
WHERE customer_id IN (1, 4)
ORDER BY customer_id;
```

| customer_id | name | name_length |
| ---: | --- | ---: |
| 1 | Alex Rivers | 11 |
| 4 | Customer 4 | 10 |

`Alex Rivers` has 4 letters in `Alex`, one space and 6 letters in `Rivers`: 11 characters in all.

You can also find the names longer than 10 characters:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE LENGTH(name) > 10
ORDER BY customer_id;
```

`LENGTH` counts the characters of the text, not the bytes used to store it.

## 5. ROUND — Rounding numbers

Product prices are stored in `products.unit_price`. When you need to show a rounded price, you can use `ROUND`.

First, look at a few values to see the rule:

| Original value | Rounded to a whole number |
| ---: | ---: |
| 29.90 | 30 |
| 149.99 | 150 |
| 499.49 | 499 |

You can try it directly:

```sql runnable
SELECT ROUND(29.90, 0) AS rounded_price;
```

`ROUND(29.90, 0)` returns `30`. The `0` says we keep no digits after the decimal point.

Used on the products table:

```sql runnable
SELECT product_id, unit_price,
       ROUND(unit_price, 0) AS rounded_price
FROM products
ORDER BY product_id
LIMIT 5;
```

The function is applied to each product's price. Prices such as `75.00`, `30.00` or `40.00` are already whole numbers in value, so rounding does not change them.

Note that a rounded price is not necessarily equal to the original. When building money reports, know whether you are using the original or the rounded price, to avoid errors.

## 6. COALESCE — A replacement value for NULL

A few customers have not given an email:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Suppose the list on screen should read `Not provided` instead of a NULL email.

```sql runnable
SELECT customer_id, name,
       COALESCE(email, 'Not provided') AS display_email
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

The result:

| customer_id | name | display_email |
| ---: | --- | --- |
| 1 | Alex Rivers | Not provided |
| 2 | Alex Rivers | Not provided |
| 4 | Customer 4 | customer4@example.test |

`COALESCE` looks at the values it is given in turn and returns the first one that is **not NULL**. If there is an email, it keeps it; if the email is NULL, it takes the replacement string.

Remember: `Not provided` is only text shown in the result. PostgreSQL **does not write** that string into the customer's email column.

## 7. Combining functions when you need to

You can use several functions in one statement, and even nest them, as in `LOWER(TRIM(name))`. What matters is understanding each step: first remove the spaces, then turn the text into lower case.

Start with simple functions. Once the result is right, combine them to handle more complex requests.

## Summary

`LOWER` and `UPPER` change case; `TRIM` removes spaces at both ends; `LENGTH` counts characters; `ROUND` rounds numbers; `COALESCE` gives a replacement value for NULL. These functions transform **the values returned by SELECT**; they do not change the source data.

The next lesson introduces the functions that **calculate across many rows at once**.
