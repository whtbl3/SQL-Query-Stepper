---
schema_version: 1
title: Numeric functions in SQL
description: 'Lesson 13: Rounding, absolute values and working out the number of boxes from data.'
---

# Lesson 13. Numeric functions in SQL — ROUND, ABS, CEIL and FLOOR

In Lesson 12 you learned to calculate in `SELECT`. But if a division gives `8.42` boxes, how many boxes do we prepare? If a product costs more or less than a reference price, how do we measure **the size of the difference** without caring whether it is negative or positive?

The functions `ROUND`, `CEIL`, `FLOOR` and `ABS` answer those questions.

## 1. ROUND — Rounding a result

Chalkline Store has these prices:

| product_id | unit_price |
|---|---:|
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |

Suppose each price is split into 12 equal parts:

```sql runnable
SELECT
    product_id,
    unit_price,
    ROUND(unit_price / 12, 2) AS price_per_part
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | price_per_part |
|---|---:|---:|
| 1 | 75.00 | 6.25 |
| 2 | 30.00 | 2.50 |
| 3 | 40.00 | 3.33 |

`ROUND(unit_price / 12, 2)` divides first, then rounds to two decimal places. For Product 3, `40 / 12` has a long fraction, so after rounding it becomes `3.33`.

To round to a whole number, change the second argument to `0`:

```sql
ROUND(unit_price / 12, 0)
```

## 2. CEIL — Rounding up to have enough boxes

A box holds **at most 12 products**. In stock there are:

| product_id | stock_quantity |
|---|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

101 products divided by 12 is about 8.42 boxes. You cannot prepare 8.42 boxes, so holding all the stock takes **9 boxes**.

`CEIL` returns the smallest whole number **greater than or equal to** its input.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    CEIL(stock_quantity / 12.0) AS boxes_needed
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | boxes_needed |
|---|---:|---:|
| 1 | 101 | 9 |
| 2 | 102 | 9 |
| 3 | 103 | 9 |

Why `12.0` and not `12`? Because `stock_quantity` is an integer. Using `12.0` makes the division keep its decimal part **before** `CEIL` rounds it. Writing `stock_quantity / 12` would do integer division, which may drop the fraction first and give a wrong result.

## 3. FLOOR — Counting full boxes

Still 101 products, but now a different question: how many **full boxes of 12** can we pack? Only 8 full boxes, since what is left is not enough for another one.

`FLOOR` returns the largest whole number **less than or equal to** its input.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    FLOOR(stock_quantity / 12.0) AS full_boxes
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | full_boxes |
|---|---:|---:|
| 1 | 101 | 8 |
| 2 | 102 | 8 |
| 3 | 103 | 8 |

From the same data, `CEIL` answers “how many boxes to hold everything”, and `FLOOR` answers “how many full boxes”.

## 4. Three ways of rounding, compared

| Value | ROUND to a whole number | CEIL | FLOOR |
|---:|---:|---:|---:|
| 6.25 | 6 | 7 | 6 |
| 6.75 | 7 | 7 | 6 |
| 2.50 | 3 | 3 | 2 |
| 7.00 | 7 | 7 | 7 |

`ROUND` rounds to the precision you ask for. `CEIL` picks the smallest whole number not below the original value; `FLOOR` picks the largest whole number not above it.

That still holds for negative numbers:

```sql runnable
SELECT CEIL(-2.2) AS rounded_up, FLOOR(-2.2) AS rounded_down;
```

| rounded_up | rounded_down |
|---:|---:|
| -2 | -3 |

`FLOOR(-2.2)` is `-3`, not `-2`. So `FLOOR` is not simply cutting off the decimal part.

## 5. ABS — Measuring a difference

Suppose the reference price is **50 USD**. Some products cost more than 50 USD and some less. If we only care **how many USD** apart they are, we use the absolute value.

| product_id | unit_price | unit_price - 50 |
|---|---:|---:|
| 1 | 75.00 | 25.00 |
| 2 | 30.00 | -20.00 |
| 3 | 40.00 | -10.00 |
| 4 | 50.00 | 0.00 |

`ABS` turns a negative number into its size without the minus sign, and leaves the size of a positive number as it is:

```sql runnable
SELECT
    product_id,
    unit_price,
    ABS(unit_price - 50) AS price_difference
FROM products
WHERE product_id IN (1, 2, 3, 4)
ORDER BY product_id;
```

| product_id | unit_price | price_difference |
|---|---:|---:|
| 1 | 75.00 | 25.00 |
| 2 | 30.00 | 20.00 |
| 3 | 40.00 | 10.00 |
| 4 | 50.00 | 0.00 |

To find **the three products priced closest to 50 USD**, sort by the difference ascending:

```sql runnable
SELECT
    product_id,
    unit_price,
    ABS(unit_price - 50) AS price_difference
FROM products
ORDER BY price_difference ASC, product_id ASC
LIMIT 3;
```

The SQL puts the products with the smallest difference first. You know `ORDER BY` and `LIMIT` from Lesson 06.

## 6. Choosing the function for the question

| What do you need? | The function |
|---|---|
| Show a price with two decimal places | `ROUND(value, 2)` |
| Prepare enough boxes to hold all the stock | `CEIL(quantity / capacity)` (decimal division) |
| Count the boxes that are full | `FLOOR(quantity / capacity)` (decimal division) |
| Find a price difference regardless of sign | `ABS(value - target)` |

## Summary

- `ROUND` rounds to the number of digits you ask for.
- `CEIL` and `FLOOR` mean different things: enough units, or only full units.
- `ABS` measures a distance regardless of a minus or plus sign.
- Watch out for integer division before using a rounding function.
