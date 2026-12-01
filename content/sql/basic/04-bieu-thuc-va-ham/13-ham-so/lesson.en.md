---
schema_version: 1
title: Numeric functions in SQL
description: 'Lesson 13: Rounding, absolute values and working out the number of boxes from data.'
---

# Lesson 13. Numeric functions in SQL — ROUND, ABS, CEIL and FLOOR

In Lesson 12, we calculated a new value on each product row. Now the warehouse needs to know how many boxes to prepare for each product. If the division gives about 8.42 boxes, it takes 9 boxes to hold everything and only 8 will be full. We will use different functions for those two questions, then find prices close to a reference price. In the reports that read `products`, each result row still represents one product.

## 1. ROUND — Rounding a result

Chalkline Store has these prices:

| product_id | unit_price |
|---|---:|
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |

Suppose each price is split into 12 equal parts. `ROUND` takes the value to round as its first argument and the number of decimal places to keep as its second.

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

`ROUND(unit_price / 12, 2)` divides first, then rounds to two decimal places. For product 3, the price is `numeric`, so `40.00 / 12` gives approximately `3.333…`. Rounding that result gives `3.33`.

For `numeric` values such as the prices in this lesson, omitting the second argument rounds to the nearest whole number, just as passing `0` does. When the value is exactly halfway between two results, PostgreSQL chooses the one farther from zero. Try a positive and a negative midpoint to see where each goes.

```sql runnable
SELECT
    ROUND(2.5) AS positive_midpoint,
    ROUND(-2.5) AS negative_midpoint;
```

| positive_midpoint | negative_midpoint |
|---:|---:|
| 3 | -3 |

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

Follow the stock of 101 for product 1. With `101 / 12.0`, `CEIL` receives about 8.42 and returns 9. With `101 / 12`, PostgreSQL divides two integers and returns 8 at the division step. `CEIL(8)` is still 8, which leaves room for only 96 items.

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

Eight full boxes hold `8 × 12 = 96` items. The five remaining items need a ninth box. To see what happens near an exact multiple, try a hypothetical box that holds six items and track the boxes needed and the full boxes.

| Items | Decimal division | Boxes needed (CEIL) | Full boxes (FLOOR) |
|---:|---:|---:|---:|
| 11 | 11 / 6.0 ≈ 1.83 | 2 | 1 |
| 12 | 12 / 6.0 = 2 | 2 | 2 |
| 13 | 13 / 6.0 ≈ 2.17 | 3 | 2 |

At exactly 12 items, both functions return 2. Adding the thirteenth item requires a third box. Rounding to the nearest whole number with `ROUND(13.0 / 6)` gives two boxes, with room for just 12 items.

## 4. Three ways of rounding, compared

| Value | ROUND to a whole number | CEIL | FLOOR |
|---:|---:|---:|---:|
| 6.25 | 6 | 7 | 6 |
| 6.75 | 7 | 7 | 6 |
| 2.50 | 3 | 3 | 2 |
| 7.00 | 7 | 7 | 7 |

For a negative input, place it between the two nearest integers. The value `-2.2` lies between `-3` and `-2`. `CEIL` chooses the upper end and `FLOOR` chooses the lower end.

```sql runnable
SELECT CEIL(-2.2) AS rounded_up, FLOOR(-2.2) AS rounded_down;
```

| rounded_up | rounded_down |
|---:|---:|
| -2 | -3 |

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

If you also need to tell whether a price is above or below the target, keep `unit_price - 50` so you can read the sign. To find **the three products priced closest to 50 USD** across the table, sort by distance in ascending order.

```sql runnable
SELECT
    product_id,
    unit_price,
    ABS(unit_price - 50) AS price_difference
FROM products
ORDER BY price_difference ASC, product_id ASC
LIMIT 3;
```

| product_id | unit_price | price_difference |
|---:|---:|---:|
| 4 | 50.00 | 0.00 |
| 9 | 50.00 | 0.00 |
| 14 | 50.00 | 0.00 |

After we remove `WHERE`, other products priced at 50.00, such as 19, 24, and 29, also have a distance of zero. The `ORDER BY` from Lesson 06 sorts by distance first, then uses `product_id ASC` to put tied rows in ascending ID order. `LIMIT 3` keeps the first three rows in that order. With the second sort key omitted, PostgreSQL can select a different three IDs among the rows at distance zero.

## 6. Choosing the function for the question

| What do you need? | The function |
|---|---|
| Show a price with two decimal places | `ROUND(value, 2)` |
| Prepare enough boxes to hold all the stock | `CEIL(quantity / capacity)` (decimal division) |
| Count the boxes that are full | `FLOOR(quantity / capacity)` (decimal division) |
| Find a price difference regardless of sign | `ABS(value - target)` |

The price examples use `numeric`. For the floating-point type `double precision`, the midpoint rule for `ROUND` can depend on the platform running PostgreSQL.

## Summary

- `ROUND` rounds to the number of digits you ask for.
- `CEIL` and `FLOOR` mean different things: enough units, or only full units.
- `ABS` measures a distance regardless of a minus or plus sign.
- Watch out for integer division before using a rounding function.
