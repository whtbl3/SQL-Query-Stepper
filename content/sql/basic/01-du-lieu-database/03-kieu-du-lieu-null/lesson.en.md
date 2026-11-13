---
schema_version: 1
title: Data types and NULL
description: 'Lesson 03: Data types and NULL, with examples on Chalkline Store and PostgreSQL 16.'
---

# Data types and NULL

In a shop, the customer's name, the product's price and the order date all matter. But they are not alike: a name is text, a price is a number, and an order date is a point in time. A database has to tell these kinds of information apart to store and handle them correctly.

Look at Chalkline Store's `customers` table:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Here `customer_id` is the customer's ID, `name` the name and `email` the email address. They sit in the same table, yet each column is used differently. That is exactly why we need **data types**.

## 1. A data type tells PostgreSQL how to handle a value

When a column is created, the database designer chooses a suitable data type. PostgreSQL relies on it to know what values the column may hold and what can be done with them.

For example, the numbers `10` and `20` add up to `30`. But joining the text strings `'10'` and `'20'` gives `'1020'`. They look alike, yet they are handled in entirely different ways.

One thing to remember: a customer ID may be stored as an integer, but it is not a number to add or subtract. IDs `1` and `2` only tell two customers apart. **The data type says how a value is stored; what the value means depends on what the column is for.**

## 2. Integers and decimals

**Integers** are numbers with no fractional part. In PostgreSQL, `SMALLINT`, `INTEGER` and `BIGINT` all store integers, with different ranges. They suit product quantities, some kinds of identifiers and other counts.

**Decimals** are needed when a value has a fractional part. In Chalkline Store, a product's list price is in `products.unit_price`:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |

The `unit_price` column uses the type `NUMERIC(12,2)`. `12` is the maximum total number of digits, and `2` the number of digits allowed after the decimal point. It is a good type for prices, because PostgreSQL computes with exact decimals.

PostgreSQL also has `REAL` and `DOUBLE PRECISION` for floating-point numbers. These store approximate values, so they should not be the default choice over `NUMERIC` for money calculations that need precision.

## 3. Text: TEXT and VARCHAR

People's names, emails and product names are text. PostgreSQL usually stores them as `TEXT` or `VARCHAR(n)`.

`TEXT` allows strings of any length. `VARCHAR(n)` also stores strings but limits them to at most `n` characters. Which one to choose depends on the column's rules; a length limit is not automatically better.

For example, `customer4@example.test` contains letters and digits but is still text: we never add an email address up arithmetically.

## 4. Dates, times and true/false values

Chalkline Store needs to record the day a customer joined and the moment an order was placed. These two differ in how much detail they carry.

| Type | Example | When to use it |
| --- | --- | --- |
| `DATE` | `2026-11-11` | Only the day is needed, not the time |
| `TIMESTAMP` | `2026-11-11 09:30:00` | Day and time are needed, without a time zone |
| `TIMESTAMPTZ` | `2026-11-11 09:30:00+07` | A moment must be recorded with its time zone |
| `BOOLEAN` | `TRUE` | The information means true or false |

In our database, `customers.joined_on` is a `DATE`, while `orders.ordered_at` is a `TIMESTAMPTZ`. That way, the join date and the order time are each stored for their purpose.

`BOOLEAN` is often used for states with only two possibilities, such as active or inactive. If an order has several states, such as processing, delivered and cancelled, a single true/false value is not enough to describe it.

## 5. What is NULL?

Back to the customers table:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | **NULL** |
| 2 | Alex Rivers | **NULL** |
| 4 | Customer 4 | customer4@example.test |

The first two customers have no email recorded in the `email` column. PostgreSQL uses **NULL** to represent the absence of a known value at that spot.

NULL is easily confused with other values:

| Value | Meaning |
| --- | --- |
| `0` | There is a numeric value, and it is zero |
| `''` | There is a text string, but it is empty |
| `FALSE` | The logical value false |
| `NULL` | There is no known value |

For example, a product priced `0` might be a free product. If the price is NULL, we have no price value to use yet. The two cases are not the same.

Not every column allows NULL. A `NOT NULL` constraint requires the column to have a value. A primary key cannot be NULL either, since every record needs an identifier to be recognized. In Chalkline Store, `orders.customer_id` can be NULL when the order is not tied to a registered customer account.

## 6. Why is NULL not compared with an equals sign?

Imagine you do not know the emails of two customers. Can you conclude they have the same email? No, because you have no data to compare.

SQL works the same way. The comparison `NULL = NULL` does not return `TRUE`; its result is **unknown (UNKNOWN)**. So to check whether a column is NULL, we use `IS NULL`. To check that it has a value, we use `IS NOT NULL`.

You do not need to write statements with these two expressions yet. We will practise them when we study `WHERE` in Lesson 05.

## 7. Data types and validity rules are two different things

The `NUMERIC` type stores a price as a number, but it does not forbid negative numbers on its own. If the shop does not allow negative prices, the database needs an extra constraint such as `CHECK`. Chalkline Store has a rule that forbids a negative `products.unit_price`.

Likewise, a text column can hold a string that is not a valid email if there is no suitable rule to check it. When you read a table's structure, tell apart **the data type**, **whether a value may be missing** and **which rules the value must follow**.

## Summary

Columns in a database have data types because each kind of information needs its own handling. Integers, decimals, text, dates and times, and true/false values serve different purposes. NULL represents information that has no known value, and is neither zero nor an empty string.

The next lesson takes us from reading a table's structure to **retrieving data ourselves with SELECT and FROM**.

## References
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, Chapter 2 (*Creating and Populating a Database*): data types and table structure.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019, the sections on data types and NULL.
- [PostgreSQL 16 — Numeric Types](https://www.postgresql.org/docs/16/datatype-numeric.html).
- [PostgreSQL 16 — Date/Time Types](https://www.postgresql.org/docs/16/datatype-datetime.html) and [Comparison Functions and Operators](https://www.postgresql.org/docs/16/functions-comparison.html).
