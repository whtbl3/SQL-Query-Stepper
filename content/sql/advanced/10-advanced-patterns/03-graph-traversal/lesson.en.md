---
schema_version: 1
title: "Traverse a graph and find shortest hop counts"
description: "A transit system stores each directed edge between stops"
---

# Traverse a graph and find shortest hop counts

## A destination can appear along multiple paths

A transit system stores each directed edge between stops. A reaches B and D. Both B and D reach C. C points back to A. Operations wants one row per reachable stop from A, with its minimum number of links. B and D are one link away. C is two links away even though two paths reach it.

![Both A–B–C and A–D–C generate C. The back edge C–A is blocked on both paths because A has already been visited.](/images/lessons/sql-advanced-graph-traversal.svg)

## WITH RECURSIVE and MIN

### Traverse paths, then aggregate destinations

Start with (A, 0, [A]). For each path, use its last stop as the source of the next edge. If C points back to A, test the current path before adding a row. Read all paths before taking `MIN`. Expect C twice. Because the output is by destination, `MIN`(hops) belongs in the final query.

```sql
WITH RECURSIVE edges(src, dst) AS (
  VALUES ('A', 'B'), ('A', 'D'), ('B', 'C'), ('D', 'C'), ('C', 'A')
), paths(last_stop, hops, visited) AS (
  SELECT 'A'::text, 0, ARRAY['A']::text[]
  UNION ALL
  SELECT e.dst, p.hops + 1, p.visited || e.dst
  FROM paths p JOIN edges e ON e.src = p.last_stop
  WHERE NOT (e.dst = ANY(p.visited))
)
SELECT last_stop, MIN(hops) AS distance
FROM paths GROUP BY last_stop ORDER BY last_stop;
```

Replacing `UNION ALL` with UNION still cannot promise termination if the path check is removed. Hops and path change each round, keeping full rows distinct. This example enumerates simple paths, whose count can grow fast. Production shortest-path algorithms can avoid enumerating them all. For undirected relationships, supply edges in both directions. In a bill of materials, two routes to a component can represent separate requirements. Multiply quantities along each path and sum per component rather than using `MIN`.

## WITH RECURSIVE from multiple roots

### Find connected components or prerequisite levels

If A connects to B and B to C while D is isolated, the components are {A,B,C} and {D}. Start from all accounts, including those without an edge, and traverse links in both directions. After building reachable (root, node) pairs, use MIN(root) as each node’s label. A, B and C all see the same three roots, so they share label A. D sees only itself. Starting from the edge list loses D.

For course prerequisites, edges run from prerequisite to dependent course. A has none, B requires A, and C requires both A and B. The earliest schedule puts C at level 3 along A→B→C even though A→C uses only one edge. Use maximum depth from all roots plus one. Separately check for cycles or unassigned courses. A cycle makes part of the schedule infeasible and should not quietly disappear.

Make (root, node) the entire recursive state for components. UNION now removes precisely the pairs already seen, because the recursive output adds neither depth nor path. Inspect reachable for root B before grouping. It sees A, B and C, with no route to D.

```sql
WITH RECURSIVE nodes(node) AS (VALUES ('A'), ('B'), ('C'), ('D')),
raw(src, dst) AS (VALUES ('A', 'B'), ('B', 'C')),
edges AS (
  SELECT src, dst FROM raw
  UNION
  SELECT dst, src FROM raw
), reachable(root, node) AS (
  SELECT node, node FROM nodes
  UNION
  SELECT r.root, e.dst FROM reachable r JOIN edges e ON e.src = r.node
)
SELECT node, MIN(root) AS component
FROM reachable GROUP BY node ORDER BY node;
```

Before scheduling prerequisites, check separately for a path that returns to its own root, starting from every course. Once the graph passes that check, the query below builds three levels from courses with no incoming edge. Inspect schedule before the final SELECT to see both depths for C. Adding C→A leaves no root in this sample. Compare the assigned-course count with the input to avoid treating an empty schedule as valid.

```sql
WITH RECURSIVE courses(id) AS (VALUES ('A'), ('B'), ('C')),
prereqs(required, dependent) AS (VALUES ('A', 'B'), ('A', 'C'), ('B', 'C')),
schedule(id, level_no, path) AS (
  SELECT c.id, 1, ARRAY[c.id] FROM courses c
  WHERE NOT EXISTS (SELECT 1 FROM prereqs p WHERE p.dependent = c.id)
  UNION ALL
  SELECT p.dependent, s.level_no + 1, s.path || p.dependent
  FROM schedule s JOIN prereqs p ON p.required = s.id
  WHERE NOT (p.dependent = ANY(s.path))
)
SELECT id, MAX(level_no) AS level_no FROM schedule GROUP BY id ORDER BY id;
```

To validate the graph, build reachable (src, dst) pairs as in the components example, using only the prerequisite-to-dependent direction. A src = dst pair reached after at least one edge exposes a cycle. Start from the edge list so there are no automatic self pairs.

## Trace transfer routes from one warehouse

In Practice, write down the directed edges, then build a working table with last stop, hop count, and path. Each row is one path still being explored. Keep both rows when two paths reach the same stop. Reject a proposed extension that revisits a stop on that path. Finally change the grain: group by destination and take the minimum hop count.

For an independent check, add X and the edge C→X to the teaching diagram, then use X as the root. Predict how many rows X can produce with only an incoming edge. Then try [Folders caught in a parent cycle](/#/practice/interviews/cl-folder-cycles). That task asks which stops lie on a cycle, which requires a path returning to its own starting point. The lesson’s Practice grades a trace because the course Sandbox restricts recursive queries.

<!-- dc:exercise id="sql-advanced-graph-traversal-ex1" -->
