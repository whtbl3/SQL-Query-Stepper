---
schema_version: 1
title: "Views, permissions, and updates"
description: "Trace a write through a view and check which rows it allows clients to write."
---

# Views, permissions, and updates

The view below displays orders whose status is placed. Before inserting order 101, ask whether the proposed row would be visible through the view after the write.

## WITH CHECK OPTION

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL
);
CREATE TEMP VIEW demo_open_orders AS
SELECT order_id, status
FROM demo_orders
WHERE status = 'placed'
WITH LOCAL CHECK OPTION;
INSERT INTO demo_open_orders VALUES (101, 'placed');
SELECT * FROM demo_orders;
```

The placed row meets the predicate and appears in the base table after the insert. Try a new ID with status paid through the same view. The base table could accept that status, but CHECK OPTION rejects the write through this view because the new row would be outside its visible set.

![The base table can accept paid. Writes through the view must still meet the placed predicate.](/images/lessons/sql-advanced-33-view-contracts.svg)

One team defines open orders as placed. Another also wants draft orders. Changing the predicate from status = 'placed' to IN ('placed', 'draft') exposes drafts without changing the name or columns. Compare the open-order count over one placed and one draft row to check that both teams mean the same thing.

## Updatability and access

A simple view can be automatically updatable when it meets PostgreSQL's requirements. An aggregated sales total has no single base row to update, so that case needs a different design.

Review the using role's privileges on the view and the underlying tables, plus any row-level security and view security options. A WHERE clause in a view only governs queries that use that view. Finally, a change such as counting settled orders as paid changes the business meaning even if all output column names stay the same.

Suppose a view shows (`customer_id` = 1, `paid_orders` = 2) from orders 101 and 102. Setting `paid_orders` to 1 does not identify which order changes state. Such an aggregate view is not automatically updatable like the simple view where each output row maps to one source row.

A reporting role can have `SELECT` on the open-orders view and read order 101. Without `UPDATE` permission on that view, a state change is rejected at the permission check. A role with write access still has to pass `CHECK OPTION`. Distinguish the two cases when reading the error.

## WITH CHECK OPTION

### Check the resulting row after a write

Follow order 101 through both roles. On reads, `WHERE` exposes placed orders. On writes, `CHECK OPTION` tests whether the new row would remain inside the predicate. An `UPDATE` through the view can find 101 but cannot turn it into paid, because the proposed row fails the check. The next `SELECT` still sees 101 as placed.

If the team needs to complete an order, use an explicit state-transition path with appropriate permissions. Distinguish updatability, role access, and `CHECK OPTION` when interpreting failures. A summary view has a different issue. One row represents many orders, so changing a total does not identify which underlying order should change.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/sql-createview.html)
