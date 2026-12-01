---
schema_version: 1
title: Arithmetic expressions in SELECT
description: 'Lesson 12: Calculating with columns using arithmetic operators, and naming the result.'
---

# Lesson 12. Arithmetic expressions in SELECT

The store needs the list-price value of the units in stock for each product. In Lesson 11, `GROUP BY` gave us one result per group. Here, each input and output row represents one product. We will multiply the price of one unit by the quantity in stock on each row.

## 1. A new column worked out from existing data

Look at three products in Chalkline Store:

| product_id | name | unit_price |
|---|---|---:|
| 1 | Product 1 | 75.00 |
| 2 | Product 2 | 30.00 |
| 3 | Product 3 | 40.00 |

`unit_price` is the list price of one unit, in USD. To see the price **doubled**, write:

```sql runnable
SELECT
    product_id,
    unit_price,
    unit_price * 2 AS double_price
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | double_price |
|---|---:|---:|
| 1 | 75.00 | 150.00 |
| 2 | 30.00 | 60.00 |
| 3 | 40.00 | 80.00 |

`unit_price * 2` is an **expression**, a calculation that produces a value. PostgreSQL takes the price on each row and multiplies it by 2. `AS double_price` gives the result column a name, called an alias. Leave out `AS double_price` and read product 1 to see the name PostgreSQL chooses for this expression.

```sql runnable
SELECT unit_price * 2
FROM products
WHERE product_id = 1;
```

| ?column? |
|---:|
| 150.00 |

PostgreSQL labels this column `?column?` and the value is still 150.00. An alias helps the reader tell what the column means from the result.

## 2. Arithmetic operators

PostgreSQL supports the familiar operations:

| Operator | Operation | Example |
|---|---|---|
| `+` | Add | `unit_price + 10` |
| `-` | Subtract | `stock_quantity - 5` |
| `*` | Multiply | `unit_price * 2` |
| `/` | Divide | `unit_price / 2` |
| `%` | Remainder | `stock_quantity % 2` |

### Adding and subtracting

Suppose the shop wants to try a price 10 USD higher:

```sql runnable
SELECT
    product_id,
    unit_price,
    unit_price + 10 AS increased_price
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | increased_price |
|---|---:|---:|
| 1 | 75.00 | 85.00 |
| 2 | 30.00 | 40.00 |
| 3 | 40.00 | 50.00 |

Subtraction works the same way. The `products` table has a `stock_quantity` column with the units in stock:

| product_id | stock_quantity |
|---|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

Supposing each product has just sold 10 units, we work out the stock left:

```sql runnable
SELECT
    product_id,
    stock_quantity,
    stock_quantity - 10 AS remaining_stock
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | remaining_stock |
|---|---:|---:|
| 1 | 101 | 91 |
| 2 | 102 | 92 |
| 3 | 103 | 93 |

This is a calculation to look at, not a stock movement.

### Multiplying two columns

A manager wants to estimate the list-price value of the stock. For Product 1, the price is 75 USD and there are 101 units, so the value is `75 × 101 = 7575` USD.

```sql runnable
SELECT
    product_id,
    unit_price,
    stock_quantity,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
|---|---:|---:|---:|
| 1 | 75.00 | 101 | 7575.00 |
| 2 | 30.00 | 102 | 3060.00 |
| 3 | 40.00 | 103 | 4120.00 |

`unit_price * stock_quantity` reads two columns from the same row. Multiplying USD per unit by the number of units gives the list-price value in USD. Keep product 1’s price of 75.00 and try two hypothetical quantities. In the first case, a count confirmed there is no stock. In the second, the quantity is unknown. `NULL::integer` represents a missing value of type integer.

```sql runnable
SELECT
    unit_price * 0 AS zero_stock_value,
    unit_price * NULL::integer AS unknown_stock_value
FROM products
WHERE product_id = 1;
```

| zero_stock_value | unknown_stock_value |
|---:|---:|
| 0.00 | NULL |

With zero units, the inventory value is 0.00 USD. With a `NULL` quantity, the multiplication returns `NULL` because the quantity is unknown.

## 3. Division, and how SQL treats integers

Suppose we split a product's price into three equal parts:

```sql runnable
SELECT
    product_id,
    unit_price,
    ROUND(unit_price / 3, 2) AS price_per_part
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | price_per_part |
|---|---:|---:|
| 1 | 75.00 | 25.00 |
| 2 | 30.00 | 10.00 |
| 3 | 40.00 | 13.33 |

`/` divides. `ROUND(..., 2)` rounds to two decimal places; you met this function in Lesson 09.

Try dividing with a positive integer, a negative integer, and a decimal value.

```sql runnable
SELECT
    5 / 2 AS integer_result,
    -5 / 2 AS negative_integer_result,
    5.0 / 2 AS decimal_result;
```

| integer_result | negative_integer_result | decimal_result |
|---:|---:|---:|
| 2 | -2 | 2.5 |

When both operands are integers, PostgreSQL drops the fractional part by truncating toward zero. That gives `-2` for `-5 / 2`. In `5.0 / 2`, the operand `5.0` is `numeric`, so the result keeps its fractional part.

A zero denominator raises an error. If your reporting rules treat a ratio with a zero denominator as undefined, use `5.0 / NULLIF(0, 0)`. The `NULLIF` function from Lesson 09 returns `NULL` when its arguments are equal, so this division also returns `NULL`.

## 4. The remainder with %

Suppose each box holds exactly two products. With 101 products, splitting them into pairs leaves one over.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    stock_quantity % 2 AS remaining_items
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | remaining_items |
|---|---:|---:|
| 1 | 101 | 1 |
| 2 | 102 | 0 |
| 3 | 103 | 1 |

`% 2` returns the remainder after dividing by 2. If it is 0, the quantity is even; if it is 1, the quantity is odd (for quantities that are not negative).

## 5. Order of operations and parentheses

Compare:

```sql runnable
SELECT
    2 + 3 * 4 AS result_a,
    (2 + 3) * 4 AS result_b;
```

| result_a | result_b |
|---:|---:|
| 14 | 20 |

In `2 + 3 * 4`, the multiplication happens first, so the result is `14`. In `(2 + 3) * 4`, the addition in parentheses comes first, giving `20`.

Suppose you need the price after a 10% discount:

```sql runnable
SELECT
    product_id,
    unit_price,
    ROUND(unit_price * (1 - 0.10), 2) AS discounted_price
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | discounted_price |
|---|---:|---:|
| 1 | 75.00 | 67.50 |
| 2 | 30.00 | 27.00 |
| 3 | 40.00 | 36.00 |

PostgreSQL calculates `1 - 0.10` in parentheses first, giving `0.90`, or 90% of the original price. For product 1, `75.00 × 0.90 = 67.50` USD. Writing `unit_price - 0.10` would apply a fixed discount of 0.10 USD.

## 6. A calculation in SELECT does not change the source data

The `discounted_price` column appears in the result of the last query. Read `unit_price` again for product 1 to check the stored price.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id = 1;
```

| product_id | unit_price |
|---:|---:|
| 1 | 75.00 |

## Summary

- You can put addition, subtraction, multiplication, division and remainders right in `SELECT`.
- An expression can combine columns and fixed values; `AS` names the result column.
- Watch out for integer division, and use parentheses when an expression has several operations.
