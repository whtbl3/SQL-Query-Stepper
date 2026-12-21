---
schema_version: 1
title: Joining several tables and the grain of data
description: 'Lesson 03: Several JOINs, many-to-many relationships, and avoiding double-counted figures.'
---

# Lesson 03. Joining several tables — From orders to products

The manager wants to open an order and see the buyer and the name of each product purchased. An order can have several product lines. A registered buyer has a customer ID, while a guest order can have a NULL customer ID. We will follow each key and see what a row represents after each join.

## Four tables in the sales process

| Table | Join keys | Meaning |
|---|---|---|
| customers | customer_id | Customer records |
| orders | order_id, customer_id | Orders and who placed them |
| order_items | order_id, product_id | The product lines of each order |
| products | product_id | The product catalogue |

`order_items` is where orders meet products. One order can have many lines; one product can appear in many different orders. The N–N relationship between orders and products is represented through this linking table.

## JOIN across four tables

### Attach the customer name to each order

The LEFT JOIN lesson asked which rows need to survive. Orders 1 and 2 both have a registered customer. Read the customer ID on each order to look up a name. The primary key of `customers` allows at most one match per ID. Plain `JOIN` defaults to `INNER JOIN`, so it keeps only the matching pairs.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
| ---: | ---: | --- |
| 1 | 2 | Alex Rivers |
| 2 | 3 | `  ALEX RIVERS  ` |

The names are in place. We still have one row per order, and neither row tells us which items the customer bought.

### Expand each order into its item lines

Keep the customer join and match `order_items` on `order_id`. Order 1 matches two item rows. Order 2 also matches two, even though both rows refer to product 2. The pair `(order_id, line_number)` identifies each line.

```sql runnable
SELECT o.order_id, oi.line_number, oi.product_id, oi.line_total
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id, oi.line_number;
```

| order_id | line_number | product_id | line_total |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 100.00 |
| 1 | 2 | 2 | 50.00 |
| 2 | 1 | 2 | 50.00 |
| 2 | 2 | 2 | 50.00 |

Two order rows became four item rows. The product ID on each of the four rows tells us which name to look up.

### Read the product names while preserving the four rows

Use the product ID from each item line to look up its name. The products primary key allows at most one match per line. The required foreign key on `order_items.product_id` ensures that a matching product exists. Both lines of order 2 find Product 2 and remain separate items. Check that all four `(order_id, line_number)` pairs carry through from the previous table.

Without parentheses, the chain of JOINs groups from left to right in the SQL. The tables above follow that grouping so we can reason through the result (2 → 4 → 4 rows). PostgreSQL may execute joins in a different order when it can preserve the same result.

```sql runnable
SELECT
    o.order_id,
    c.name AS customer_name,
    oi.line_number,
    p.name AS product_name,
    oi.line_total
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN products AS p ON p.product_id = oi.product_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id, oi.line_number;
```

| order_id | customer_name | line_number | product_name | line_total |
|---:|---|---:|---|---:|
| 1 | Alex Rivers | 1 | Product 1 | 100.00 |
| 1 | Alex Rivers | 2 | Product 2 | 50.00 |
| 2 | `  ALEX RIVERS  ` | 1 | Product 2 | 50.00 |
| 2 | `  ALEX RIVERS  ` | 2 | Product 2 | 50.00 |

The first two results both come from order 1 and show Alex Rivers. Line 1 has Product 1, while line 2 has Product 2. Both rows carry the customer's name because both items belong to the same order. Once the join reaches order lines, the ID of an order can repeat. Check that level of detail before choosing what to count.

## COUNT(*) may no longer count orders

Read the order IDs in the four item rows for these two orders. They are 1, 1, 2, and 2.

```sql runnable
SELECT COUNT(*) AS item_rows,
       COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders AS o
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2);
```

| item_rows | distinct_orders |
|---:|---:|
| 4 | 2 |

`COUNT(*)` counts all four item rows. `COUNT(DISTINCT o.order_id)` counts the two distinct orders that appear after the join. An order with no item would already have been dropped by this `JOIN`. If you need every order, start the count from the order table. The same distinction matters when you sum an amount already calculated for the whole order.

## Avoid doubling the total

`orders.total` is the order's full value. After the item join, order 1's 150.00 appears on two lines and order 2's 100.00 also appears twice. Try adding that column as though every row still represented one order.

```sql runnable
SELECT SUM(o.total) AS wrong_total
FROM orders AS o
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2);
```

| wrong_total |
| ---: |
| 500.00 |

This adds 150, 150, 100, and 100. To total the two orders, read from the table that still has one row per order.

```sql runnable
SELECT SUM(total) AS order_total_sum
FROM orders
WHERE order_id IN (1, 2);
```

| order_total_sum |
|---:|
| 250.00 |

To add up the order lines instead, aggregate `order_items.line_total` at the right grain. Do not use DISTINCT to hide a wrong JOIN, since it can remove rows that are valid.

## An N–N relationship through product_vendors

A product can have several vendors, and a vendor can supply several products. The `product_vendors(product_id, vendor_id)` table holds the linked pairs.

