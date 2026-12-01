---
schema_version: 1
title: "Recursive CTEs, from the anchor to the stopping point"
description: "Trace the seed row, each new iteration, and the condition that stops recursion."
---

# Recursive CTEs, from the anchor to the stopping point

Generate 1, 2, and 3. Start with the first value, use it to compute the next value, and predict why the fourth value does not appear.

## WITH RECURSIVE

### Use the number you have to produce the next one

We want to generate 1, 2, and 3. Start with 1. When the current number is 1, add 1 to get 2. When it is 2, add 1 again to get 3. When it is 3, stop before adding again. The decision to do another addition depends on the **current number**.

In SQL, `SELECT 1` is the *anchor*, the query that produces the starting row. The part after `UNION ALL` is the *recursive term*, the query used for the repeated step. It needs to read the latest number to produce the next one, which is why it contains `FROM numbers`. The keyword `RECURSIVE` allows that reference to the name being defined.

### Working table — each iteration uses the rows just produced

PostgreSQL keeps a *working table* with the input for the next iteration. It also accumulates the final result separately. The anchor puts 1 in both. After the repeated step produces 2, PostgreSQL appends 2 to the accumulated result and **replaces** the working table with the set containing only 2.

| Step | Working table on entry | New rows that pass the condition | Accumulated result |
| --- | --- | --- | --- |
| Anchor | None yet | 1 | 1 |
| Iteration 1 | 1 | 2, because 1 < 3 | 1, 2 |
| Iteration 2 | 2 | 3, because 2 < 3 | 1, 2, 3 |
| Iteration 3 | 3 | Empty, because 3 < 3 is false | 1, 2, 3 |

![Each iteration receives the rows the previous one produced: {1} passes n < 3 and produces {2}, {2} produces {3}, and {3} fails the condition, so the next set is empty and recursion ends.](/images/lessons/sql-advanced-43-recursive-cte.svg)

Follow the diagram after iteration 2. Only 3 goes back to become the next input. If we fed 1, 2, and 3 back together, 1 would generate 2 again. Keeping the two sets separate makes the result predictable. Iteration 3 produces no rows, so the working table is empty and recursion ends. PostgreSQL returns the accumulated result.

```sql
WITH RECURSIVE numbers(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1
    FROM numbers
    WHERE n < 3
)
SELECT n FROM numbers ORDER BY n;
```

| n |
| ---: |
| 1 |
| 2 |
| 3 |

Change `n < 3` to `n <= 3` and 3 passes the condition and produces 4. The condition fails when 4 is the input of the next iteration. In the original query, the final `ORDER BY n` displays the three accumulated rows in ascending order.

## Cycles in a hierarchy

The number series above has a simple stopping rule: `n` grows on every iteration, so `n < 3` eventually fails. For data with links rather than increasing numbers, such as a management chain or a graph, the repeated step follows edges and must also consider that the data can lead back to an ID it already visited. In a graph with A→B and B→A, A finds B, B finds A again, and the step that looks for children can repeat forever.

### UNION drops rows already in the result

If the anchor and the recursive term are combined with `UNION` instead of `UNION ALL`, PostgreSQL 16 discards each new row that duplicates **any row already in the accumulated result**, not only duplicates within the same iteration. A discarded row does not enter the working table either. The following query keeps only the node name:

```sql
WITH RECURSIVE edges(src, dst) AS (
    VALUES ('A', 'B'), ('B', 'A')
), walk(node) AS (
    SELECT 'A'
    UNION
    SELECT e.dst
    FROM walk AS w
    JOIN edges AS e ON e.src = w.node
)
SELECT node FROM walk ORDER BY node;
```

| node |
| --- |
| A |
| B |

The anchor produces A. Iteration 1 starts from A and produces B, which is not yet in the result. Iteration 2 starts from B and produces A, but A is already there, so it is discarded. The working table is empty and recursion ends.

Now add a `depth` column that records how many steps each row is from A:

```sql
WITH RECURSIVE edges(src, dst) AS (
    VALUES ('A', 'B'), ('B', 'A')
), walk(node, depth) AS (
    SELECT 'A', 0
    UNION
    SELECT e.dst, w.depth + 1
    FROM walk AS w
    JOIN edges AS e ON e.src = w.node
    WHERE w.depth < 5
)
SELECT node, depth FROM walk ORDER BY depth;
```

