---
schema_version: 1
title: CAST and converting data types
description: 'Lesson 15: CAST, decimal types, the :: syntax and conversion errors.'
---

# Lesson 15. CAST and converting data types

In earlier lessons we saw that data comes as numbers, text and dates or times. But what happens when a value is written as text while a calculation needs a number? **Converting the data type** lets us represent a value in another type, when the value is valid for it.

## 1. A value is not its type

`101` is an integer. `'101'` is a text string that looks like a number. To add to it after turning the text into an integer, use `CAST`:

```sql runnable
SELECT CAST('101' AS INT) + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

The general syntax is `CAST(expression AS data_type)`. PostgreSQL treats `'101'` as an integer and adds 1. It does not fix strings that contain invalid characters.

## 2. Converting to numbers, text and dates

```sql runnable
SELECT
    CAST('25' AS INT) AS quantity,
    CAST('75.50' AS DECIMAL(12,2)) AS amount,
    CAST('2024-02-29' AS DATE) AS sample_date;
```

| quantity | amount | sample_date |
|---:|---:|---|
| 25 | 75.50 | 2024-02-29 |

`INT` holds whole numbers; `DECIMAL(12,2)` represents a decimal number with two digits after the point; `DATE` represents a valid date. 29 February 2024 is valid because 2024 is a leap year. The string `'2024-02-30'`, on the other hand, cannot become a DATE because that day does not exist.

## 3. PostgreSQL's :: syntax

PostgreSQL also has a shorter way to write it:

```sql runnable
SELECT '101'::INT + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

`CAST('101' AS INT)` and `'101'::INT` do the same thing. `CAST` is the standard syntax; `::` is very common in PostgreSQL.

## 4. Keeping the fraction in a division

Consider the stock of three products:

| product_id | stock_quantity |
|---:|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

Dividing two integers, `101 / 2`, PostgreSQL returns 50 and drops the fraction. To keep the decimal part, convert the quantity to DECIMAL before dividing:

```sql runnable
SELECT
    product_id,
    stock_quantity,
    ROUND(stock_quantity::DECIMAL / 2, 1) AS half_stock
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | stock_quantity | half_stock |
|---:|---:|---:|
| 1 | 101 | 50.5 |
| 2 | 102 | 51.0 |
| 3 | 103 | 51.5 |

CAST does not only change how a value is shown: it can change **the result of a calculation** when the types taking part differ.

## 5. Turning numbers into text

```sql runnable
SELECT
    product_id,
    unit_price,
    CAST(unit_price AS TEXT) AS price_text
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | price_text |
|---:|---:|---|
| 1 | 75.00 | 75.00 |
| 2 | 30.00 | 30.00 |
| 3 | 40.00 | 40.00 |

The two columns may look the same, but `unit_price` is a number to calculate with, while `price_text` is text. An expression in SELECT does not change the type stored in the table.

## 6. Conversion errors and NULL

These expressions are **not valid**; do not run them as if they were correct practice:

```sql
SELECT CAST('hello' AS INT);
SELECT CAST('2024-02-30' AS DATE);
```

PostgreSQL cannot turn `'hello'` into an integer, or a day that does not exist into a valid date. CAST does not fix bad data. And when the input is NULL, the converted result is still NULL:

```sql runnable
SELECT CAST(NULL AS INT) AS missing_number;
```

| missing_number |
|---|
| NULL |

## 7. Choosing the right tool

CAST converts types; ROUND rounds numbers; output formatting is about presentation. Do not assume CAST to INT is a way to round money. Turning a moment into a DATE can drop the time part, so check which information must be kept.

## Summary

`CAST(expression AS type)` and `expression::type` convert a value to a suitable type. Check what the input contains, and watch out for integer division. In Lesson 16 we will use CASE WHEN to create values by condition.
