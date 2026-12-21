---
schema_version: 1
title: RIGHT JOIN and FULL OUTER JOIN
description: 'Lesson 04: Keeping the rows on the right or on both sides; telling unmatched rows apart.'
---

# Lesson 04. RIGHT JOIN and FULL OUTER JOIN

The manager wants the buyer's name beside every order, including orders placed by guests. The list also needs to show customers who have never ordered. Use the same Explorer sample from the INNER JOIN lesson to trace the unmatched rows on both sides.

## RIGHT JOIN and FULL OUTER JOIN on the Venn diagram

Put `customers` on the left (A) and `orders` on the right (B). The `ON` condition compares customer IDs. Alex has orders 101 and 102, and John has order 104. Maya has never placed an order, and order 103 has no customer ID.

![RIGHT JOIN retains order 103. FULL OUTER JOIN also retains Maya. The same three links are shown for both JOINs.](/images/lessons/sql-join-explorer.svg)

RIGHT keeps the three matching pairs and order 103. The unmatched order is on the right, so RIGHT creates exactly one row for it and fills the customer columns with `NULL`. FULL keeps both order 103 and Maya. Maya's order columns receive `NULL`, as in the LEFT JOIN lesson. The same three links give four rows under RIGHT and five under FULL.

## RIGHT JOIN

### Keep guest orders when orders is on the right

`RIGHT JOIN` is short for `RIGHT OUTER JOIN`. Try keeping orders 1 and 7 from Chalkline Store. As in the Explorer, `orders` is on the right.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM customers AS c
RIGHT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

Swap the tables and use `LEFT JOIN`. Keep the qualified `SELECT` columns, the join condition, and the filter.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM orders AS o
LEFT JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
| ---: | ---: | --- |
| 1 | 2 | Alex Rivers |
| 7 | NULL | NULL |

Both statements preserve `orders`. Order 1 finds its customer record. Order 7 keeps its ID and gets a `NULL` customer name because there is no matching customer.

## FULL OUTER JOIN

### Keep the unmatched rows on both sides

Return to the same Explorer rows. `FULL OUTER JOIN` keeps each pair that satisfies `ON`, and adds one row for each unmatched row on either side. You can omit `OUTER` and write `FULL JOIN`. Before running the query, work through the three groups. Alex and John form three pairs. Maya is unmatched on the left, and order 103 is unmatched on the right.

```sql runnable
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya'), (3, 'John')
), orders(order_id, customer_id) AS (
    VALUES (101, 1), (102, 1), (103, NULL), (104, 3)
)
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
FULL OUTER JOIN orders AS o
  ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;
```

| customer_id | name | order_id |
| ---: | --- | ---: |
| 1 | Alex | 101 |
| 1 | Alex | 102 |
| 2 | Maya | NULL |
| 3 | John | 104 |
| NULL | NULL | 103 |

Maya's row carries a real customer ID and a `NULL` order ID. Order 103 carries a real order ID and `NULL` in both customer columns.

**Try to predict the result.** Add `(105, 2)` to `orders` so Maya has a matching order. Run FULL again, then switch to RIGHT. Both give the same five rows. The Maya–105 pair replaces Maya's unmatched row, and order 103 is still kept because it is on the right.

## WHERE after an OUTER JOIN

### Use keys to tell the unmatched rows apart

Go back to the original sample, before adding order 105. Each real row has a key. In the FULL result, `c.customer_id IS NULL` identifies order 103 because the customer side was filled with `NULL`. `o.order_id IS NULL` identifies Maya because the order side was filled with `NULL`.

Add `WHERE o.order_id = 103` before `ORDER BY` in the FULL query. The row for order 103 passes because it still has its actual ID, even though its customer columns are `NULL`. Maya's order ID is `NULL`, so the comparison gives `UNKNOWN`, and `WHERE` keeps only `TRUE`. The only row left is `(NULL, NULL, 103)`.

### Find categories with no products attached directly

Use LEFT JOIN to keep all `categories`, then look for rows with no product key.

```sql runnable
SELECT c.category_id, c.name
FROM categories AS c
LEFT JOIN products AS p ON p.category_id = c.category_id
WHERE p.product_id IS NULL
ORDER BY c.category_id;
```

The query uses the category ID stored directly on each product. If a parent category appears in the result, its child categories may still have products.