| node | depth |
| --- | ---: |
| A | 0 |
| B | 1 |
| A | 2 |
| B | 3 |
| A | 4 |
| B | 5 |

The row `(A, 2)` differs from `(A, 0)` in `depth`, so `UNION` does not treat it as a duplicate. Every iteration produces a new row, and the query stops only because of `w.depth < 5`. Without that condition, recursion never ends. `UNION` stops a cycle only when the returning row is identical in every column. Once each step adds a different depth or path, the rows are no longer exact duplicates. Do not rely on UNION as a guarantee against every cycle.

### Prevent cycles with a path

The next example uses four self-contained employees: Maya manages Leo, Leo manages Ava, and Ava manages Kim. Bad data also lists Ava as Maya's manager (`manager_id = 3`), which creates the loop Maya → Leo → Ava → Maya. The anchor puts Maya in the first set. Each iteration finds employees whose manager_id equals an ID from the previous iteration. Every row carries a `path`, the array of IDs visited on its branch. Three array operations are used:

- `ARRAY[employee_id]` builds a one-element array. PostgreSQL prints arrays in braces, for example `{1}`.
- `parent.path || child.employee_id` appends the child ID to the end of the array: `{1,2}` with 3 appended becomes `{1,2,3}`.
- `child.employee_id <> ALL(parent.path)` is true when the child ID differs from every element of the path, meaning this branch has not visited it yet. An equivalent form is `NOT child.employee_id = ANY(parent.path)`, because `x = ANY(path)` is true when `x` is in the array.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', 3), (2, 'Leo', 1),
           (3, 'Ava', 2), (4, 'Kim', 3)
), tree AS (
    SELECT employee_id, name, 0 AS depth,
           ARRAY[employee_id] AS path
    FROM staff
    WHERE employee_id = 1
    UNION ALL
    SELECT child.employee_id, child.name, parent.depth + 1,
           parent.path || child.employee_id
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
    WHERE child.employee_id <> ALL(parent.path)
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
| 4 | Kim | 3 | {1,2,3,4} |

When the working table holds Ava with path `{1,2,3}`, the JOIN finds two rows with `manager_id = 3`: Kim (4) and Maya (1). Kim passes the condition and gets path `{1,2,3,4}`. Maya is rejected because 1 is already in the path. In the next iteration Kim has no reports, the working table is empty, and recursion ends. No row in the result says the data contains a loop: the path condition **skips** the bad edge silently.

![Starting from Maya, follow the links to Leo and Ava while recording the visited IDs in path.](/images/lessons/sql-recursion.svg)

The diagram shows the same mechanism on the Maya, Leo, Ava branch. It writes the path as `[1, 2, 3]` and the test as `1 ∈ [1, 2, 3]`. In SQL these are the array `{1,2,3}` and the expression `1 = ANY(path)`, so the row returning to Maya is rejected.

### Report cycles with CYCLE

PostgreSQL 16 has a `CYCLE` clause, written right after the closing parenthesis of the recursive CTE. `CYCLE employee_id SET is_cycle USING visited` tells PostgreSQL to keep the list of visited `employee_id` values in a `visited` column and to add an `is_cycle` column. The recursive term no longer needs a hand-built path or a `<> ALL` condition.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', 3), (2, 'Leo', 1),
           (3, 'Ava', 2), (4, 'Kim', 3)
), tree AS (
    SELECT employee_id, name, 0 AS depth
    FROM staff
    WHERE employee_id = 1
    UNION ALL
    SELECT child.employee_id, child.name, parent.depth + 1
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
) CYCLE employee_id SET is_cycle USING visited
SELECT employee_id, name, depth, is_cycle
FROM tree
ORDER BY depth, employee_id;
```

| employee_id | name | depth | is_cycle |
| ---: | --- | ---: | --- |
| 1 | Maya | 0 | f |
| 2 | Leo | 1 | f |
| 3 | Ava | 2 | f |
| 1 | Maya | 3 | t |
| 4 | Kim | 3 | f |

Unlike the path version above, the row that closes the loop **is still returned**: Maya appears a second time at depth 3 with `is_cycle = t`. PostgreSQL does not continue from that row, so the query still stops. This is the easy mistake: if the report needs only the valid tree, add `WHERE NOT is_cycle` to the final `SELECT`, which leaves the same four rows as the path version. For an audit, filter `WHERE is_cycle` to see the row that closes the loop.

### Depth limits and LIMIT

A depth limit, like `w.depth < 5` in the A↔B example, also bounds the walk, but say why it is there: it can cut off valid data that is deeper than the limit, and it does not tell you whether the data contains a cycle.

A `LIMIT` in the outer `SELECT` can sometimes stop an otherwise endless recursive query. That works because PostgreSQL computes more CTE rows only when the parent query asks for them. Once `LIMIT` has enough rows, recursion stops. The mechanism fails when the outer query sorts the CTE's output or joins it to another table, because then the outer query usually has to read the whole CTE first. Treat cycle prevention as part of the query's meaning; an outer LIMIT does not replace it.

## Display order

Set an explicit final ORDER BY for display. The order in which rows happen to be produced is not the report's ordering contract.

Suppose the recursive walk produces paths {1}, {1,2}, {1,3}, and then {1,2,4}. To print branch 2 before branch 3, use `ORDER BY` path in the outer `SELECT`. That puts {1,2,4} before {1,3}. To display one level at a time, use `ORDER BY` depth, `employee_id` so 2 and 3 both precede 4.

The reason is how PostgreSQL compares two `int[]` arrays: element by element from left to right, by numeric value, decided at the first element that differs. If one array is a prefix of the other, the shorter one comes first. So `{1}` comes before `{1,2}`, which keeps every parent before its children, and `{1,2,4}` comes before `{1,3}` because at the second position 2 < 3. Do not cast the path to text for sorting: strings compare character by character, so ID 10 would sort before ID 9.

```sql
SELECT ARRAY[1,2,4] < ARRAY[1,3] AS branch_2_first,
       ARRAY[1] < ARRAY[1,2] AS parent_first,
       ARRAY[1,10] > ARRAY[1,9] AS numeric_compare,
       '{1,10}'::text < '{1,9}'::text AS text_compare;
