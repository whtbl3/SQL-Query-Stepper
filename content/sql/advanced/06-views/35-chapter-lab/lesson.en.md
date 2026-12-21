---
schema_version: 1
title: "Build a completed-orders reporting view"
description: "Count completed orders for every customer and verify how changes appear through a view."
---

# Build a completed-orders reporting view

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

A report needs to show every customer, including those who have never placed an order. If two reports each define a completed order, one may count drafts while the other excludes them. We will put the rule in a view that both reports can read.

## CREATE VIEW

### Keep one row per customer

Customer 1 has a completed order and customer 2 has a draft. Before running the SQL, predict each customer's count and locate the status condition.

```sql
CREATE TEMP TABLE lab_customers (customer_id int PRIMARY KEY);
CREATE TEMP TABLE lab_orders (
  order_id int PRIMARY KEY, customer_id int, status text
);
INSERT INTO lab_customers VALUES (1), (2);
INSERT INTO lab_orders VALUES (101, 1, 'completed'), (102, 2, 'draft');

CREATE TEMP VIEW lab_completed_orders AS
SELECT order_id, customer_id
FROM lab_orders
WHERE status = 'completed';

SELECT c.customer_id, COUNT(o.order_id) AS completed_count
FROM lab_customers AS c
LEFT JOIN lab_completed_orders AS o USING (customer_id)
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

Customer 1 has a count of 1. For customer 2, the left join still keeps the customer and supplies a null order ID. The count skips that null, giving 0.

![Customer 2 survives with a null order ID until order 102 is completed.](/images/lessons/sql-advanced-35-chapter-lab.svg)

Run the update below and repeat the final SELECT. Customer 2's count rises to 1 because a regular view reads its sources when queried. A second report listing order IDs from the same view will now include order 102.

```sql
UPDATE lab_orders SET status = 'completed' WHERE order_id = 102;
```

**First read, before changing the status of order 102**

| customer_id | completed_count |
| --- | --- |
| 1 | 1 |
| 2 | 0 |

## LEFT JOIN and COUNT

### Verify the zero-count customer

Remove `GROUP BY` temporarily and inspect the joined rows. Expect (1, 101) and (2, `NULL`). `COUNT(*)` counts customer 2’s preserved row as one. `COUNT`(o.`order_id`) skips the null and yields zero. A `WHERE` o.`order_id` IS `NOT NULL` filter removes customer 2 entirely. Preserve the customer row, then choose the correct count at aggregation.

After `UPDATE`, read the view on its own to verify it includes 102. Then verify only customer 2 rises from 0 to 1, with customer 1 still at 1. If numbers disagree, reading the view separately locates the issue in eligibility or in the join and aggregation stages.
