---
schema_version: 1
title: "SQL Capstone on Order Imports and Customer Reporting"
description: "Verify an import retry, then build a monthly revenue report that includes customers who never ordered."
---

# SQL Capstone on Order Imports and Customer Reporting

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

A partner can resend an order file after a connection drops. The report must keep the correct counts even when you import the file twice, and it must show customers without completed orders. We will define what a row represents at each step and use the numbers to verify it.

## PRIMARY KEY and ON CONFLICT

### Retry an import and keep one row per order

Each row in the orders table represents one unique order ID. In this capstone, a retry contains the same data as the original, so we can skip it. If a partner can send corrections, those need a separate rule.

```sql
CREATE TEMP TABLE lab_customers (customer_id int PRIMARY KEY);
CREATE TEMP TABLE lab_orders (
  order_id int PRIMARY KEY,
  customer_id int NOT NULL REFERENCES lab_customers,
  status text NOT NULL CHECK (status IN ('draft', 'completed'))
);
INSERT INTO lab_customers VALUES (1), (2), (3);

INSERT INTO lab_orders (order_id, customer_id, status)
VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
ON CONFLICT (order_id) DO NOTHING
RETURNING order_id;
```

The first run returns three order IDs. Run just the INSERT INTO lab_orders again. RETURNING is empty this time because all three IDs already exist.

![The second import returns nothing and reporting still shows 2, 0, 0. The two checks verify separate requirements.](/images/lessons/sql-advanced-50-chapter-lab.svg)

## LEFT JOIN and COUNT

### Count completed orders while keeping every customer

The report changes the grain from one row per order to one row per customer. One customer has only a draft and another has never placed an order. Check how those two customers appear.

```sql
SELECT c.customer_id, COUNT(o.order_id) AS completed_count
FROM lab_customers AS c
LEFT JOIN lab_orders AS o
  ON o.customer_id = c.customer_id
 AND o.status = 'completed'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

The three customers have counts 2, 0, and 0. The ON condition only matches completed orders. For the remaining two customers, the right-side order ID is null and COUNT(o.order_id) returns zero. Change order 103 to completed and run the report again. When only customer 2 changes from 0 to 1, you have checked both the status rule and customer coverage.

**Expected output**

| customer_id | completed_count |
| --- | --- |
| 1 | 2 |
| 2 | 0 |
| 3 | 0 |

## ON CONFLICT and end-to-end verification

### Verify writes and final counts independently

Lay out the checks first. After the first import, verify three rows written with IDs 101, 102, and 103. On retry, confirm empty `RETURNING` and a total order count of 3. More than three stored rows points to the key or the mapping of source IDs. If the orders are correct but the report is wrong, inspect the status predicate, join type and count.

Predict the joined rows before `GROUP BY`. Customer 1 has records 101 and 102. Customers 2 and 3 each have a preserved row with null order columns. Moving the status predicate into `WHERE` removes both customers. Leaving it in ON but using `COUNT(*)` gives each a false count of one. Completing order 103 should raise only customer 2’s count. These checks distinguish losing customers from miscounting orders.

## Optional capstone practice

### Report monthly revenue per customer

The sales team wants to know how much each customer's February revenue changed from January. Include all three customers in both months. Only completed orders contribute to revenue. A month with no completed order has zero revenue. For the first month, return `NULL` for the change because the report has no earlier month for comparison.

Run this setup in the same session as the previous example. The first statement resets order 103 to its original status in case you changed it in the previous check.

```sql
UPDATE lab_orders SET status = 'draft' WHERE order_id = 103;
INSERT INTO lab_orders VALUES (104, 2, 'completed');

CREATE TEMP TABLE lab_order_values (
  order_id integer PRIMARY KEY REFERENCES lab_orders (order_id),
  ordered_on date NOT NULL,
  amount numeric(10, 2) NOT NULL
);
INSERT INTO lab_order_values VALUES
  (101, DATE '2026-01-31', 40),
  (102, DATE '2026-02-10', 80),
  (103, DATE '2026-02-11', 999),
  (104, DATE '2026-02-12', 20);
```

Start with two CTEs. In the first, `JOIN` the orders and their values by order ID, filter for completed orders, then `SUM` the amounts by customer and month. This CTE has three rows. In the second, `CROSS JOIN` the customers and the two months to get six pairs. Use `LEFT JOIN` on both customer and month to add revenue to that grid, then use `COALESCE` for the empty cells. Apply `LAG` separately for each customer to find the previous month's revenue. Sort by month, then customer ID.

| month_start | customer_id | completed_revenue | revenue_change |
| --- | ---: | ---: | ---: |
| 2026-01-01 | 1 | 40.00 | NULL |
| 2026-01-01 | 2 | 0.00 | NULL |
| 2026-01-01 | 3 | 0.00 | NULL |
| 2026-02-01 | 1 | 80.00 | 40.00 |
| 2026-02-01 | 2 | 20.00 | 20.00 |
| 2026-02-01 | 3 | 0.00 | 0.00 |

Check customer 2 first. January has zero revenue, so February is up by 20. If you compute `LAG` before filling the missing months, customer 2's February change will be `NULL`. Draft order 103 is worth 999, so it contributes zero while in draft. Change only order 103 to completed. The February row for customer 2 should show 1,019.00 for both revenue and change. The other five rows stay the same.