```

| branch_2_first | parent_first | numeric_compare | text_compare |
| --- | --- | --- | --- |
| t | t | t | t |

`numeric_compare` is true because 10 > 9. `text_compare` is also true, but in the opposite direction: in the string `'{1,10}'` the character after the comma is `1`, which sorts before `9`, so `{1,10}` is placed before `{1,9}`.

## Remember

Recursion needs a proof of progress: what each step does and why new rows eventually run out. Do not use an outer LIMIT in place of a correct stopping design, especially when a sort, a JOIN, or another operation has to consume a lot of data.

## Further reading

[PostgreSQL 16: Recursive queries](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-RECURSIVE) · [CYCLE](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-CYCLE) · [Array comparison](https://www.postgresql.org/docs/16/functions-array.html)

## Trace a recursive query by hand

Chalkline Store needs periodic inventory checks. Before choosing a condition in Practice, draw three columns: minute in the working table, proposed next minute, and why the next minute is accepted or rejected. Start with the anchor row. When a step produces no rows, list all minutes that made it into the result and check the stopping rule.

Try another run with anchor 1, an increment of 4, and a cutoff of 13. Predict what happens when a proposed value reaches the cutoff exactly, then compare with the results run on PostgreSQL 16:

| Condition in the recursive term | Result |
| --- | --- |
| `n < 13` | 1, 5, 9, 13 |
| `n + 4 <= 13` | 1, 5, 9, 13 |
| `n <= 13` | 1, 5, 9, 13, 17 |

The `WHERE` condition tests the current row in the working table, not the row about to be produced. With `n <= 13`, the row 13 itself still passes, so it produces 17. `n < 13` rejects row 13 before adding, while `n + 4 <= 13` computes the next value, 17, first and rejects it. When the cutoff 13 lies exactly on the series, these two forms give the same result. Practice checks your reasoning about recursion. To execute the SQL, use a separate PostgreSQL session.

Then try [Raw materials for a production order](/#/practice/interviews/cl-bom-explosion). That problem carries quantity along each path. Keep one row per branch before summing quantities by raw material.

<!-- dc:exercise id="sql-advanced-recursive-cte-ex1" -->
