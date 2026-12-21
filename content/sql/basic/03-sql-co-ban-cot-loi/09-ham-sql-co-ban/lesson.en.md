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

In Chalkline Store, customer 3's name is stored with two spaces at each end. Those leading spaces would still matter in the pattern searches from Lesson 08.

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

By default, `TRIM(text)` removes the space character from **both ends**. It keeps the space between `ALEX` and `RIVERS`. A tab is a different character and stays in place with this default.

We can combine `TRIM` with `LOWER`:

```sql runnable
SELECT customer_id, name,
       TRIM(name) AS trimmed_name,
       LOWER(TRIM(name)) AS normalized_name
FROM customers
WHERE customer_id BETWEEN 1 AND 3
ORDER BY customer_id;
```

| customer_id | name | trimmed_name | normalized_name |
| ---: | --- | --- | --- |
| 1 | Alex Rivers | Alex Rivers | alex rivers |
| 2 | Alex Rivers | Alex Rivers | alex rivers |
| 3 | `  ALEX RIVERS  ` | ALEX RIVERS | alex rivers |

For customer 3, PostgreSQL first removes the four outer spaces to get `ALEX RIVERS`, then `LOWER` produces `alex rivers`. Each of the three customer IDs still has its own result row. A normalized name is useful for comparisons, and two separate customers can share it.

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

`LENGTH(text)` counts characters, including spaces and tabs. An empty string has length 0. A `NULL` input gives `NULL`. To check what `TRIM` removes by default, compare `A` padded with spaces and `A` padded with tabs. The second string in the SQL contains literal tab characters.

```sql runnable
SELECT LENGTH(TRIM(' A ')) AS spaces_trimmed_length,
       LENGTH(TRIM('	A	')) AS tabs_trimmed_length;
```

| spaces_trimmed_length | tabs_trimmed_length |
| ---: | ---: |
| 1 | 3 |

## 5. ROUND — Rounding numbers

The column `products.unit_price` uses `numeric`, PostgreSQL’s exact decimal type. The second argument in `ROUND(numeric, s)` sets the number of digits after the decimal point. Use 0 to round to a whole number. Omit the second argument and PostgreSQL also rounds to the nearest integer.

First, look at a few values to see the rule:

| Original value | Rounded to a whole number |
| ---: | ---: |
| 29.90 | 30 |
| 149.99 | 150 |
| 499.49 | 499 |

Try these values. With `numeric`, a value exactly halfway between two results rounds away from zero. Predict the results for `2.5` and `-2.5` before running the query.

```sql runnable
SELECT ROUND(29.90, 0) AS rounded_price,
       ROUND(2.5) AS positive_half,
       ROUND(-2.5) AS negative_half,
       ROUND(29.905, 2) AS rounded_to_cents;
```

| rounded_price | positive_half | negative_half | rounded_to_cents |
| ---: | ---: | ---: | ---: |
| 30 | 3 | -3 | 29.91 |

`2.5` and `-2.5` move to the integers with greater magnitude, `3` and `-3`. With two decimal places, `29.905` is halfway between `29.90` and `29.91`, so it rounds to `29.91`.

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

`COALESCE` checks its arguments from left to right and returns the first one with a value other than `NULL`. If every argument is `NULL`, the result is `NULL`, as in `COALESCE(NULL::text, NULL)`. An empty string is a value, so `COALESCE('', 'Guest')` returns the empty string.

Remember: `Not provided` is only text shown in the result. PostgreSQL **does not write** that string into the customer's email column.

## 7. Combining functions when you need to

You can use several functions in one statement, and even nest them, as in `LOWER(TRIM(name))`. What matters is understanding each step: first remove the spaces, then turn the text into lower case.

Start with simple functions. Once the result is right, combine them to handle more complex requests.

For an imported name, decide whether a string that contains only spaces should count as missing. `TRIM` turns it into an empty string. `NULLIF(value, '')` then returns `NULL` when `value` is empty and returns `value` otherwise. We can apply that check before supplying a display name.


### Keep a trace of the input and the cleaned value

The hypothetical import has one name padded with spaces, one string made entirely of spaces and one missing cell. The last two will both get the label `Guest`. Show the lengths before and after `TRIM` and the value after `NULLIF` to trace how each one gets there. The `VALUES` clause supplies three test records, one per import row.

```sql runnable
SELECT input_id,
       LENGTH(raw_name) AS input_length,
       LENGTH(TRIM(raw_name)) AS clean_length,
       NULLIF(TRIM(raw_name), '') AS name_before_label,
       COALESCE(LOWER(NULLIF(TRIM(raw_name), '')), 'Guest') AS display_name
FROM (VALUES
    (1, '  ALEX RIVERS  '),
    (2, '   '),
    (3, CAST(NULL AS text))
) AS imported(input_id, raw_name)
ORDER BY input_id;
```

| input_id | input_length | clean_length | name_before_label | display_name |
| ---: | ---: | ---: | --- | --- |
| 1 | 15 | 11 | ALEX RIVERS | alex rivers |
| 2 | 3 | 0 | NULL | Guest |
| 3 | NULL | NULL | NULL | Guest |

In row 2, trimming leaves an empty string of length 0. `NULLIF` turns that string into `NULL`. In row 3, the input is missing, so both lengths and `name_before_label` are already `NULL`. Both rows reach `COALESCE` with a missing name and receive `Guest`. To count how many rows supplied a name after cleaning, count the values in `name_before_label`. Counting `display_name` would include the two labels as well. The next lesson shows how to count present values.

## Summary

`LOWER` and `UPPER` change case; `TRIM` removes spaces at both ends; `LENGTH` counts characters; `ROUND` rounds numbers; `COALESCE` gives a replacement value for NULL. These functions transform **the values returned by SELECT**; they do not change the source data.

The next lesson introduces the functions that **calculate across many rows at once**.
