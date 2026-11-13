---
schema_version: 1
title: DISTINCT — Removing repeated rows
description: 'Lesson 07: DISTINCT — removing repeated rows, with examples on Chalkline Store and PostgreSQL 16.'
---

# DISTINCT — Removing repeated rows

Remember the two customers named `Alex Rivers` in Chalkline Store. If you want **a list of customers**, both need to appear. But if you only want to know **which names exist** in the data, you do not need to read `Alex Rivers` twice.

That is the situation `DISTINCT` is made for.

## 1. A plain SELECT keeps repeated values

Here are the three customers we have met:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

When you write:

```sql runnable
SELECT name
FROM customers;
```

for these three rows, the names are:

| name |
| --- |
| Alex Rivers |
| Alex Rivers |
| Customer 4 |

`Alex Rivers` appears twice because there are two different customer records. That is not a mistake. `SELECT` has not been asked to remove repeated values.

## 2. DISTINCT — Each different value appears once

To get names without repeats, add `DISTINCT` after `SELECT`:

```sql runnable
SELECT DISTINCT name
FROM customers
ORDER BY name;
```

Among the three rows we are looking at, the different names are:

| name |
| --- |
| Alex Rivers |
| Customer 4 |

`DISTINCT` keeps each `name` value once in the result. It **does not delete** any customer from the database. Customers 1 and 2 are still two separate records.

If the table has other names, they are in the list too. `DISTINCT` only removes repeated names; it does not limit the result to the two names above.

## 3. DISTINCT with several columns

Now try taking the customer ID as well:

```sql runnable
SELECT DISTINCT customer_id, name
FROM customers
ORDER BY customer_id;
```

For the three rows above, the result is:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Why are there still two `Alex Rivers` rows? Because `DISTINCT` is looking at **both `customer_id` and `name`**. The combinations `(1, Alex Rivers)` and `(2, Alex Rivers)` differ in the customer ID, so both are kept.

Compare:

| Columns chosen | Different rows among the three above |
| --- | ---: |
| `name` | 2 |
| `customer_id, name` | 3 |
| `name, email` | 2 |

**DISTINCT removes rows that repeat across all the chosen columns together**, not repeats in each column separately.

## 4. DISTINCT and NULL values

The first two customers have a NULL `email`. If you only want to see the different emails:

```sql runnable
SELECT DISTINCT email
FROM customers
ORDER BY email NULLS FIRST;
```

For the three records we are looking at, there are only two result values:

| email |
| --- |
| NULL |
| customer4@example.test |

Even though a NULL email appears in two source rows, `DISTINCT` shows a single NULL row. That does **not** mean the two customers share an email address; neither has an email recorded.

If you only want emails that have a value, add a `WHERE`:

```sql runnable
SELECT DISTINCT email
FROM customers
WHERE email IS NOT NULL
ORDER BY email;
```

`WHERE` removes the rows with a NULL email first, then `DISTINCT` removes the repeated emails that remain.

## 5. How do WHERE and DISTINCT differ?

Look at this SQL:

```sql runnable
SELECT DISTINCT name
FROM customers
WHERE email IS NULL
ORDER BY name;
```

Read it by purpose:

- `WHERE email IS NULL`: consider only the customers with no email.
- `SELECT DISTINCT name`: take the different names in that group of customers.
- `ORDER BY name`: sort the list of names.

If you consider only customers 1 and 2, the result has one name, `Alex Rivers`. `WHERE` decides **which rows qualify**, while `DISTINCT` decides **whether identical output values should repeat**.

## 6. When should you not use DISTINCT?

Suppose you are asked to count the customers. If you take the different names and count them, two customers with the same name may be counted as one. To count customers, rely on the records or on the identifier `customer_id`, not on `name` alone.

Likewise, if you are checking every order, removing repeated rows when that is not the point can hide important information.

So use `DISTINCT` only when the question really needs **different values or combinations of values**. There is no need to add it to every query.

## Summary

`DISTINCT` removes repeated rows from a query result. With one column, it takes that column's different values. With several columns, it looks at the whole combination of values. When removing repeats, identical NULLs are shown as a single NULL row.

The next lesson helps you find data more conveniently with **IN, BETWEEN and LIKE**.
