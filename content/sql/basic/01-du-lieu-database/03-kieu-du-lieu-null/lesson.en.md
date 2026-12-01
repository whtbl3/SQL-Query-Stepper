---
schema_version: 1
title: Data types and NULL
description: 'Lesson 03: Data types and NULL, with examples on Chalkline Store and PostgreSQL 16.'
---

# Data types and NULL

In the lesson on keys, order 8 led to customer 1, and guest order 7 had `NULL` in its `customer_id` cell. An employee needs to know which order arrived first and which accounts have no email address. Those questions reveal two things a column's structure must tell us. PostgreSQL needs to know how to handle a value that is present. The reader also needs to know what happens when a value is absent.

## What can we do with a value of this type?

Keep the four orders from the previous lessons and read one more column, `ordered_at`. Each row still represents one order. The timestamps below are shown in UTC, a common reference for comparing times.

| order_id | customer_id | ordered_at |
| ---: | ---: | --- |
| 1 | 2 | 2024-01-15 10:00+00 |
| 7 | NULL | 2024-04-10 09:00+00 |
| 8 | 1 | 2024-04-10 10:00+00 |
| 9 | 1 | 2024-04-11 10:00+00 |

Both `order_id` and `customer_id` are integers. When we read order 8, we use 1 to find a matching ID in the customer table. Adding IDs 1 and 2 to get 3 tells us nothing about the two people. The `quantity` column is also an integer, and adding quantities tells us how many items were purchased. A **data type** determines the form of a value and the SQL operations that apply to it. The column's meaning tells us which operations answer a business question.

Try two operations with values that look like the same digits. Predict a row with a numeric sum of 30 and the string `1020`. Single quotes tell PostgreSQL that the second operation uses text. The `||` operator joins the two strings, and `AS` names the result columns so we can read them clearly.

```sql runnable
SELECT 10 + 20 AS numeric_sum,
       '10' || '20' AS joined_text;
```

| numeric_sum | joined_text |
| ---: | --- |
| 30 | 1020 |

### Choose an integer range and preserve the digits of a price

All three integer types store values without a fractional part. Their range is what matters when choosing a column type. A counter needs to reach 40,000. Use the table to pick the type with the smallest range that still holds that value.

| Type | Range |
| --- | --- |
| `SMALLINT` | −32,768 to 32,767 |
| `INTEGER` | −2,147,483,648 to 2,147,483,647 |
| `BIGINT` | −9,223,372,036,854,775,808 to 9,223,372,036,854,775,807 |

`SMALLINT` only reaches 32,767, so `INTEGER` is the smallest type in the table that holds 40,000. PostgreSQL raises an error when a write exceeds the column type's range. Chalkline Store also uses `INTEGER` for customer IDs. IDs expected to reach three billion would require `BIGINT`. For a price of 12.50, all three integer types lack room for the fractional part.

The list-price column `products.unit_price` uses `NUMERIC(12,2)`. The declared **precision** of 12 is the total number of digits. The **scale** of 2 reserves two places for fractional digits. That leaves up to ten digits to the left of the decimal point and two to its right. The sign and decimal point are not digits. When you convert a value with extra fractional digits to a scale of 2, PostgreSQL rounds it to two places. If the integer part then exceeds the allowed range, the conversion fails.

Products 1 and 2 have list prices of 75.00 and 30.00. Predict their sum of 105.00. To see the effect of scale separately, try an illustrative value of 12.345. The statement uses `CAST(... AS type)` to ask PostgreSQL to convert each supplied value to the named type. The type conversion lesson returns to this syntax in more detail.

```sql runnable
SELECT CAST(75.00 AS NUMERIC(12,2)) + CAST(30.00 AS NUMERIC(12,2)) AS list_price_sum,
       CAST(12.345 AS NUMERIC(5,2)) AS rounded_price;
```

| list_price_sum | rounded_price |
| ---: | ---: |
| 105.00 | 12.35 |

Keep the sample price 12.345. Predict what happens if you leave out the scale, then if you leave out both arguments. Compare the three declarations below.

```sql runnable
SELECT CAST(12.345 AS NUMERIC(5,2)) AS two_places,
       CAST(12.345 AS NUMERIC(5)) AS zero_places,
       CAST(12.345 AS NUMERIC) AS no_fixed_scale;
```

| two_places | zero_places | no_fixed_scale |
| ---: | ---: | ---: |
| 12.35 | 12 | 12.345 |

`NUMERIC(5)` defaults to scale 0, so it rounds the price to a whole number. Plain `NUMERIC` imposes no declared scale, so it keeps 12.345. Now predict what happens to 999.995 with `NUMERIC(5,2)`. PostgreSQL rounds first, to 1000.00. The integer part now has four digits, exceeding the limit of three, so the conversion raises an error.

