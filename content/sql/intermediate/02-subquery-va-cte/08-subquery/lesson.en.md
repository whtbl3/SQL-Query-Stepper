---
schema_version: 1
title: Subqueries — Independent and correlated
description: 'Lesson 08: Subqueries that return one value, one row of several columns, or a table; IN, EXISTS and NULL.'
---

# Lesson 08. Subqueries — A query inside a query

A manager wants to mark products priced above the store average. If the manager sets a fixed cutoff of 32, we can write `WHERE unit_price > 32`. But if 32 comes from today's prices, a change in those prices should change the cutoff too. Before filtering, we need a query that answers “What is the current average?”.

We will use five sample products so we can do the arithmetic by hand. Each SQL block supplies the same five rows with `VALUES`. The opening line, `WITH assortment(...) AS (...)`, gives that little table a name for the duration of the statement. The CTE lesson will explain this naming pattern.

| product_id | category_id | unit_price |
| ---: | ---: | ---: |
| 101 | 10 | 20 |
| 102 | 10 | 40 |
| 103 | 10 | 60 |
| 201 | 20 | 15 |
| 202 | 20 | 25 |

## Scalar Subquery

### Calculate a cutoff and use it to filter

Set aside the product list for a moment. The five prices sum to 160. Divide by 5 to get 32. This first statement produces **one row with one column**, holding 32. When you run it, the cell shows `32.0000000000000000`: `AVG` over an integer column returns type `numeric`, so PostgreSQL prints the decimal places. The value is still 32. The tables in this lesson write it compactly as 32, 40, 20.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT AVG(unit_price) AS store_avg
FROM assortment;
```

Now put `SELECT AVG(unit_price) FROM assortment` in parentheses, where we would otherwise have written 32. A `SELECT` inside another query is a *subquery*. The expression to the right of `>` must supply a single value to compare against. A subquery used in that position is a *scalar subquery*.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.unit_price
FROM assortment AS p
WHERE p.unit_price > (SELECT AVG(unit_price) FROM assortment)
ORDER BY p.product_id;
```

| product_id | unit_price |
| ---: | ---: |
| 102 | 40 |
| 103 | 60 |

Prices 20, 15, and 25 are all below 32. The inner query reads every price, while the outer `WHERE` decides which product rows appear. Add `p.product_id = 103` to the outer `WHERE` and the average is still 32. Putting the ID restriction **inside** the subquery changes the set of prices used by `AVG`.

### What happens when that position needs a single value

Replace `AVG(unit_price)` with `unit_price` and the expression in parentheses produces five rows. PostgreSQL raises the error `more than one row returned by a subquery used as an expression` because the right side of `>` expects a single value. A single value also means **exactly one column**. The subquery `SELECT unit_price, product_id FROM assortment LIMIT 1` returns only one row, but that row has two columns, so PostgreSQL raises `subquery must return only one column`. Replace it with `SELECT unit_price FROM assortment WHERE product_id = 999` and it returns zero rows. PostgreSQL uses `NULL` as the scalar value, so `WHERE unit_price > NULL` keeps none of the five products. There is a separate case to recognize. `SELECT AVG(...)` over an empty input still produces a row, with `NULL` in it.

