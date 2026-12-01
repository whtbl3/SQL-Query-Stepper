---
schema_version: 1
title: WHERE — Filtering rows by a condition
description: 'Lesson 05: WHERE — filtering rows by a condition, with examples on Chalkline Store and PostgreSQL 16.'
---

# WHERE — Filtering rows by a condition

The contact list from the previous lesson includes all three sample accounts. Now the support team needs the account IDs of customers named Alex Rivers. Each result row will show one customer ID. We still read the `customers` table, then use `WHERE` to check each name before `SELECT` picks out the ID.

## 1. WHERE picks the rows that meet a condition

Look at the customers table:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

`name = 'Alex Rivers'` is a **predicate**, a condition that gives `TRUE`, `FALSE`, or `UNKNOWN` for each row. As in Lesson 03, `WHERE` keeps only rows that give `TRUE`. Predict which two IDs will appear.

```sql runnable
SELECT customer_id
FROM customers
WHERE name = 'Alex Rivers';
```

Excerpt for the three sample accounts, shown by customer ID.

| customer_id |
| ---: |
| 1 |
| 2 |

Rows 1 and 2 each give `TRUE`. Row 4 gives `FALSE` because its name is `Customer 4`. `WHERE` reads the `name` column, while `SELECT` returns only `customer_id`. If you omit `WHERE`, the filter step keeps all three sample IDs `1, 2, 4`.

We use equality to find an exact name. When looking for products, we may need to compare prices with a cutoff.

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

Follow three prices around the boundary. The price 40 stops at the comparison and 50 reaches the result.

![Prices 30 and 40 stop at FALSE. Price 50 passes the greater-than test.](/images/lessons/sql-where-rows.svg)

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

If the sales team asks for products priced at 50 or more and in stock, combine the conditions as `unit_price >= 50 AND stock_quantity > 0`. Predict what happens for these three Chalkline Store products. The table shows IDs 3, 4, and 29.

| product_id | unit_price | stock_quantity | Passes both conditions? |
| ---: | ---: | ---: | --- |
| 3 | 40.00 | 103 | FALSE |
| 4 | 50.00 | 104 | TRUE |
| 29 | 50.00 | 0 | FALSE |

Only ID 4 meets both conditions. Change `>= 50` to `> 50` and even ID 4 drops out because its price is right at the cutoff.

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

Support needs orders from customer 1 or customer 2 whose order ID is greater than 10. Try reading this query on four sample orders from Chalkline Store. The comparison table below follows only order IDs 1, 8, 11, and 26.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE customer_id = 1
   OR customer_id = 2
  AND order_id > 10;
```

Without parentheses, PostgreSQL groups `NOT` (negation) most tightly, then `AND`, then `OR`. The condition is grouped as `customer_id = 1 OR (customer_id = 2 AND order_id > 10)`. The first branch is enough for order 8 to pass because its customer is 1. The order ID check is inside the branch for customer 2. This rule determines how the expressions are grouped. PostgreSQL may evaluate them in a different order.

Put both customer choices inside one pair of parentheses. Before reading the table, predict whether order 8 will pass this time.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE (customer_id = 1 OR customer_id = 2)
  AND order_id > 10;
```

| order_id | customer_id | `order_id > 10` | Default grouping | Parentheses around both customers |
| ---: | ---: | --- | --- | --- |
| 1 | 2 | FALSE | FALSE | FALSE |
| 8 | 1 | FALSE | TRUE | FALSE |
| 11 | 1 | TRUE | TRUE | TRUE |
| 26 | 2 | TRUE | TRUE | TRUE |

In the sample, the default grouping keeps orders `8, 11, 26`. With parentheses, the order ID check applies to both customers. Order 8 gives `TRUE AND FALSE` and drops out, leaving `11, 26`.

## 6. NOT — Negating a condition

`NOT` turns `TRUE` into `FALSE` and `FALSE` into `TRUE`. It leaves `UNKNOWN` as it is. Start with an example where the price is known.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE NOT (unit_price >= 40);
```

For prices that have a known value, this picks the products priced below 40. In a simple case like this, you could also write `unit_price < 40`.

Add guest order 7 to the trace. The order's `customer_id` cell contains `NULL`, so the comparison `customer_id = 1` gives `UNKNOWN`. Try negating that comparison.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE NOT (customer_id = 1);
```

Order 7 still drops out at `WHERE` because `NOT UNKNOWN` gives `UNKNOWN`. Return to the two ways of grouping the conditions above and follow that order through each. Both customer ID comparisons give `UNKNOWN`, and `7 > 10` gives `FALSE`.

| Grouping | Expression for order 7 | Result |
| --- | --- | --- |
| Default | `UNKNOWN OR (UNKNOWN AND FALSE)` → `UNKNOWN OR FALSE` | UNKNOWN |
| Parentheses around both customers | `(UNKNOWN OR UNKNOWN) AND FALSE` → `UNKNOWN AND FALSE` | FALSE |

`WHERE` drops order 7 in both cases. To find orders with missing customer IDs, test for missing values with `IS NULL`.

## 7. Finding NULL with IS NULL

In Lesson 03 we saw that the email of both `Alex Rivers` customers is NULL. Let's find the customers who have no email.

The easy mistake is to write:

```sql
WHERE email = NULL
```

Under PostgreSQL's default settings, this comparison gives `UNKNOWN` for every row. `WHERE` returns zero rows.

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

To find customers who **have an email**, change it to `WHERE email IS NOT NULL`. Of the three sample accounts, `IS NULL` keeps IDs `1, 2` and `IS NOT NULL` keeps ID `4`.

In the same way, this SQL finds the orders that have no registered customer ID:

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE customer_id IS NULL;
```

The result includes guest order 7.

## 8. Is finding no rows an error?

Not necessarily. If you ask for a price no product has, PostgreSQL may return an empty result. That simply means no row matches the condition.

When a result is not what you expected, check that you used the right `>`, `>=`, `AND`, `OR` and parentheses. Do not only check that the SQL runs; check that it answers your question.

## Summary

`WHERE` picks rows by a condition. Use comparison operators to test values, `AND` when every condition must hold, `OR` when one is enough, `NOT` to negate, and parentheses to make the grouping clear. For NULL, use `IS NULL` or `IS NOT NULL`.

The next lesson shows how to **sort a result and take only as many rows as you need**.