Floating-point types such as `REAL` and `DOUBLE PRECISION` approximate many decimal values. `NUMERIC` suits calculations that need exact decimal arithmetic, with the scale and rounding rules chosen for the calculation. The type still accepts negative values. Chalkline Store enforces nonnegative list prices with a separate `CHECK` constraint.

### When digits are text and when a date needs a time

Customer names and emails use `TEXT`, which holds strings of varying lengths. `VARCHAR(n)` also stores strings and limits them to `n` characters. The product `sku` uses `VARCHAR(40)`. Plain `VARCHAR` sets no declared length limit. Would you store the phone number `'0123'` as text or as an integer? Converting it to an integer gives 123. A text type preserves the leading zero and can also hold a plus sign.

Look again at orders 7 and 8. Both fell on 2024-04-10 in UTC, one at 09:00 and the other at 10:00. Storing the date alone would lose the information needed to tell which arrived first. The account's `customers.joined_on` serves a calendar-day purpose and does not need a time.

| Type | Question it helps answer | Example |
| --- | --- | --- |
| `DATE` | On what calendar day did the customer join? | 2020-01-01 |
| `TIMESTAMP` without time zone | What local date and time does the schedule show? | 2024-04-10 10:00:00 |
| `TIMESTAMPTZ` | At what instant did the event occur? | 2024-04-10 10:00:00+00 |
| `BOOLEAN` | Is the account active? | TRUE |

In PostgreSQL 16, writing `TIMESTAMP` by itself means `TIMESTAMP WITHOUT TIME ZONE`. The value `2024-04-10 10:00` holds a date and a clock reading, as on a store's opening schedule. To identify an instant, `orders.ordered_at` uses `TIMESTAMPTZ`. When an input contains only a date and time, PostgreSQL interprets it using `TimeZone`, the writing session's time zone. Try the same input, `2024-04-10 10:00`, in two sessions and compare the instants in UTC.

| `TimeZone` when reading the input | How 10:00 is interpreted as `TIMESTAMPTZ` | Instant in UTC |
| --- | --- | --- |
| `UTC` | 2024-04-10 10:00+00 | 2024-04-10 10:00+00 |
| `Asia/Ho_Chi_Minh` | 2024-04-10 10:00+07 | 2024-04-10 03:00+00 |

When reading order 8's **stored instant**, the reading session's `TimeZone` determines the display. These two sessions show `2024-04-10 10:00+00` and `2024-04-10 17:00+07` respectively. Those are the same instant. The stored value carries no original time-zone label.

`BOOLEAN` has two known values, `TRUE` and `FALSE`. In a column that allows missing values, `NULL` represents the unknown state. The sample's `customers.is_active` column requires a value. An order can have several statuses, such as placed, shipped and cancelled, so it needs a representation with enough choices.

These types describe what to do **when a value is present**. Go back to the integer `customer_id` on order 7. There is no number to compare with the IDs in the customer table. Handling that case starts with distinguishing a value such as zero from a cell with no value.

## What does NULL say is missing?

`NULL` means there is no known value in the current cell. Order 7 is still a valid order. To see the difference between a missing cell value and a missing row, look up IDs 1 and 999 in `customers` as we did in the first lesson.

| ID to look up | Rows returned | Result |
| ---: | ---: | --- |
| 1 | 1 | `(1, Alex Rivers, NULL)` |
| 999 | 0 | No row to read |

| State | Meaning in the example |
| --- | --- |
| `NULL` | There is no known value, as with the email for account 1 |
| `''` | There is a string of zero characters |
| `0` | There is a numeric zero, as with the price of a free sample product |
| `FALSE` | There is a false logical value |
| No rows returned | No record matches the lookup condition |

Suppose an import contains a missing name, a name supplied as the string `''`, an item with zero units in stock and an account with an active flag of `FALSE`. We can use `IS NULL` on each value to ask whether it is missing. Predict which column will return TRUE. We write the values directly here, so the `SELECT` can run without `FROM`.

```sql runnable
SELECT NULL IS NULL AS missing,
       '' IS NULL AS empty_text_is_missing,
       0 IS NULL AS zero_is_missing,
       FALSE IS NULL AS false_is_missing;
```

| missing | empty_text_is_missing | zero_is_missing | false_is_missing |
| --- | --- | --- | --- |
| true | false | false | false |

A stock count of zero can trigger an out-of-stock alert. A missing count needs to be checked. Filling in zero in both cases would make the report say we are out of stock even where we have no count yet.

An ordinary column allows `NULL` by default. A `NOT NULL` constraint requires a value, as on the account ID in `customers` or the list price. When an insert leaves out a column, PostgreSQL uses the column's `DEFAULT` value. If there is no declared `DEFAULT`, PostgreSQL uses `NULL` and then checks the constraints. The sample's `customers.email` allows `NULL` and has no `DEFAULT`, so we can leave out the email when creating an account.

