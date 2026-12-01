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

Try selecting the names:

```sql runnable
SELECT name
FROM customers;
```

For these three rows, the names are:

| name |
| --- |
| Alex Rivers |
| Alex Rivers |
| Customer 4 |

When you write plain `SELECT name`, PostgreSQL defaults to `SELECT ALL name`. Records 1 and 2 each contribute an `Alex Rivers` row, so the sample yields three name rows.

## 2. DISTINCT — Each different value appears once

Put the three input names next to the list you want to see. The first two have the same `name` value even though they come from separate records.

![Two Alex Rivers values collapse to one output row. Customer 4 contributes one row.](/images/lessons/sql-distinct-values.svg)

Both Alex Rivers links lead to one output row because `SELECT DISTINCT name` compares only the name. Add `customer_id` and both different pairs survive.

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

### The sort key for the name list

`ORDER BY name` sorts by the selected name. Try keeping only the name in the output and changing the sort key to customer ID.

```sql
SELECT DISTINCT name
FROM customers
ORDER BY customer_id;
```

PostgreSQL 16 reports `for SELECT DISTINCT, ORDER BY expressions must appear in select list`. The combined `Alex Rivers` row comes from two different IDs, 1 and 2. To sort by ID, include it in the `SELECT` list. This also changes the combination being compared, so the two Alex accounts get separate rows.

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

When removing duplicates, `DISTINCT` treats two `NULL` cells in the same column as equivalent. In the email-only list, the two missing values in the sample become a single `NULL` row. As in the `WHERE` lesson, the comparison `NULL = NULL` still gives `UNKNOWN`.

Keep `email` and add `name`. Predict how many rows the two Alex accounts contribute when both the name and email are compared.

```sql runnable
SELECT DISTINCT name, email
FROM customers
ORDER BY name, email;
```

| name | email |
| --- | --- |
| Alex Rivers | NULL |
| Customer 4 | customer4@example.test |

The Alex rows merge because their names match and both email cells are `NULL`. Now replace `name` with `customer_id`.

```sql runnable
SELECT DISTINCT customer_id, email
FROM customers
ORDER BY customer_id;
```

| customer_id | email |
| ---: | --- |
| 1 | NULL |
| 2 | NULL |
| 4 | customer4@example.test |

The two missing email cells are still equivalent for duplicate removal. ID 1 differs from ID 2, so both combinations survive. Two rows with `NULL` in the same column merge only if the other columns match too.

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

Follow all three sample accounts. The table describes what each part of the query does.

| Step | Rows or values remaining in the sample |
| --- | --- |
| `FROM customers` reads the accounts | IDs 1, 2, 4 |
| `WHERE email IS NULL` filters them | IDs 1, 2. Account 4 has an email and drops out. |
| Project the `name` column | Two `Alex Rivers` rows |
| `DISTINCT` removes duplicates | One `Alex Rivers` row |
| `ORDER BY name` sorts the list | One `Alex Rivers` row |

Omit `WHERE` and all three sample accounts pass through the filter step. After removing duplicates, the list includes both `Alex Rivers` and `Customer 4`. Omit `ORDER BY` from that version and both names remain, but PostgreSQL gives no guarantee about their order.

## 6. When should you not use DISTINCT?

Suppose you are asked to count the customers. If you take the different names and count them, two customers with the same name may be counted as one. To count customers, rely on the records or on the identifier `customer_id`, not on `name` alone.

Likewise, if you are checking every order, removing repeated rows when that is not the point can hide important information.

So use `DISTINCT` only when the question really needs **different values or combinations of values**. There is no need to add it to every query.

If the goal is to list the cities that have customers, one row per `city` value fits the request. When rows look repeated, check whether they represent the same thing or two different things with some matching attributes. In the `JOIN` chapter, an incorrect join condition can produce extra rows and distort a calculation. In that case, fix the join condition first.

## Summary

`DISTINCT` keeps one row for each selected combination of values. When comparing two rows for duplicate removal, it treats `NULL` cells in the same column as equivalent and compares the other columns too.

The next lesson helps you find data more conveniently with **IN, BETWEEN and LIKE**.
