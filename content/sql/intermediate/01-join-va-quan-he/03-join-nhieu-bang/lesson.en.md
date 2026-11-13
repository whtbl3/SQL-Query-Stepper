---
schema_version: 1
title: Joining several tables and the grain of data
description: 'Lesson 03: Several JOINs, many-to-many relationships, and avoiding double-counted figures.'
---

# Lesson 03. Joining several tables — From orders to products

An order belongs to one customer but can hold many product lines. To see the customer's name together with the name of each product, we need to go through **several relationships**, not just one JOIN.

## 1. Four tables in the sales process

| Table | Join keys | Meaning |
|---|---|---|
| customers | customer_id | Customer records |
| orders | order_id, customer_id | Orders and who placed them |
| order_items | order_id, product_id | The product lines of each order |
| products | product_id | The product catalogue |

`order_items` is where orders meet products. One order can have many lines; one product can appear in many different orders. The N–N relationship between orders and products is represented through this linking table.

## 2. Joining one relationship at a time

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

Now each row stands for **one product line of an order**, no longer for an order. The `line_number` column gives the position within each order. For two orders, the result has four rows.

## 3. COUNT(*) may no longer count orders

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

COUNT(*) counts the line rows after the JOIN. COUNT(DISTINCT order_id) counts the different orders **present in the result**. To count every order, including orders with no lines yet, you need to choose the right source and the right kind of JOIN.

## 4. Avoid doubling the total

`orders.total` is the total value of an order. If you JOIN to two order lines and then `SUM(o.total)`, the same order can be counted twice. To add up the totals of the chosen orders, aggregate directly from `orders`:

```sql runnable
SELECT SUM(total) AS order_total_sum
FROM orders
WHERE order_id IN (1, 2);
```

| order_total_sum |
|---:|
| 250.00 |

To add up the order lines instead, aggregate `order_items.line_total` at the right grain. Do not use DISTINCT to hide a wrong JOIN, since it can remove rows that are valid.

## 5. An N–N relationship through product_vendors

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

## Summary

When joining several tables, identify the 1–N and N–N relationships and the grain of each row. The order total and the line totals are two different levels of data. Be clear about the level of the result before you COUNT or SUM.
