---
schema_version: 1
title: "Compare two execution plans"
description: "Check that results agree, then compare the work shown in two plans."
---

# Compare two execution plans

Open a separate PostgreSQL scratch session for this lab so the temporary tables persist between steps.

The report needs each customer who placed an order to appear once. Compare JOIN plus DISTINCT with EXISTS. Predict the output first, then inspect intermediate row counts in the plans.

## EXPLAIN ANALYZE

### Find the work behind equivalent results

Here customer 1 has two orders, customer 2 has one, and customer 3 has none. Both queries should return customer IDs 1 and 2.

```sql
CREATE TEMP TABLE lab_customers (id integer PRIMARY KEY);
CREATE TEMP TABLE lab_orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL);
INSERT INTO lab_customers VALUES (1), (2), (3);
INSERT INTO lab_orders VALUES (101, 1), (102, 1), (103, 2);
EXPLAIN (ANALYZE, BUFFERS)
SELECT DISTINCT c.id FROM lab_customers c JOIN lab_orders o ON o.customer_id = c.id;
EXPLAIN (ANALYZE, BUFFERS)
SELECT c.id FROM lab_customers c WHERE EXISTS (
    SELECT 1 FROM lab_orders o WHERE o.customer_id = c.id
);
```

In the first plan, look for the work of matching orders and deduplicating customers. In the second, identify how PostgreSQL implements the existence test. Compare row counts at corresponding work stages before drawing speed conclusions from one run on three records.

![The join yields three pairs before deduplication. EXISTS confirms which two customers have orders.](/images/lessons/sql-advanced-31-chapter-lab.svg)

**Customer IDs returned by either SELECT**

| customer_id |
| --- |
| 1 |
| 2 |

## EXPLAIN ANALYZE and equivalent results

### Read both queries by what each row represents

Extract the first `SELECT` from EXPLAIN and run it with and without `DISTINCT`. Without `DISTINCT` the customer IDs are 1, 1 and 2 in some order. After it, 1 and 2 remain. For `EXISTS`, read the outer query one customer at a time and mark yes or no. The same two IDs qualify. Removing the subquery’s correlation lets customer 3 through and breaks equivalence.

Now compare the plans. Find counts on the orders branch and how the plan handles multiplicity. The planner may deduplicate early or choose a semi join, so physical nodes can differ from the logical progression in the figure. Repeat measurements with a larger sample and inspect buffers and row counts. The three-order example is enough to verify meaning, while measured times are tiny and can fluctuate.