We can also put a scalar subquery in the `SELECT` list to view a cutoff next to each price before filtering. The EXPLAIN lesson will use these same five products to measure how PostgreSQL calculates that cutoff. [PostgreSQL 16 — Scalar subqueries](https://www.postgresql.org/docs/16/sql-expressions.html#SQL-SYNTAX-SCALAR-SUBQUERIES)

## Correlated Subquery

### Give each product the average for its own category

Look at product 202 again. Its price of 25 is below the store average, so it was dropped. But the two products in category 20 cost 15 and 25. If the manager wants items above the average **within their own category**, the cutoff for 202 is 20, so it qualifies. Product 103 needs the three prices from category 10. Now the averaging query needs information available only from the outer row.

Call the product under review `p`. Call a product that might contribute to the average `s`. Both names refer to the same catalog, in two roles. Inside the subquery, `s.category_id = p.category_id` reads the category from the current `p` row and compares it with each candidate `s` row. For product 103, read it as `s.category_id = 10`. For 202, replace 10 with 20.

![Outer row 103 passes category 10 into AVG and gets 40. Outer row 202 passes category 20 and gets 20.](/images/lessons/sql-correlated-average.svg)

The two paths in the diagram show the same subquery receiving different category IDs. This table continues through all five products, including repeated category IDs. The current product contributes to its own category average because it also satisfies the category condition.

| Outer product | Category passed in | Rows contributing to AVG | Average | Price above average? |
| ---: | ---: | --- | ---: | --- |
| 101 | 10 | 101, 102, 103 | (20 + 40 + 60) / 3 = 40 | No |
| 102 | 10 | 101, 102, 103 | (20 + 40 + 60) / 3 = 40 | No, since 40 = 40 |
| 103 | 10 | 101, 102, 103 | (20 + 40 + 60) / 3 = 40 | Yes |
| 201 | 20 | 201, 202 | (15 + 25) / 2 = 20 | No |
| 202 | 20 | 201, 202 | (15 + 25) / 2 = 20 | Yes |

The inner query reads `p.category_id` from the query that surrounds it. This dependency is called *correlation*. To see it before applying any price filter, run the next query and watch `category_avg` change from 40 to 20 at category 20. As with `store_avg`, the column shows `40.0000000000000000` and `20.0000000000000000` when run; the table below writes them compactly.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.category_id, p.unit_price,
       (SELECT AVG(s.unit_price)
        FROM assortment AS s
        WHERE s.category_id = p.category_id) AS category_avg
FROM assortment AS p
ORDER BY p.product_id;
```

| product_id | category_id | unit_price | category_avg |
| ---: | ---: | ---: | ---: |
| 101 | 10 | 20 | 40 |
| 102 | 10 | 40 | 40 |
| 103 | 10 | 60 | 40 |
| 201 | 20 | 15 | 20 |
| 202 | 20 | 25 | 20 |

Products 103 and 202 have a `unit_price` above their `category_avg`. With 32 as the cutoff for every row, the two products were 102 and 103. Product 102 now drops out because its cutoff rose from 32 to 40, exactly its own price.

### Losing the outer reference and looking up a missing category

Try changing the right side of the condition from `p.category_id` to `s.category_id`. Each inner row now compares its category with itself. All five rows have a category, so every average becomes 32. The query still runs and answers the earlier store-wide question. Inspecting the average before filtering helps catch the mistake at product 202, where we expect 20 and see 32.

Add `(401, NULL, 70)` to `VALUES` to try a missing category. For product 401, the condition becomes `s.category_id = NULL`. Both known and missing category IDs produce unknown. No prices reach `AVG`, and `category_avg` for 401 is `NULL`. If the business wants uncategorized products to form a group, use `s.category_id IS NOT DISTINCT FROM p.category_id` so missing keys match each other. With one uncategorized product the group average is 70.

The five-row table traces the **meaning** of the query. To find out whether the database actually recalculates the average three times for category 10 or takes a different approach, we will measure the execution plan in the EXPLAIN lesson.

## Row subqueries — One row, several columns

We want the products with **the same category and the same price** as Product 1:

```sql
SELECT product_id, category_id, unit_price
FROM products
WHERE (category_id, unit_price) = (
    SELECT category_id, unit_price
    FROM products
    WHERE product_id = 1
)
ORDER BY product_id;
```

Run on its own, the part in parentheses returns one row with two columns, `(3, 75.00)`: the category and price of Product 1. The outer query compares each product's pair `(category_id, unit_price)` with this pair position by position: the first column with 3, the second with 75.00. This is a **row subquery**, not two separate scalar subqueries. A product passes only when both the category is 3 and the price is 75.00. In the sample data only Product 1 itself matches both, so the outer query returns:

| product_id | category_id | unit_price |
| ---: | ---: | ---: |
| 1 | 3 | 75.00 |

Keep the two results apart: `(3, 75.00)` is the pair the inner side supplies for the comparison, while the table above is the outer query's result, with the extra `product_id` column.

## Table subqueries — A result of many rows and columns

```sql runnable
SELECT status, order_count
FROM (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
) AS status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

Read it in the order PostgreSQL processes it. The subquery in `FROM` runs `GROUP BY status` first and builds a temporary table of five rows, one per status:

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |
| cancelled | 26 |
| draft | 1 |

Then the outer `WHERE order_count >= 30` checks each row of this temporary table. The groups with 27, 26 and 1 are below 30 and are removed, leaving two groups:

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

A subquery in FROM makes a **derived table**, which some database systems such as Oracle call an inline view. A table subquery can produce many rows and many columns; it need not be exactly one row.

Since PostgreSQL 16, the alias `AS status_counts` after a derived table is optional: drop it and the query above still runs and returns the same two rows. The example names it anyway for two reasons. When the derived table is joined with another table, the name lets you write `status_counts.order_count` explicitly. PostgreSQL 15 and earlier, and many other database systems, require the alias, so writing it keeps the query portable to them. [PostgreSQL 16 — SELECT](https://www.postgresql.org/docs/16/sql-select.html)

## IN — Using a list from a subquery

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
WHERE c.customer_id IN (
    SELECT customer_id FROM orders WHERE order_id BETWEEN 1 AND 3
)
ORDER BY c.customer_id;
```

| customer_id | name |
|---:|---|
| 2 | Alex Rivers |
| 3 | `  ALEX RIVERS  ` |
| 4 | Customer 4 |

The subquery makes the set of customer IDs 2, 3 and 4; IN keeps the customers whose ID is in that set. A subquery inside IN usually returns many rows, but each row needs only one column to compare with `c.customer_id`. The alias `c` names the customer in the outer query; this subquery never reads `c`, so it does not depend on the outer row.

## EXISTS and NOT EXISTS

### Find customers with at least one completed order

The result now needs one row per customer and only asks whether a completed order exists. Customer 1 has two completed orders, 101 and 102. Customer 2 only has draft 103. Customer 3 has no orders. Completed order 104 is a guest order with no customer ID. For each case, check the customer ID match and status = 'completed'.

| customer_id | Matching completed orders | EXISTS |
| ---: | --- | --- |
| 1 | 101, 102 | true |
| 2 | None | false |
| 3 | None | false |

Customer 2 placed an order. Substituting `c.customer_id` = 2 finds only a draft, which fails the status condition. Use `EXISTS` for customer 1 and `NOT EXISTS` for customers 2 and 3, who have no **completed** order. An inner join with the same conditions returns two rows for customer 1 because it returns two customer/order pairs.

Follow the left rows through two existence checks. Two matching order IDs make the condition true once for that customer.

![EXISTS keeps customer 1 once. NOT EXISTS keeps customers 2 and 3 once each.](/images/lessons/sql-existence-check.svg)

These are the semi-join and anti-join patterns. A semi-join retains a left row when a match exists. An anti-join retains it when the matching result is empty. Express them with `WHERE EXISTS` and `WHERE NOT EXISTS` in PostgreSQL. The guest order does not fill customer 2's matching result because its NULL key does not equal 2.

### Distinguish an empty result from a null value

The query puts three tests side by side. Read `not_in_paid` for customer 2 first. The completed orders supply 1, 1 and `NULL`. Customer 2 differs from 1, but comparison with `NULL` is unknown, so 2 `NOT IN` (...) is `NULL`. For `NOT EXISTS`, neither of the customer-1 rows nor the guest row matches customer 2. The matched set is empty and the result is true.

```sql runnable
WITH shoppers(customer_id) AS (VALUES (1), (2), (3)),
purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'),
           (103, 2, 'draft'), (104, NULL, 'completed')
)
SELECT c.customer_id,
       EXISTS (SELECT 1 FROM purchases AS o
               WHERE o.customer_id = c.customer_id
                 AND o.status = 'completed') AS has_completed,
       NOT EXISTS (SELECT 1 FROM purchases AS o
                   WHERE o.customer_id = c.customer_id
                     AND o.status = 'completed') AS no_completed,
       c.customer_id NOT IN (SELECT o.customer_id FROM purchases AS o
                             WHERE o.status = 'completed') AS not_in_paid
FROM shoppers AS c
ORDER BY c.customer_id;
```

| customer_id | has_completed | no_completed | not_in_paid |
| ---: | --- | --- | --- |
| 1 | true | false | false |
| 2 | false | true | NULL |
| 3 | false | true | NULL |

Another mistake is replacing `SELECT` 1 with `SELECT` `COUNT`(*) inside `EXISTS`. On an empty order set, `COUNT`(*) still returns **one row containing zero**. `EXISTS` sees that row and returns true. For counts, use `COUNT`(*) as a scalar subquery and read 2, 0, 0 for the three customers. For existence, let `EXISTS` inspect the matching orders themselves.

## ANY and ALL

### Evaluate the comparisons before combining them

Price 15 exceeds 10 and falls below 20. ANY needs one true comparison. ALL fails on one false comparison. For an empty input ANY is false because there is no true case, while ALL is true because there is no violating case. With {10, `NULL`}, ANY is true thanks to 10. ALL is null because 15 > `NULL` is unknown.

| Price set | 15 > ANY | 15 > ALL |
| --- | --- | --- |
| 10, 20 | true | false |
| Empty | false | true |
| 10, NULL | true | NULL |

## Choose the subquery by what its result must supply

A price threshold needs one value. Selecting `unit_price` for one unique `product_id` (the primary key) yields one row when found and a scalar null when missing. Selecting it directly for category 10 instead returns three prices, 20, 40 and 60, which is an error in scalar context. For “average”, use `AVG`. For “latest price”, identify a time column and a tiebreaker before using LIMIT 1. To find whether a shopper has any matching orders, `EXISTS` needs the matching rows themselves.

[PostgreSQL 16 — Subquery expressions](https://www.postgresql.org/docs/16/functions-subquery.html)
