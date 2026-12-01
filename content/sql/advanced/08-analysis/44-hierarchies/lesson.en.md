---
schema_version: 1
title: "Walk a hierarchy and detect cycles"
description: "Follow each manager-to-employee step while tracking depth and path."
---

# Walk a hierarchy and detect cycles

Maya manages Leo, and Leo manages Ava. A report needs all descendants of the starting manager, even when the number of levels changes.

## WITH RECURSIVE and JOIN

Each row in `tree` keeps two values next to the name. `depth` counts the edges from the starting point, and `path` records the IDs along that route. Predict the next value of both fields when the walk moves from Leo to Ava.

`path` uses the three array operations from the recursive CTE lesson. `ARRAY[employee_id]` builds a one-element array, which PostgreSQL prints as `{1}`. `parent.path || child.employee_id` appends the child ID to the parent row's array. `x = ANY(arr)` is true when `x` is in the array, so `NOT child.employee_id = ANY(parent.path)` keeps only child IDs not yet on the route. It is equivalent to `child.employee_id <> ALL(parent.path)`.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer),
           (2, 'Leo', 1), (3, 'Ava', 2)
), tree AS (
    SELECT employee_id, name, manager_id, 0 AS depth,
           ARRAY[employee_id] AS path
    FROM staff
    WHERE employee_id = 1
    UNION ALL
    SELECT child.employee_id, child.name, child.manager_id,
           parent.depth + 1, parent.path || child.employee_id
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
    WHERE NOT child.employee_id = ANY(parent.path)
)
SELECT employee_id, name, depth, path
FROM tree
ORDER BY path;
```

| employee_id | name | depth | path |
| ---: | --- | ---: | --- |
| 1 | Maya | 0 | {1} |
| 2 | Leo | 1 | {1,2} |
| 3 | Ava | 2 | {1,2,3} |

Maya starts at depth 0 with path `{1}`. Find rows with manager ID 1. Leo qualifies, so its depth is 1 and its path is `{1,2}`. From Leo, the same rule finds Ava at depth 2. No employee in the fixture points to Ava as their manager, so that branch stops.

![Starting with Maya, the recursive join finds Leo on the first pass and finds Ava from Leo on the next one.](/images/lessons/sql-advanced-44-hierarchies.svg)

Start at employee 2 and the result becomes the subtree rooted at Leo. Ava is now one step away. To go up instead of down, join the current row's manager ID to the manager's employee ID. A change in sort order alone cannot change that traversal.

Before appending a child ID, check whether the current path already contains it. Skipping repeated IDs keeps a branch from visiting a cycle indefinitely. If the purpose is to audit bad relationships, report the skipped edges as well. Two minimal ways: list the IDs that never appear in `tree`, as in the Nora and Omar example below, or replace the path condition with `CYCLE employee_id SET is_cycle USING visited` from the recursive CTE lesson and filter `WHERE is_cycle` to keep the row that closes the loop.

## Changing the anchor changes the report's scope

Starting at employee_id 2 gives the Leo–Ava subtree without Maya. Starting at manager_id IS NULL takes every root declared that way, but it does not detect parts that never connect to a root, such as a detached cycle.

The following self-contained example has Maya as the root and Leo reporting to Maya, while Nora and Omar each list the other as their manager. Those two form a loop that connects to no root. Instead of printing only `tree`, the query joins every employee to `tree` with a `LEFT JOIN` to show who is never reached:

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer), (2, 'Leo', 1),
           (5, 'Nora', 6), (6, 'Omar', 5)
), tree AS (
    SELECT employee_id, 0 AS depth, ARRAY[employee_id] AS path
    FROM staff
    WHERE manager_id IS NULL
    UNION ALL
    SELECT child.employee_id, parent.depth + 1,
           parent.path || child.employee_id
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
    WHERE child.employee_id <> ALL(parent.path)
)
SELECT s.employee_id, s.name, s.manager_id, t.depth, t.path
FROM staff AS s
LEFT JOIN tree AS t ON t.employee_id = s.employee_id
ORDER BY s.employee_id;
```

| employee_id | name | manager_id | depth | path |
| ---: | --- | ---: | ---: | --- |
| 1 | Maya | NULL | 0 | {1} |
| 2 | Leo | 1 | 1 | {1,2} |
| 5 | Nora | 6 | NULL | NULL |
| 6 | Omar | 5 | NULL | NULL |

