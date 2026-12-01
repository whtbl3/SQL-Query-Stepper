---
schema_version: 1
title: CAST and converting data types
description: 'Lesson 15: CAST, decimal types, the :: syntax and conversion errors.'
---

# Lesson 15. CAST and converting data types

A warehouse import sends the quantity 101 as text. To calculate with that quantity, we need to convert it to a numeric type. Then we will halve the stock on three rows in `products`. Each row still represents one product and will show the results of converting at two different points in the division.

## 1. How a value gets its type

`101` is an integer. `'101'` is a value written directly in quotes, called a literal. PostgreSQL initially gives this literal the type `unknown`, then resolves its type from context. Use `CAST` to specify an integer before adding.

```sql runnable
SELECT CAST('101' AS INT) + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

In `CAST(expression AS data_type)`, `data_type` is the target type. Here PostgreSQL reads `'101'` as integer 101 and adds 1. To see the conversion from an input already typed as text, use `CAST('101'::text AS INT) + 1`. Both expressions give 102. We will return to the `::` syntax below.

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

`INT` holds whole numbers. `DATE` represents a valid date, such as February 29, 2024 from the dates lesson. In PostgreSQL, `DECIMAL` and `numeric` are two names for the same exact decimal type. In `numeric(12,2)`, 12 is the maximum total number of digits (precision) and 2 is the number of decimal places (scale). That leaves room for at most 10 digits before the decimal point. PostgreSQL rounds to the scale, then raises an error if the digits before the point exceed the limit.

```sql runnable
SELECT
    75.505::numeric AS unrestricted_amount,
    75.505::numeric(12,2) AS two_decimal_places,
    75.505::numeric(12) AS zero_decimal_places;
```

| unrestricted_amount | two_decimal_places | zero_decimal_places |
|---:|---:|---:|
| 75.505 | 75.51 | 76 |

With both parameters omitted, `numeric` keeps `75.505` without imposing a scale. Setting the scale to 2 rounds `75.505` to `75.51`. With only a precision, as in `numeric(12)`, the scale defaults to 0, so the result is `76`.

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

In Lesson 12, you saw that dividing two integers truncates the fraction toward zero. For product 1, track what type the division receives when you put `::numeric` after or before `/`.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    (stock_quantity / 2)::numeric AS cast_after,
    stock_quantity::numeric / 2 AS cast_before
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | stock_quantity | cast_after | cast_before |
|---:|---:|---:|---:|
| 1 | 101 | 50 | 50.5 |
| 2 | 102 | 51 | 51 |
| 3 | 103 | 51 | 51.5 |

In `cast_after`, PostgreSQL evaluates `101 / 2` to 50 and converts that 50 to `numeric`. In `cast_before`, PostgreSQL converts 101 to `numeric` first, so the division keeps the fraction and gives 50.5. Product 2’s stock divides evenly by two, so both columns give 51.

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

Both cells for product 1 display `75.00`. The `unit_price` cell holds a `numeric` value you can use in arithmetic. The `price_text` cell holds a `text` value in the result. The table still stores `unit_price` as a number.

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

Use `CAST` when a calculation needs another type, such as converting `'12.50'::text` to `numeric` to add amounts. Use `ROUND` when you need to round a numeric value to a chosen number of digits.

For the warehouse code `'0012'`, converting to `integer` gives 12 and loses the two leading zeros. If the warehouse uses four-character codes, keep the value as text. Converting `'-5'` to an integer succeeds too. Whether negative stock is allowed is a separate business rule.

When converting a `TIMESTAMPTZ` directly with `::date`, PostgreSQL gets the date in the session’s time zone. For hypothetical order 101 from Lesson 14, the direct cast in a UTC session gives February 28, 2026. Use `AT TIME ZONE 'Asia/Ho_Chi_Minh'` to get the store’s local time before casting, and the date becomes March 1, 2026.

## Summary

`CAST(expression AS type)` and `expression::type` convert a value to a suitable type. Check what the input contains, and watch out for integer division. In Lesson 16 we will use CASE WHEN to create values by condition.
