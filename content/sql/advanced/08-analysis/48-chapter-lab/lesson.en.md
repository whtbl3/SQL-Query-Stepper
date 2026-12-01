---
schema_version: 1
title: "Traverse an organization tree"
description: "Traverse an employee branch and avoid revisiting IDs."
---

# Traverse an organization tree

Each employee row knows only its direct manager. To list the entire branch under employee 1, we need to traverse one level at a time. Each output row will show the employee's depth and the employee IDs on the way there.

## WITH RECURSIVE

### Walk from a manager through each level

Employee 1 manages 2 and 3. Employee 2 manages 4. Before you run the query, write the path to employee 4 and predict its depth when the starting employee is at depth 0.

```sql
WITH RECURSIVE staff(id, manager_id) AS (
  VALUES (1, NULL::int), (2, 1), (3, 1), (4, 2)
),
tree(id, depth, path) AS (
  SELECT id, 0, ARRAY[id]
  FROM staff
  WHERE id = 1
  UNION ALL
  SELECT s.id, t.depth + 1, t.path || s.id
  FROM tree AS t
  JOIN staff AS s ON s.manager_id = t.id
  WHERE NOT s.id = ANY(t.path)
)
SELECT id, depth, path
FROM tree
ORDER BY depth, id;
```

Employee 4 has depth 2 and path {1,2,4}. The anchor returns row 1. Each recursive pass follows one more edge and checks the path array before adding an ID. That condition prevents a branch from revisiting an employee if the data contains a cycle.

![The first pass from 1 emits 2 and 3. On the next pass, only the branch through 2 emits child 4.](/images/lessons/sql-advanced-48-chapter-lab.svg)

Change the anchor to WHERE id = 2. This time you get only 2 and 4. Check what happens to employee 4's depth. It drops to 1 because depth is relative to where the query starts.

**Initial result**

| id | depth | path |
| --- | --- | --- |
| 1 | 0 | {1} |
| 2 | 1 | {1,2} |
| 3 | 1 | {1,3} |
| 4 | 2 | {1,2,4} |

## WITH RECURSIVE and checking each pass

### See which branch still produces rows

Before running, write the new rows for each pass. The anchor has 1, the next emits 2 and 3, then 2 emits 4 while 3 emits nothing. The pass from 4 is empty and stops. Read path beside depth to see how each ID was reached. Depth alone does not identify the branch in a larger tree.

After changing the anchor to 2, compare more than the row count. Employee 4’s path changes from {1,2,4} to {2,4}. If filtering to a department must preserve company-wide paths, build from 1 first and filter the output. A predicate in the anchor redefines the root itself.
