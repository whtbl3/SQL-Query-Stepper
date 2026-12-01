---
schema_version: 1
title: "From requirements to a schema"
description: "Translate checkout rules into an ERD, normalize through 3NF, then build an analytical star schema."
---

# From requirements to a schema

Alex places order 101 on February 1, buying two PEN units at 5 each and one BOOK at 20. On February 3, after the PEN list price rises to 6, Alex buys another pen in order 102. Checkout must store both purchases faithfully. The monthly report must recover 16 for stationery and 20 for books. Follow these two orders from requirements through the diagrams to the report query.

## ERD

### Turn business rules into entities and relationships

First ask what can exist independently. A registered customer may have no orders. A new product may never have been sold. The two line items in order 101 do not represent separate orders. Model customers, orders, products and `order_items` accordingly. Each `order_items` row records one line in one order. Store category names in categories so renaming a category affects one record.

In this example, each order belongs to exactly one customer, and a customer can have zero or many orders. A draft can have no lines, but checkout requires at least one. Each line refers to exactly one product. Read the relationship in both directions, then put foreign keys on the rows that store the references. `orders.customer_id` points to `customers.customer_id`. Each line carries `order_items.order_id` and `order_items.product_id`.

![Checkout ERD. A customer can have many orders, an order many lines, a product occurrences on many lines, and a category many products.](/images/lessons/sql-order-erd.svg)

In the ERD, PK marks primary-key fields and FK marks references. Read 1 at customers as one customer per order, and 0..N at orders as the number of orders a customer may have.

Read the edge from orders to `order_items`. Order 101 has lines 1 and 2. Line 2 belongs to order 101. Order 102 also has a line 1, so `line_no` cannot identify a row across the whole table. The pair (`order_id`, `line_no`) distinguishes (101, 1) from (102, 1). Use `product_id` as a foreign key. If two lots of one product are sold in the same order, their lines can still have distinct keys.

The foreign key prevents inserting a line for a nonexistent order. It still permits an order without any lines. The minimum-one-line rule for checkout must be enforced when the application changes the order state. The ERD helps distinguish reference rules from workflow rules.

## First normal form

### Give each purchased item line its own row

The original request has repeated column groups product_1, quantity_1, price_1 and product_2, quantity_2, price_2. Order 101 uses both groups and order 102 leaves the second empty. A third item needs another set of columns or loses data. Replace the repeated groups with the three rows below. Adding an item adds a row, and the query can read product IDs from one column.

| order_id | line_no | ordered_on | customer_id | customer_name | product_id | qty | sale_price |
| ---: | ---: | --- | ---: | --- | --- | ---: | ---: |
| 101 | 1 | 2026-02-01 | 1 | Alex | PEN | 2 | 5 |
| 101 | 2 | 2026-02-01 | 1 | Alex | BOOK | 1 | 20 |
| 102 | 1 | 2026-02-03 | 1 | Alex | PEN | 1 | 6 |

The PEN prices 5 and 6 are both correct because they come from different sales. Normalization must preserve both. The order date for 101 repeats because these rows carry order-level information on every line. That is the next issue to address.

## Second normal form

### Move attributes that depend on only part of the compound key

The table above has key (`order_id`, `line_no`). Quantity needs both parts because lines 1 and 2 can differ. The order date needs only `order_id`: both were placed February 1. Customer ID also belongs to the order. Read `order_id` → `ordered_on` as “the system’s rules assign the same date to rows with the same order ID”.

Split into orders with rows 101 and 102, and `order_items` with three rows. At this stage, keep `customer_id` and `customer_name` in orders to see what problem remains. Correcting a mistaken order date now touches one row for order 101. Keep `sale_price` on the item: order 101 has two different prices, 5 and 20.

**orders at the 2NF stage**

| order_id | ordered_on | customer_id | customer_name |
| ---: | --- | ---: | --- |
| 101 | 2026-02-01 | 1 | Alex |
| 102 | 2026-02-03 | 1 | Alex |

**order_items at the 2NF stage**

| order_id | line_no | product_id | qty | sale_price |
| ---: | ---: | --- | ---: | ---: |
| 101 | 1 | PEN | 2 | 5 |
| 101 | 2 | BOOK | 1 | 20 |
| 102 | 1 | PEN | 1 | 6 |

## Third normal form

### Separate facts determined by another identifier