The email column also has a `CHECK` constraint with the condition `btrim(email) <> '' AND email = lower(btrim(email))`. Here `btrim` removes spaces at both ends. `lower` converts letters to lowercase. The two tests require the trimmed email to contain something, and the original email to match the trimmed lowercase version.

Evaluate the functions from the inside out. When the email is missing, `btrim(NULL)` returns `NULL`, and `lower(NULL)` returns `NULL` as well. For an empty string, `btrim('')` returns `''`, and `lower('')` also returns `''`. Substitute those values into the two comparisons and predict the result of `AND`. Comparing with `NULL` gives `UNKNOWN`.

| Email input | Test for a nonempty string | Test for equality | Result of `AND` |
| --- | --- | --- | --- |
| `NULL` | `NULL <> ''` → `UNKNOWN` | `NULL = NULL` → `UNKNOWN` | Two `UNKNOWN` results → `UNKNOWN` |
| `''` | `'' <> ''` → `FALSE` | `'' = ''` → `TRUE` | `FALSE` and `TRUE` → `FALSE` |

`CHECK` only rejects a `FALSE` result. An email value of `NULL` therefore passes this constraint, and an empty string is rejected. Next we use the same three states to decide which rows pass a filter.

## How do we check for an email that is missing?

We want to find accounts without an email among accounts 1, 2 and 4. Look back at the customers table. Predict two rows, for accounts 1 and 2. If you are used to finding an ID with equals, `email = NULL` might seem like the natural test. Before using it to filter, display the result of each check on every row.

In the test query, `FROM customers` selects the table and `IN (1, 2, 4)` keeps the three IDs we want to compare. `AS` labels the two checks and `ORDER BY customer_id` displays the results in ID order. The checks appear among the selected columns so we can read both results for all three rows. PostgreSQL 16 defaults to `transform_null_equals = off`, so the test written with `=` remains an equality comparison.

```sql runnable
SELECT customer_id, email,
       email = NULL AS equals_null,
       email IS NULL AS is_missing
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

| customer_id | email | equals_null | is_missing |
| ---: | --- | --- | --- |
| 1 | NULL | NULL | true |
| 2 | NULL | NULL | true |
| 4 | customer4@example.test | NULL | false |

Read `equals_null` first. For customer 1, we are asking whether an unknown address equals an unknown value. PostgreSQL cannot conclude that they are equal or different. The condition is **UNKNOWN**, displayed as `NULL`. For customer 4, we know the value on the left, but the right-hand side is still missing. The result stays UNKNOWN. `IS NULL` asks whether the value is absent. It returns TRUE for 1 and 2 and FALSE for 4. An empty string and the number zero also produce FALSE under that test because each is a value.

Use the three truth states to predict a specific email filter. Evaluate `email = 'customer4@example.test'`, then read the `WHERE` decision in the last column.

| Email value | Predicate result | Passes WHERE |
| --- | --- | --- |
| `customer4@example.test` | TRUE | Yes |
| A different known address | FALSE | No |
| `NULL` | UNKNOWN | No |

Both of the bottom rows are dropped because `WHERE` needs TRUE. Look back at the email `CHECK` table. On a write, `CHECK` accepts UNKNOWN. On a read, `WHERE` drops a row when the filter evaluates to UNKNOWN. Change the question to finding missing emails and `IS NULL` makes only the bottom row pass.

Now move the check into `WHERE`. It keeps only rows whose condition is TRUE. `AND` requires each row to belong to the group of three IDs and to pass the email check. When the email comparison is always UNKNOWN, no row in the group has an overall condition of TRUE. Run the tempting equality version and compare the result against the prediction of **zero rows**.

```sql runnable
SELECT customer_id
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND email = NULL
ORDER BY customer_id;
```

Keep the same three IDs and replace the email check with `IS NULL`. The filter now asks the question we intended.

```sql runnable
SELECT customer_id, email
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND email IS NULL
ORDER BY customer_id;
```

| customer_id | email |
| ---: | --- |
| 1 | NULL |
| 2 | NULL |

If you need accounts **with** an email, predict which condition to change. `IS NOT NULL` keeps present values and returns account 4 in this sample. It confirms only that an address is recorded. Checking whether it can receive mail takes another step.

```sql runnable
SELECT customer_id, email
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND email IS NOT NULL
ORDER BY customer_id;
```

| customer_id | email |
| ---: | --- |
| 4 | customer4@example.test |

Transfer the question to guest orders. Which table would you read and which column would you check for an absent value? Among the four orders we have seen, order 7 is the only row without a customer ID. Comparing to zero would look for an actual ID of zero, rather than a missing value. The SELECT and FROM lesson will let you choose the source table and the columns to return. What you now know about types and `NULL` helps you decide how to read or filter each column after that.