```sql runnable
SELECT p.product_id, p.name AS product_name,
       v.vendor_id, v.name AS vendor_name
FROM products AS p
JOIN product_vendors AS pv ON pv.product_id = p.product_id
JOIN vendors AS v ON v.vendor_id = pv.vendor_id
WHERE p.product_id = 1
ORDER BY v.vendor_id;
```

| product_id | product_name | vendor_id | vendor_name |
|---:|---|---:|---|
| 1 | Product 1 | 1 | Alex Rivers |
| 1 | Product 1 | 2 | Alex Rivers |

The two vendors share a name but have different IDs. Join on `vendor_id`, **not on the name**. This is the direct bridge from the Relationships lesson in SQL Basic to JOINs in Intermediate.

## JOIN when two child tables meet at one order

### Reconcile line totals and collected payments

Use a self-contained example. Order 101 has two item lines worth 40 and 60. The customer makes three payments, 20, 30 and 50. The report needs one row for order 101 with an item total of 100 and a payment total of 100. Before writing `SUM`, take the line worth 40 and match it by order ID. It matches all three payments. The line worth 60 does too.

In the diagram, trace the line worth 40 to the three payments. Then use the table below the image to check whether the line worth 60 visits those same payments again.

![Two item rows form six pairs when joined to three payments for the same order.](/images/lessons/sql-join-fanout.svg)

| item_id | line_amount | payment_id | received |
| ---: | ---: | ---: | ---: |
| 1 | 40 | 1 | 20 |
| 1 | 40 | 2 | 30 |
| 1 | 40 | 3 | 50 |
| 2 | 60 | 1 | 20 |
| 2 | 60 | 2 | 30 |
| 2 | 60 | 3 | 50 |

The join expands two item rows and three payments into six rows, one per item–payment pair. This multiplication is called *fanout*. Each line amount appears three times and each payment appears twice. Run the sums over those six rows.

```sql runnable
WITH line_items(order_id, item_id, line_amount) AS (
    VALUES (101, 1, 40), (101, 2, 60)
), receipts(order_id, payment_id, received) AS (
    VALUES (101, 1, 20), (101, 2, 30), (101, 3, 50)
)
SELECT i.order_id, COUNT(*) AS pair_count,
       SUM(i.line_amount) AS goods_sum,
       SUM(p.received) AS payment_sum,
       SUM(DISTINCT i.line_amount) AS distinct_goods_sum
FROM line_items AS i
JOIN receipts AS p ON p.order_id = i.order_id
GROUP BY i.order_id;
```

| order_id | pair_count | goods_sum | payment_sum | distinct_goods_sum |
| ---: | ---: | ---: | ---: | ---: |
| 101 | 6 | 300 | 200 | 100 |

Change the second item from 60 to 40 in this query. The two item IDs still identify two separate lines, so the correct goods total is 80. `SUM(DISTINCT i.line_amount)` now returns 40 because it adds each different amount only once.

### Reduce each branch to one row per order

We need to sum each side before the join repeats the values. On the item side, add 40 and 60 for order 101. On the payment side, add 20, 30, and 50 for the same order. The sums read from separate inputs, so each row contributes once. Here are `item_totals` and `payment_totals`.

| order_id | goods_total |
| ---: | ---: |
| 101 | 100 |

| order_id | paid_total |
| ---: | ---: |
| 101 | 100 |

Each result now has one row for order 101, so their final join matches one pair. `WITH` names the two intermediate tables so the final query can read them. The CTE lesson covers how to build and inspect intermediate tables one at a time.

```sql runnable
WITH line_items(order_id, item_id, line_amount) AS (
    VALUES (101, 1, 40), (101, 2, 60)
), receipts(order_id, payment_id, received) AS (
    VALUES (101, 1, 20), (101, 2, 30), (101, 3, 50)
), item_totals AS (
    SELECT order_id, SUM(line_amount) AS goods_total
    FROM line_items
    GROUP BY order_id
), payment_totals AS (
    SELECT order_id, SUM(received) AS paid_total
    FROM receipts
    GROUP BY order_id
)
SELECT i.order_id, i.goods_total, p.paid_total AS matched_paid_total,
       COALESCE(p.paid_total, 0) AS paid_total
FROM item_totals AS i
LEFT JOIN payment_totals AS p ON p.order_id = i.order_id;
```

| order_id | goods_total | matched_paid_total | paid_total |
| ---: | ---: | ---: | ---: |
| 101 | 100 | 100 | 100 |

Try adding `WHERE received > 50` before `GROUP BY` in `payment_totals`. No payment passes, so that branch has no row for 101. The left join preserves the item total. If the report treats an absence of recorded payments as zero collected, `COALESCE` supplies 0. The raw joined amount shows where that 0 came from.

| order_id | goods_total | matched_paid_total | paid_total |
| ---: | ---: | ---: | ---: |
| 101 | 100 | NULL | 0 |

Use `orders` as the preserved side and left join both summary tables if the report also needs orders with no item lines.

## Summary

When joining several tables, identify the 1–N and N–N relationships and the grain of each row. The order total and the line totals are two different levels of data. Be clear about the level of the result before you COUNT or SUM.
