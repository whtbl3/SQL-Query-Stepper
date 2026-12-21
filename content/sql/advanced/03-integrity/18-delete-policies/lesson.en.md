---
schema_version: 1
title: "Deletion policies for related rows"
description: "Predict what happens to an order when its customer's profile is removed."
---

# Deletion policies for related rows

An order is part of the purchase history. The application needs to remove the customer profile without removing the order. Decide which fact should remain accessible after the delete.

## ON DELETE SET NULL

```sql
CREATE TEMP TABLE demo_customers (
    customer_id integer PRIMARY KEY
);
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    customer_id integer REFERENCES demo_customers(customer_id)
        ON DELETE SET NULL
);
INSERT INTO demo_customers VALUES (1);
INSERT INTO demo_orders VALUES (101, 1);
DELETE FROM demo_customers WHERE customer_id = 1;
SELECT * FROM demo_orders;
```

Order 101 survives. PostgreSQL clears its customer reference, which is possible because the column permits NULL. The order ID stays the same. If that foreign key also had NOT NULL, the attempt to set it to NULL would fail.

![The same order has three outcomes depending on its reference policy. The default NO ACTION blocks deletion while the order references the customer.](/images/lessons/sql-advanced-18-delete-policies.svg)

## CASCADE and blocking deletion

Consider an item line that only has meaning as part of its parent order. If deleting the order should also remove the line, CASCADE can express that lifecycle. The default behavior instead checks for remaining dependent references and can reject a delete. Test on a tiny parent-child fixture before applying the policy to a larger graph of related tables.

Suppose customer 1 has two saved address rows, 51 and 52. If removing the account also removes its address book, `CASCADE` deletes both addresses. Applying the same rule to orders would delete order 101 even when finance must reconcile it later. Decide per relationship: address records may serve only the account, while orders have an independent lifetime.

## ON DELETE

### Decide what must survive deletion of the parent row

Finance wants to know whether order 101 and its amount will remain visible. With `SET NULL`, order ID 101 survives but its profile link is removed. A report starting from orders and left joining customers still sees revenue. An inner join drops the result even though the order is stored. The DDL decision changes what the reporting query must account for.

`CASCADE` removes the dependent row. It may fit an address owned only by its profile if retention is unnecessary, but would erase the order here. `NO ACTION` blocks the delete while the reference remains. Compare order counts, report visibility and stored data under each policy to see which one meets the business rule.

With order (101, 1), try deleting customer 1 under `NO ACTION`. After the rejection, both customer 1 and order 101 with customer ID 1 remain. If business policy permits preserving the order without a profile, set its customer ID to `NULL` before deleting customer 1. Order 101 then remains without referencing the removed row.

Use the same customer 1 and order 101. After trying SET `NULL`, check both IDs. The customer is gone and order 101 remains. Rebuild the pair under `CASCADE` and delete again. Both IDs disappear. A check confined to the customer table would miss the difference in orders.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-FK)
