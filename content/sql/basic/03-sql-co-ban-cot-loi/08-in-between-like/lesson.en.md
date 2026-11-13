---
schema_version: 1
title: IN, BETWEEN and LIKE
description: 'Lesson 08: IN, BETWEEN and LIKE, with examples on Chalkline Store and PostgreSQL 16.'
---

# IN, BETWEEN and LIKE — More flexible searching

In Lesson 05 we used `WHERE` to filter by a condition. But sometimes the question is not “is the price above 40?” but “is the customer ID in this list?”, “is the price within this range?” or “does the name start with Alex?”.

The three tools `IN`, `BETWEEN` and `LIKE` let you write those conditions briefly and readably.

## 1. IN — Searching a list

Look at some customers:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

To find the customers with ID 1 or 4, you already know how to use `OR`:

```sql
WHERE customer_id = 1 OR customer_id = 4
```

With `IN`, we can write it more briefly:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE customer_id IN (1, 4)
ORDER BY customer_id;
```

The result:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 4 | Customer 4 |

`IN (1, 4)` means the customer ID equals **one of the listed values**. It does not mean every number from 1 to 4.

To exclude customers with ID 1 or 2, use `NOT IN`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE customer_id NOT IN (1, 2)
ORDER BY customer_id;
```

`NOT IN` picks the IDs that are not in the list. When you use it, make sure the list contains no NULL; a NULL can make the comparison's result unknown. To check for missing data, use `IS NULL` or `IS NOT NULL`, as in Lesson 05.

## 2. BETWEEN — Searching a range

Suppose a manager wants to see products priced from 20 to 50, **including both 20 and 50**.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id <= 6
  AND unit_price BETWEEN 20 AND 50
ORDER BY unit_price, product_id;
```

Among the first six products we studied, the matching rows are:

| product_id | unit_price |
| ---: | ---: |
| 6 | 20.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |

`BETWEEN 20 AND 50` is the same as:

```sql
unit_price >= 20 AND unit_price <= 50
```

Notice that the product priced `50.00` is still picked. **BETWEEN includes both ends of the range.**

If the request is “from 20 up to, but *not including*, 50”, write `unit_price >= 20 AND unit_price < 50`, since the price 50 must now be left out.

`NOT BETWEEN 20 AND 50` picks the prices outside that range, for known numeric values.

With dates and times you need more care: midnight at the start of a day does not stand for every moment of that day. We will look closely at filtering time data in later lessons.

## 3. LIKE — Searching by part of a text

Suppose you remember that a customer's name starts with `Alex`, but not the full name.

The condition `name = 'Alex'` only matches a name that is exactly `Alex`, not `Alex Rivers`. We use `LIKE`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE name LIKE 'Alex%'
ORDER BY customer_id;
```

The result:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |

In `LIKE`, `%` stands for **zero or more characters**. So `'Alex%'` finds names that start with `Alex`, however long the rest is.

Some common patterns:

| Pattern | Finds |
| --- | --- |
| `'Alex%'` | Starts with `Alex` |
| `'%Rivers'` | Ends with `Rivers` |
| `'%Riv%'` | Contains `Riv` anywhere |
| `'Alex _ivers'` | Exactly one character between `Alex ` and `ivers` |

`_` stands for **exactly one character**, unlike `%`, which can stand for zero, one or many.

Another example is finding the emails that end in `@example.test`:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email LIKE '%@example.test'
ORDER BY customer_id;
```

Among the customers at the top of the lesson, `customer4@example.test` matches, while a NULL email does not match the pattern. `LIKE` finds strings by pattern, but it does not check whether an email address is valid.

## 4. ILIKE — Ignoring upper and lower case

In PostgreSQL, a plain `LIKE` is case-sensitive. The pattern `'alex%'` does not match the name `Alex Rivers` in a normal match.

To search without caring about upper or lower case, use `ILIKE`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE name ILIKE 'alex%'
ORDER BY customer_id;
```

Now `Alex Rivers` is found. However, `ILIKE` **does not remove spaces at the start or end of a name**. To handle spaces, you will learn the `TRIM` function in Lesson 09.

`ILIKE` is a PostgreSQL extension; other SQL databases may have their own way of searching without case.

## 5. Combining conditions

Now find the customers with ID 1, 2 or 4 **whose name also** starts with `Alex`:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND name LIKE 'Alex%'
ORDER BY customer_id;
```

The result:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Customer 4 is in the list of chosen IDs, but its name does not start with `Alex`, so it does not appear.

When reading this SQL, remember: `IN` checks the list, `LIKE` checks the name pattern, and `AND` requires both conditions to hold.

## Summary

Use `IN` to search a list of values, `BETWEEN` to filter a range that includes both ends, `LIKE` to match a character pattern, and `ILIKE` to search without case in PostgreSQL. Choosing the right tool makes SQL easier to read and conditions harder to get wrong.

In Lesson 09 we will learn to **process and transform values right inside SELECT** with SQL functions.
