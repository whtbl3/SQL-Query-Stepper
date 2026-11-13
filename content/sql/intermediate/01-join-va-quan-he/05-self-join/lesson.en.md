---
schema_version: 1
title: SELF JOIN — Relationships within one table
description: 'Lesson 05: Employees and managers, parent and child categories.'
---

# Lesson 05. SELF JOIN — Joining a table to itself

Not every relationship sits between two different tables. At Chalkline Store an employee can be managed by another employee, and a product category can have a parent category. When both roles live in the same table, we use a **SELF JOIN**.

## 1. Employees and managers

The `employees` table has `employee_id` as its primary key, and `manager_id` refers to the `employee_id` of another employee. Some rows:

| employee_id | name | manager_id |
|---:|---|---:|
| 1 | Employee 1 | NULL |
| 2 | Employee 2 | NULL |
| 3 | Employee 3 | 2 |
| 4 | Employee 4 | 3 |
| 5 | Employee 5 | 1 |

## 2. An INNER JOIN on the same table

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 3 AND 5
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name |
|---:|---|---|
| 3 | Employee 3 | Employee 2 |
| 4 | Employee 4 | Employee 3 |
| 5 | Employee 5 | Employee 1 |

`e` is the employee in question and `m` is the manager. Both use the employees table, but the two aliases stand for **two roles**, so you must write `e.name` and `m.name` explicitly.

## 3. Using LEFT JOIN to keep the people at the top

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
LEFT JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 1 AND 5
ORDER BY e.employee_id;
```

Employees 1 and 2 have `manager_id=NULL`; LEFT JOIN keeps them with `manager_name=NULL`. That is right for a request to see every employee.

## 4. Two levels of management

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

This ordinary query goes through **two levels** because we wrote two JOINs. It does not search the organisation tree to any depth on its own.

## 5. Parent and child categories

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

## Summary

SELF JOIN is a way of using JOIN, not a keyword of its own. Choose aliases for the two roles, and use LEFT JOIN when you want to keep the rows with no parent or no manager.
