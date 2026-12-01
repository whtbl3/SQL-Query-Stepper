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

`NOT IN` negates the result of `IN`. To see what happens when the list includes `NULL`, keep IDs 1 and 4 and add a missing ID. Use `VALUES` to make three test rows with a column called `x`. Put the tests in `SELECT` to see the results that a `WHERE` filter would discard.

```sql runnable
SELECT x, x IN (1, NULL) AS in_list, x NOT IN (1, NULL) AS not_in_list
FROM (VALUES (1), (4), (NULL)) AS sample(x)
ORDER BY x NULLS LAST;
```

| x | in_list | not_in_list |
| ---: | --- | --- |
| 1 | TRUE | FALSE |
| 4 | NULL | NULL |
| NULL | NULL | NULL |

Read `x IN (1, NULL)` as `x = 1 OR x = NULL`. Comparing with `NULL` gives `UNKNOWN`, which appears as `NULL` in the two result columns. For ID 1, `TRUE OR UNKNOWN` gives `TRUE`, so its negation is `FALSE`. For ID 4, `FALSE OR UNKNOWN` gives `UNKNOWN`. For the missing ID, both comparisons give `UNKNOWN`. Negating `UNKNOWN` still gives `UNKNOWN`.

`WHERE` keeps only rows for which the condition is `TRUE`. So `WHERE x IN (1, NULL)` keeps ID 1, and `WHERE x NOT IN (1, NULL)` drops all three test rows. To check for missing data, use `IS NULL` or `IS NOT NULL`, as in Lesson 05.

## 2. BETWEEN — Searching a range

Suppose a manager wants to see products priced from 20 to 50, **including both 20 and 50**. Before running the query, predict whether both products priced at 20 and 50 will appear.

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

If the request is “at least 20 and below 50”, change the price condition to `unit_price >= 20 AND unit_price < 50`. Only product 4, at exactly 50, drops out. Product 6, at 20, still qualifies.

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

`LIKE` matches the pattern against the **whole string**. The `%` wildcard matches **zero or more characters**. So `'Alex%'` finds names that start with `Alex`, however long the rest is.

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

Among the customers at the top of the lesson, `customer4@example.test` gives `TRUE`. The two `NULL` emails give `UNKNOWN`, so `WHERE` drops both rows. This pattern only checks the end of the email address.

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

`ILIKE` is a PostgreSQL extension. It matches case-insensitively according to the rules of the active locale, the language setting used for the comparison.

### Read the pattern against each string

Predict two rows before running the query. If `%` can match zero characters, does `A` pass `A%`? If `LIKE` checks the whole string, which pattern finds the `A` in `BA`?

```sql runnable
SELECT sample_text,
       sample_text LIKE 'A%' AS starts_with_a,
       sample_text LIKE 'A_' AS a_plus_one,
       sample_text LIKE '%A%' AS contains_a,
       sample_text ILIKE 'A%' AS starts_with_a_ignore_case
FROM (VALUES (1, 'A'), (2, 'AB'), (3, 'ABC'),
             (4, 'BA'), (5, 'aB'), (6, NULL)) AS sample(pos, sample_text)
ORDER BY pos;
```

| sample_text | starts_with_a | a_plus_one | contains_a | starts_with_a_ignore_case |
| --- | --- | --- | --- | --- |
| A | TRUE | FALSE | TRUE | TRUE |
| AB | TRUE | TRUE | TRUE | TRUE |
| ABC | TRUE | FALSE | TRUE | TRUE |
| BA | FALSE | FALSE | TRUE | FALSE |
| aB | FALSE | FALSE | FALSE | TRUE |
| NULL | NULL | NULL | NULL | NULL |

In `A%`, the wildcard matches the empty ending of `A`, the `B` in `AB`, and the `BC` in `ABC`. The pattern `A_` fits only `AB` because it needs exactly one character after `A`. To find the `A` in `BA`, use `%A%` so the first wildcard can match `B` and the last matches the empty ending. The string `aB` gives `TRUE` only in the `ILIKE` column. A `NULL` input gives `UNKNOWN` for all four tests.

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

### Turn a shortlist into the rows to open

Stay with the products table. The team has shortlisted IDs 2, 3, 4 and 12. It needs to open only products priced at least 30 and below 50 and belonging to the SKU-00x range. The product ID sets the shortlist, the price sets the budget, and the SKU pattern checks the format. Before putting all three tests in `WHERE`, keep the four candidates and show the other tests in `SELECT` so we can see each decision.

```sql runnable
SELECT product_id, sku, unit_price,
       unit_price >= 30 AND unit_price < 50 AS in_budget,
       sku LIKE 'SKU-00_' AS early_sku
FROM products
WHERE product_id IN (2, 3, 4, 12)
ORDER BY product_id;
```

| product_id | sku | unit_price | in_budget | early_sku |
| ---: | --- | ---: | --- | --- |
| 2 | SKU-002 | 30.00 | true | true |
| 3 | SKU-003 | 40.00 | true | true |
| 4 | SKU-004 | 50.00 | false | true |
| 12 | SKU-012 | 30.00 | true | false |

Product 4 has the right SKU but sits on the excluded price boundary. Product 12 has the same price as product 2 but a different digit in the SKU. Requiring both tests leaves products 2 and 3.

`AS` names the output columns `in_budget` and `early_sku`. At the same query level, `WHERE` filters rows before `SELECT` creates those columns. Use the original expressions and join them to the ID test with `AND`.

```sql runnable
SELECT product_id, sku, unit_price
FROM products
WHERE product_id IN (2, 3, 4, 12)
  AND unit_price >= 30 AND unit_price < 50
  AND sku LIKE 'SKU-00_'
ORDER BY product_id;
```

| product_id | sku | unit_price |
| ---: | --- | ---: |
| 2 | SKU-002 | 30.00 |
| 3 | SKU-003 | 40.00 |

With an imported name or SKU, a leading space can also make a pattern miss. The next lesson shows how to inspect and transform that value.

## Summary

Use `IN` to search a list of values, `BETWEEN` to filter a range that includes both ends, `LIKE` to match a character pattern, and `ILIKE` to search without case in PostgreSQL. Choosing the right tool makes SQL easier to read and conditions harder to get wrong.

In Lesson 09 we will learn to **process and transform values right inside SELECT** with SQL functions.