The anchor takes only Maya, because only Maya has `manager_id IS NULL`. Maya reaches Leo, and then recursion stops. Nora and Omar never enter the working table, so the path condition never gets a chance to block or report their loop. The rows with a NULL `depth` are the audit list: IDs that are missing from `tree`. In the Chalkline Store `employees` table, the foreign key `fk_employees_manager_id` only guarantees that `manager_id` points to a real employee, and `ck_employees_manager_self` (`manager_id <> employee_id`) only stops someone from managing themselves. No constraint blocks a loop of two or more people like Nora and Omar.

## The recursive JOIN

### Choose traversal direction by reading the manager edge

Ava’s manager_id is 2. To move down from Leo, find rows whose manager_id equals Leo’s employee_id. A pass can find several children. To move up from Ava, match the current row’s manager_id to the manager row’s employee_id. Write out which column belongs to which row before running. Reversing the intended relationship can walk toward ancestors or stop at the root.

The upward query starts at Ava and uses `steps_up` for the number of steps from Ava. The column pair in the JOIN is `m.employee_id = up.manager_id`: the manager row `m` is the row whose ID equals the current row's `manager_id`.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer),
           (2, 'Leo', 1), (3, 'Ava', 2)
), up AS (
    SELECT employee_id, name, manager_id, 0 AS steps_up
    FROM staff
    WHERE employee_id = 3
    UNION ALL
    SELECT m.employee_id, m.name, m.manager_id, up.steps_up + 1
    FROM up
    JOIN staff AS m ON m.employee_id = up.manager_id
)
SELECT employee_id, name, manager_id, steps_up
FROM up
ORDER BY steps_up;
```

| employee_id | name | manager_id | steps_up |
| ---: | --- | ---: | ---: |
| 3 | Ava | 2 | 0 |
| 2 | Leo | 1 | 1 |
| 1 | Maya | NULL | 2 |

Ava has `manager_id = 2`, so iteration 1 finds Leo. Leo has `manager_id = 1`, so iteration 2 finds Maya. At Maya, `manager_id` is NULL. The comparison `NULL = m.employee_id` is not true for any row, so the JOIN returns nothing, the working table is empty, and recursion stops at the root. Each person has only one manager, so each upward iteration finds at most one row.

Change the root to Leo. Leo now has depth 0 and path {2}. Ava is still reachable with depth 1 and path {2,3}. Maya is absent because she is upstream. For a report of descendants only, filter depth > 0 in the final `SELECT`. Removing the root at the anchor would remove the starting point and its whole branch.

While visiting Ava with path {1,2,3}, bad data might list Maya as Ava’s child. Maya’s ID 1 is already in the path and the predicate rejects it before extending the walk. A new child with ID 4 instead creates {1,2,3,4}. Sorting on path lets that child appear within Ava’s branch in the final output.

## Remember

A foreign key only guarantees that the manager exists; it does not guarantee that the relationship forms a tree. A correct hierarchy query has to decide the direction, the starting point, the ordering, and the policy for cycles and orphaned parts.

## Further reading

[PostgreSQL 16: WITH RECURSIVE](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-RECURSIVE) · [CYCLE](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-CYCLE) · [ANY/ALL with arrays](https://www.postgresql.org/docs/16/functions-comparisons.html)

## Build a child-category report

Practice gives you categories with a cycle. Keep the source table at one row per category and the working table at one row per path. Find rows whose parent ID matches the current ID, then write each child with its own depth and path. Check the path before extending it.

Each row of the working table is a path from the root, not a node. When every node has a single parent column such as `manager_id` or `parent_id`, each node has at most one parent. From one root there is only one path to each node, so each node appears at most once and counting rows also counts nodes. When the relationship is many-to-many, as in a bill of materials (BOM) where one part belongs to several assemblies, the same node can have several rows, one for each distinct path. If only descendants are requested, drop the root at the final output.

Repeat the trace from another root and check whether its paths can still reach the cycle. Practice grades the reasoning. Run recursive SQL in a separate PostgreSQL session. Then try [Every direct and indirect report](/#/practice/interviews/cl-org-closure). That problem starts from every supervisor and carries the root so each distance can be assigned to the right pair.

<!-- dc:exercise id="sql-advanced-hierarchies-ex1" -->