In the draft orders table both orders contain Alex because both refer to customer ID 1. If Alex updates the profile and only order 101 is updated, the orders disagree about the current name. The dependency is `order_id` → `customer_id` → `customer_name`. Put the current name in customers and read it through the relationship. Apply the same reasoning to categories. If PEN and another product share category ID 10, Stationery belongs in categories. Renaming category 10 changes one row.

Sale_price at (101, 1) remains 5 and at (102, 1) remains 6. The same product ID has two sale prices, so that ID does not determine the realized price. Products can hold the current list price of 6. A name or address **used for a particular delivery** can differ from the current profile. That historical value is a separate business attribute and should be named and stored for the event.

Check with a concrete test. Change PEN’s list price to 7 and recalculate order 101. It still totals 2 × 5 + 1 × 20 = 30. A report returning 34 has used the current list price for both pens instead of the historical sale price.

## OLTP and OLAP

### Use the same sales data to answer two workloads

At checkout the system opens order 101, changes its state and checks its line references. This is OLTP: operational transaction processing. “How much stationery sold in February?” reads many orders and groups them by time and category. This is OLAP: analytical processing. The report can read the operational tables directly. In a dedicated warehouse, a star schema can arrange analytical data around a fact table.

Declare the grain first: `fact_order_lines` has **one row per sold line**, keyed by (`order_id`, `line_no`). Order 101 contributes two rows and 102 contributes one. Measures at this grain include qty and `line_amount` = qty × `sale_price`. `dim_date` maps a day to its reporting month. `dim_product` describes the category. The dimensions supply filters and grouping labels, while the fact supplies the amounts to add.

![Star schema. Each sold line joins to dim_date by sale_date and dim_product by product_id.](/images/lessons/sql-order-star-schema.svg)

This query builds the facts from order lines and order dates. The measure includes merchandise only, so quantity times realized price gives 10, 20 and 6. Read them by hand first. Both PEN lines are Stationery, giving 10 + 6. The BOOK line belongs to Books and contributes 20.

```sql runnable
WITH source_orders(order_id, ordered_on) AS (
    VALUES (101, DATE '2026-02-01'), (102, DATE '2026-02-03')
), source_lines(order_id, line_no, product_id, qty, sale_price) AS (
    VALUES (101, 1, 'PEN', 2, 5), (101, 2, 'BOOK', 1, 20), (102, 1, 'PEN', 1, 6)
), source_products(product_id, category_id) AS (
    VALUES ('PEN', 10), ('BOOK', 20)
), source_categories(category_id, category_name) AS (
    VALUES (10, 'Stationery'), (20, 'Books')
), fact_order_lines AS (
    SELECT l.order_id, l.line_no, o.ordered_on AS sale_date,
           l.product_id, l.qty, l.qty * l.sale_price AS line_amount
    FROM source_lines AS l
    JOIN source_orders AS o ON o.order_id = l.order_id
), dim_date(sale_date, sale_month) AS (
    VALUES (DATE '2026-02-01', DATE '2026-02-01'),
           (DATE '2026-02-03', DATE '2026-02-01')
), dim_product AS (
    SELECT p.product_id, c.category_name
    FROM source_products AS p
    JOIN source_categories AS c ON c.category_id = p.category_id
)
SELECT d.sale_month, p.category_name, SUM(f.line_amount) AS revenue,
       COUNT(DISTINCT f.order_id) AS orders_with_category
FROM fact_order_lines AS f
JOIN dim_date AS d ON d.sale_date = f.sale_date
JOIN dim_product AS p ON p.product_id = f.product_id
GROUP BY d.sale_month, p.category_name
ORDER BY d.sale_month, p.category_name;
```

| sale_month | category_name | revenue | orders_with_category |
| --- | --- | ---: | ---: |
| 2026-02-01 | Books | 20 | 1 |
| 2026-02-01 | Stationery | 16 | 2 |

Total revenue is 36. The store has two distinct orders, 101 and 102. Adding counts across categories gives three because 101 belongs to both Books and Stationery. This is a common subtotal mistake: decide which measures can be summed across groups. If reclassifying PEN later must preserve history, load the category as of sale or link each fact to the appropriate dimension version.

[IBM Informix — Normalization rules](https://www.ibm.com/docs/en/informix-servers/12.10.0?topic=SSGU8G_12.1.0%2Fcom.ibm.ddi.doc%2Fids_ddi_191.htm)

[Kimball Group — Four-step dimensional design](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/four-4-step-design-process/)
