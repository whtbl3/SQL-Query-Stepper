---
schema_version: 1
title: GROUP BY and HAVING
description: 'Lesson 11: GROUP BY and HAVING, with examples on Chalkline Store and PostgreSQL 16.'
---

# GROUP BY and HAVING — Aggregating data by group

In Lesson 10 you counted the total number of orders with `COUNT(*)`. But the question “**how many orders has each customer placed?**” needs a different result: each customer needs a count of their own.

To get it, we need to **group the orders by customer**. In SQL, the keyword for grouping data is `GROUP BY`.

## 1. GROUP BY — Gathering rows with the same value

Look at six orders in Chalkline Store:

| order_id | customer_id |
| ---: | ---: |
| 7 | NULL |
| 8 | 1 |
| 9 | 1 |
| 10 | 1 |
| 11 | 1 |
| 12 | 1 |

Five orders carry `customer_id = 1`, and one order has no customer ID.

To have PostgreSQL count the orders in each group:

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_id BETWEEN 7 AND 12
GROUP BY customer_id
ORDER BY customer_id NULLS LAST;
```

The result:

| customer_id | order_count |
| ---: | ---: |
| 1 | 5 |
| NULL | 1 |

Read it part by part:

- `FROM orders`: take the order data.
- `WHERE order_id BETWEEN 7 AND 12`: consider only the six orders above.
- `GROUP BY customer_id`: gather the orders that have the same customer ID.
- `COUNT(*) AS order_count`: count the orders in each group.

Before grouping, we have six order rows. After grouping, the result has two rows, each standing for **one group**.

## 2. What does the NULL group mean?

Order 7 has a NULL `customer_id`. PostgreSQL puts it in the NULL group.

If many orders had a NULL `customer_id`, they would all be counted together in that group. But that **does not mean** they were all placed by the same walk-in customer. It only means those orders have no registered customer ID recorded.

That is why you need to understand what each group stands for before interpreting the result.

## 3. WHERE — Filtering rows before grouping

Suppose you only want statistics for orders that have a registered customer ID.

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_id BETWEEN 7 AND 12
  AND customer_id IS NOT NULL
GROUP BY customer_id;
```

The result:

| customer_id | order_count |
| ---: | ---: |
| 1 | 5 |

`WHERE customer_id IS NOT NULL` removes order 7 **before** the GROUP BY runs. So the NULL group no longer appears.

You learned that `WHERE` filters rows. Here it does exactly the same job; the difference is that the rows it keeps go on to be grouped.

## 4. HAVING — Filtering groups after calculating

Now a manager wants the registered customers with **at least three orders**.

We need to count each customer's orders first, then keep the groups whose count is 3 or more.

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_id BETWEEN 7 AND 12
  AND customer_id IS NOT NULL
GROUP BY customer_id
HAVING COUNT(*) >= 3;
```

The result:

| customer_id | order_count |
| ---: | ---: |
| 1 | 5 |

The keyword `HAVING` checks **each group's result**. Here, customer 1's group has five orders, so it meets `COUNT(*) >= 3`.

You cannot write `WHERE COUNT(*) >= 3` in the same query, because logically `WHERE` is processed before the per-group counts exist.

Compare the two clauses:

| Clause | What it filters | Example |
| --- | --- | --- |
| `WHERE` | Rows, before grouping | `customer_id IS NOT NULL` |
| `HAVING` | Groups, after calculating | `COUNT(*) >= 3` |

A query can use both `WHERE` and `HAVING`, because they do two different jobs.

## 5. Why can't you take any detail column with GROUP BY?

Consider this SQL:

```sql
SELECT customer_id, order_id, COUNT(*)
FROM orders
GROUP BY customer_id;
```

Customer 1's group holds several order IDs: 8, 9, 10, 11 and 12. If the result shows **only one row for customer 1**, which ID should the `order_id` column take?

The query gives PostgreSQL no valid rule for choosing, so it reports an error. With `GROUP BY`, select the grouping columns, or use an aggregate function for the other values.

If you want the **smallest** order ID in each group, say so:

```sql runnable
SELECT customer_id, MIN(order_id) AS smallest_order_id
FROM orders
WHERE order_id BETWEEN 7 AND 12
GROUP BY customer_id
ORDER BY customer_id NULLS LAST;
```

Note that the smallest order ID is not necessarily the earliest order in time. To find the earliest order, you need to rely on suitable time data.

## 6. GROUP BY several columns

We can also group by **a combination of several columns**. For example, counting the customers who share a name and an email:

```sql runnable
SELECT name, email, COUNT(*) AS customer_count
FROM customers
WHERE customer_id IN (1, 2, 4)
GROUP BY name, email
ORDER BY name, email NULLS LAST;
```

For these three customers:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

The result:

| name | email | customer_count |
| --- | --- | ---: |
| Alex Rivers | NULL | 2 |
| Customer 4 | customer4@example.test | 1 |

The first two customers fall into the same **name–email** group, since both the name and the email match in the way GROUP BY treats NULL. Their customer IDs differ, though, so you cannot conclude they are the same person.

Whatever columns you group by, **each result row stands for one value, or one combination of values, of those columns**.

## 7. Combining GROUP BY, HAVING and ORDER BY

Suppose a manager wants the customers with at least two orders, with the busiest customers first:

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY order_count DESC, customer_id ASC;
```

The SQL does three things:

1. Groups the orders by `customer_id` and counts each group's orders.
2. Keeps only the groups with at least two orders.
3. Sorts by number of orders descending; when tied, by customer ID ascending.

This result shows **the number of orders per customer**, not total revenue. A customer with many orders does not necessarily spend more than one with few.

## 8. Grouping products by price

`GROUP BY` is not only for customers or orders. You can also ask: “Which price points have two or more products?”

```sql runnable
SELECT unit_price, COUNT(*) AS product_count
FROM products
GROUP BY unit_price
HAVING COUNT(*) >= 2
ORDER BY unit_price DESC;
```

Each result row stands for **one price point**, and `product_count` tells how many products have that price. To report by category instead, we could group by the category ID `category_id` rather than the price.

## Summary

`GROUP BY` gathers rows with the same grouping value so you can calculate with `COUNT`, `SUM`, `AVG`, `MIN` or `MAX`. `WHERE` filters rows **before grouping**, while `HAVING` filters **groups after calculating**.

When you write an aggregate query, ask yourself: **“What does each row of the result stand for?”** Being able to answer that helps you choose the right grouping columns and avoid misreading a report.

In the next lessons we will learn **JOIN**, to combine data from several tables.
