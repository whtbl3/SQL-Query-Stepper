---
schema_version: 1
title: SELF JOIN — Relationships within one table
description: 'Lesson 05: Employees and managers, parent and child categories.'
---

# Lesson 05. SELF JOIN — Joining a table to itself

Not every relationship sits between two different tables. At Chalkline Store an employee can be managed by another employee, and a product category can have a parent category. When both roles live in the same table, we use a **SELF JOIN**.

## Employees and managers

The `employees` table has `employee_id` as its primary key, and `manager_id` refers to the `employee_id` of another employee. Some rows:

| employee_id | name | manager_id |
|---:|---|---:|
| 1 | Employee 1 | NULL |
| 2 | Employee 2 | NULL |
| 3 | Employee 3 | 2 |
| 4 | Employee 4 | 3 |
| 5 | Employee 5 | 1 |

Before running SQL, place two views of `employees` side by side. The `e` side asks “who are we looking at?” The `m` side asks “who owns this manager ID?” Both roles read the same source table.

![The employees table serves two roles. Employee 3 links to manager 2, employee 4 to manager 3, and employee 5 to manager 1.](/images/lessons/sql-self-join-roles.svg)

Trace employee 4's link. The value 3 comes from `e.manager_id` and leads to `m.employee_id`. Keep these roles in mind as you read the SQL. Employees 1 and 2 have NULL manager keys. INNER drops the unmatched rows. LEFT can retain them with NULL in the manager name.

## SELF JOIN

### Look up each employee's manager

To find the manager of employee 4, read the `manager_id` from the row called `e`. Then look for the row called `m` whose `employee_id` equals that value. PostgreSQL reads plain `JOIN` as `INNER JOIN`. The `AS` before each table alias is optional.

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 1 AND 5
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name |
|---:|---|---|
| 3 | Employee 3 | Employee 2 |
| 4 | Employee 4 | Employee 3 |
| 5 | Employee 5 | Employee 1 |

Employee 4 carries manager ID 3, so the matching row provides the name Employee 3. Employee 3 carries manager ID 2, so its lookup leads to Employee 2. Rewriting the test as `m.employee_id = e.manager_id` keeps the same pairs because it compares the same columns. Changing it to `e.employee_id = m.manager_id` asks who reports to the employee in `e`. For example, employee 3 in `e` now matches employee 4 in `m`.

The filter includes IDs 1 through 5. Only employees 3, 4, and 5 appear because they are the ones that find managers.

## Using LEFT JOIN to keep the people at the top

Keep the same five employees and change the join type. Predict the manager name for employees 1 and 2.

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
LEFT JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 1 AND 5
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name |
|---:|---|---|
| 1 | Employee 1 | NULL |
| 2 | Employee 2 | NULL |
| 3 | Employee 3 | Employee 2 |
| 4 | Employee 4 | Employee 3 |
| 5 | Employee 5 | Employee 1 |

Employees 1 and 2 have `manager_id = NULL`. LEFT JOIN preserves each employee row and fills the missing manager columns with `NULL`. The report now has five rows.

## Two levels of management

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name,
       gm.name AS managers_manager
FROM employees AS e
LEFT JOIN employees AS m ON m.employee_id = e.manager_id
LEFT JOIN employees AS gm ON gm.employee_id = m.manager_id
WHERE e.employee_id IN (4, 5)
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name | managers_manager |
|---:|---|---|---|
| 4 | Employee 4 | Employee 3 | Employee 2 |
| 5 | Employee 5 | Employee 1 | NULL |

The alias `gm` looks up the manager ID from the row already matched as `m`. Employee 4 leads to manager 3, whose manager ID leads to employee 2. Employee 5 leads to manager 1, whose manager ID is `NULL`. The second LEFT JOIN keeps employee 5 and leaves the final name `NULL`. Each additional JOIN reads one explicit level. The Advanced lesson on recursive CTEs covers hierarchies of varying depth.

## Parent and child categories

```sql runnable
SELECT c.category_id, c.name AS category_name,
       p.name AS parent_name
FROM categories AS c
LEFT JOIN categories AS p ON c.parent_category_id = p.category_id
WHERE c.category_id BETWEEN 1 AND 5
ORDER BY c.category_id;
```

| category_id | category_name | parent_name |
|---:|---|---|
| 1 | Retail | NULL |
| 2 | Home | Retail |
| 3 | Kitchen | Home |
| 4 | Outdoor | NULL |
| 5 | Sports | Outdoor |

This is a **self-referencing foreign key**, the same idea as the employee–manager relationship.

## Can a row match itself?

Try a self-contained `VALUES` example with three employees. Maya has no manager, Leo reports to Maya, and Ava reports to Leo.

```sql
WITH staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer),
           (2, 'Leo', 1), (3, 'Ava', 2)
)
SELECT e.name AS employee_name, m.name AS manager_name
FROM staff AS e
LEFT JOIN staff AS m ON m.employee_id = e.manager_id
ORDER BY e.employee_id;
```

This gives Maya–NULL, Leo–Maya, and Ava–Leo. Set Ava's manager ID to 3 in this sample and the join returns Ava–Ava. A self-referencing foreign key only checks that a referenced ID exists. Chalkline Store adds a separate `CHECK (manager_id <> employee_id)` to prevent an employee from being their own direct manager.

## Summary

SELF JOIN is a way of using JOIN, not a keyword of its own. Choose aliases for the two roles, and use LEFT JOIN when you want to keep the rows with no parent or no manager.
