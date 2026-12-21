---
schema_version: 1
title: "Design a store schema"
description: "Choose keys for customers, orders, and items, then verify the item counts."
---

# Design a store schema

One customer places an order with two item lines. Design tables so changing the customer's name touches one row and different orders can reuse line numbers. Before reading the solution, choose each table's key.

## PRIMARY KEY and FOREIGN KEY

### Allow several line items on an order

Create the parent tables first so each child has a target to reference. Order 101 points to customer 1. Its items are identified by the pair of order ID and line number. Run the example in a scratch PostgreSQL session.

```sql
CREATE TEMP TABLE lab_customers (customer_id integer PRIMARY KEY, name text NOT NULL);
CREATE TEMP TABLE lab_orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES lab_customers(customer_id)
);
CREATE TEMP TABLE lab_items (
    order_id integer REFERENCES lab_orders(order_id),
    line_no integer,
    quantity integer NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, line_no)
);
INSERT INTO lab_customers VALUES (1, 'Alex');
INSERT INTO lab_orders VALUES (101, 1);
INSERT INTO lab_items VALUES (101, 1, 2), (101, 2, 1);
SELECT order_id, COUNT(*) AS item_lines, SUM(quantity) AS units
FROM lab_items GROUP BY order_id;
```

The result shows one order with two item lines and three units. Line 1 on a new order is valid. Reusing (101, 1) violates the composite key. Explain why making line_no unique on its own would also block the valid case.

![The first two lines belong to order 101. Order 102 can reuse line number 1 because the full key pair differs.](/images/lessons/sql-advanced-06-chapter-lab.svg)

**Expected output**

| order_id | item_lines | units |
| --- | --- | --- |
| 101 | 2 | 3 |

## COUNT and SUM

### Verify the output, then try another order

Read the result after setup as a report with one row per order. `COUNT(*)` returns 2 because lab_items contains two rows with `order_id` 101. `SUM`(quantity) returns 3 because the first line has two units and the second has one. Both numbers are correct. If someone asks how many products order 101 contains, find out whether they mean lines or units before choosing a measure.

Continue in the same session by adding order 102 for customer 1 and giving it line number 1. The table now has three distinct key pairs. Before attempting to insert line 1 of order 101 again, predict how many report rows you will see following that failure. The invalid insert is rejected. The report should still show two successfully stored orders, with order 101 still totaling three units. Use the valid and rejected cases together to verify the composite key protects one order item.
