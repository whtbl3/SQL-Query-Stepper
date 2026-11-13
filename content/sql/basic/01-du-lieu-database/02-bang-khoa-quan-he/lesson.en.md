---
schema_version: 1
title: Tables, keys and relationships
description: How records are identified, primary keys, foreign keys, one-to-many and many-to-many relationships.
---
# Tables, keys and relationships

In the previous lesson we saw how a relational database organizes information into tables. Each table holds records with the same structure, and many tables can be linked together to describe a whole system.

One important question remains, though: **how do we identify one record exactly, and how do we know which record in another table it relates to?**

To answer it, we will keep using Chalkline Store.

## 1. What does a table really represent?

Look at three records in Chalkline Store's `customers` table:

| customer_id | name | email |
| --- | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Each *row* is one customer record; each *column* holds one attribute we want to keep. But in a database, a table is not simply a place to lay data out in tidy cells.

**A table should describe clearly the kind of information it is responsible for.** The `customers` table holds customer profiles; `products` holds products; `orders` records orders. That division tells us where each piece of information should be updated, and how the different kinds of data connect.

One point that is easy to miss: the order of rows is **not guaranteed** when you query without asking for a sort. A record is not customer number 1 just because it happens to be on the first line of the screen. We need a more reliable way to identify a row than its position.

That is why tables usually have **keys**.

## 2. Primary key: how do we identify a record?

In the practice data, two customers share the name `Alex Rivers`. If a staff member needs to correct one person's details, the name alone is not enough to know which record to change.

This is an everyday problem: many people share a name, a person may change their name, and even contact details change. A database needs a more stable mark of identity.

A **primary key** is a column, or a set of columns, used to identify each row in a table uniquely.

In the `customers` table, `customer_id` is the primary key. Two records both have `name = 'Alex Rivers'`, but one has `customer_id = 1` and the other `customer_id = 2`.

A primary key must meet two requirements: **no value repeats** between rows, and it **contains no `NULL`**. So for a given customer ID, the system finds at most one record in `customers`.

### Picture a medical record number

A hospital may admit many patients with the same full name, even the same date of birth. Each patient is given a record number so the system finds the right medical history.

A primary key plays the same part: the name helps people recognize someone, while the identifier lets the system tell each record apart exactly. The comparison is about **identifying records**; it does not mean a record number by itself proves who a person is.

### Must a primary key be a single column?

No. A primary key can span **several columns** (a *composite primary key*).

Chalkline Store has an `order_items` table that stores each product line of an order. The two columns `order_id` and `line_number` together form its primary key:

| order_id | line_number | product_id | quantity |
| --- | --- | --- | --- |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 1 |
| 21 | 1 | 1 | 1 |
| 21 | 2 | 2 | 1 |

Looking at `order_id`, order 1 has several lines, so `order_id` alone cannot identify each line. Looking at `line_number`, many orders have a line 1, so `line_number` alone is not enough either. But **the pair `(order_id, line_number)`** identifies exactly one line.

In PostgreSQL, a table has at most one primary key constraint, but that constraint may cover several columns.

## 3. Foreign key: how do we know whose order it is?

Now consider another need. The shop keeps customers in `customers` and orders in `orders`. How do we know which order belongs to which customer?

Here are three order records in Chalkline Store:

| order_id | customer_id |
| --- | --- |
| 8 | 1 |
| 9 | 1 |
| 1 | 2 |

From the `customers` table we know IDs 1 and 2 are both named `Alex Rivers` but are two different profiles. Orders 8 and 9 belong to customer 1; order 1 belongs to customer 2.

The link here is `customer_id`. In `customers` it is the **primary key**. In `orders`, the `customer_id` column is declared as a **foreign key** that refers to `customers.customer_id`.

A foreign key is a column or set of columns declared to refer to the primary key, or to a suitably unique set of columns, in another table.

### One way to picture it: the customer number on an order slip

When the shop writes an order slip, it does not copy the customer's whole profile onto it. It writes the customer number, and uses that number to look the profile up when needed.

A foreign key works like that reference number on the slip. Thanks to it, two tables can hold different kinds of information and still be related.

### What if the customer ID does not exist?

Suppose someone tries to record an order with `customer_id = 999` when there is no customer 999. When the foreign key is declared and checked, PostgreSQL rejects that reference to a missing value.

This is part of **referential integrity**: making sure referring values match data in the table they refer to.

But a column named `customer_id` **does not automatically become a foreign key**; the database system only applies this rule when a foreign key constraint has been declared.

A foreign key may also allow `NULL` when the relationship is optional. In Chalkline Store, for example, order `7` has `customer_id = NULL` because it is a walk-in customer's order. That does not break the foreign key constraint in use. We will look at `NULL` more closely in the next lesson.

## 4. One-to-many: one customer can have many orders

In the `orders` table you have already seen `customer_id = 1` on two different orders. That makes sense: a customer can shop many times.

This is a **one-to-many relationship**: one record in the first table can relate to many records in the second.

Reading the data in both directions makes the structure clear. Starting from customer `1` in `customers`, we find orders `8` and `9`, since both have `customer_id = 1`. Starting from order `8`, we read `orders.customer_id` and look up the matching profile in `customers`. The `customer_id` value links the information, while each table's primary key makes sure we can pin down the record we want.

| customers.customer_id (PK) | orders.order_id (PK) | orders.customer_id (FK) |
| --- | --- | --- |
| 1 | 8 | 1 |
| 1 | 9 | 1 |
| 2 | 1 | 2 |

*The table above picks only three real orders from the practice data to illustrate the link; it is not the whole `orders` table.*

Here, `customers.customer_id` is a primary key, so it cannot repeat within `customers`. But `orders.customer_id` is a foreign key that **can repeat**: many orders refer to the same customer.

The foreign key constraint protects **referential integrity**: when `orders.customer_id` has a value, that value must match a `customer_id` that exists in `customers`. For a walk-in customer's order, the column can be `NULL`; that means no customer is referred to, not that it is the ID of some new customer. What happens when a referenced record is deleted or changed also depends on how the constraint is declared.

In Chalkline Store, each order refers to at most one registered customer; because walk-in customers are allowed, some orders may have no `customer_id`.

This is a key difference between primary and foreign keys: **a primary key uniquely identifies the records of its own table; a foreign key describes a reference between tables and need not be unique**.

| Trait | Primary key | Foreign key |
| --- | --- | --- |
| Role | Tells each record in the table apart | Refers to a record in the linked table |
| Repeated values | Not allowed within the table | Allowed, unless another constraint on the column forbids it |
| `NULL` | Not allowed | May be allowed if the column has no `NOT NULL` constraint |
| Example | `customers.customer_id` | `orders.customer_id` |

The comparison describes the usual case. A foreign key column can still be declared `UNIQUE` when the business needs a one-to-one relationship; the point is that **the foreign key constraint itself does not require uniqueness**.

## 5. Many-to-many: when both sides can have many records

The relationship between orders and products is a little more involved.

One order can contain many products. In turn, the same product can appear in many different orders. A customer might buy a keyboard and a mouse in one order; someone else might buy that same keyboard the next day.

This is a **many-to-many relationship**.

Why not just write `1,2,3` into a `product_ids` column on `orders`? It looks quick, but it causes trouble as soon as you need to know how many of each product an order bought, what price each was sold at, or which orders contain a given product. A string of several IDs also cannot carry a separate foreign key constraint for each product, the way the relational model normally stores data.

Instead of cramming a list of products into one cell, we store **each order line as its own record**. In Chalkline Store, the table that does this is `order_items`.

Look again at the four lines of orders 1 and 21:

| order_id | line_number | product_id | quantity |
| --- | --- | --- | --- |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 1 |
| 21 | 1 | 1 | 1 |
| 21 | 2 | 2 | 1 |

The `products` table stores the products `Product 1` (ID 1) and `Product 2` (ID 2). Both appear in both orders above. Each row of `order_items` records **which product belongs to which order**, with the line number and the quantity.

In relational terms, `orders` has a one-to-many relationship with `order_items`, and so does `products`. Through this table we express the many-to-many relationship between orders and products.

Such a linking table need not hold only two reference IDs. In Chalkline Store, `order_items` also has the selling price, the discount amount and the value of each line. That information belongs to **a particular transaction**, not to the product in general.

That is why `order_items` is both the bridge between two tables and the place where important business data is recorded.

## 6. Why not keep everything in one big table?

Imagine a single table holding the customer's name, email, order ID, product name, quantity, selling price and payment status. When an order has several products, the customer and order details repeat across several rows.

A combined table like that can be very useful for exporting reports or for analysis. But as the main store of transaction data, it can make updates complicated.

Suppose customer `customer_id = 1` places 15 orders. If every order line copies the customer's email, then after that person changes their email address the system must change it in many places. If a few rows are missed, we end up with two versions of the email for the same customer, even though in business terms there is only one current customer profile.

If the email is managed in one place, `customers.email`, we only update that profile. The orders still refer to `customers.customer_id`. This is a textbook case of **avoiding an update anomaly**. It does not mean every piece of information must live in exactly one place: the product's price at the time of purchase, for example, should be recorded with the order, so it does not change when the product's list price changes later.

With customer information managed in `customers`, orders only need to refer to the customer ID. Splitting and organizing tables to limit needless duplication, and the anomalies it causes when data is added, changed or deleted, is part of **normalization**.

We do not need the normal forms yet. What to remember is that table design is not only about making data easy to read; it also decides how the data is managed over time.

Keys and relationships cannot enforce every business rule on their own either. An order referring to a product that exists **does not mean** that product is still in stock. That is a different rule, which needs its own design and handling.

## 7. Explore the structure of Chalkline Store

The four tables you just studied are all in Chalkline Store. The table below lists their columns, data types and key roles (PK, FK). Compare it with what you have learned:

- `customers.customer_id` is a primary key that uniquely identifies each customer.
- `orders.customer_id` is a foreign key pointing to `customers.customer_id`.
- `order_items` has a two-column primary key and links `orders` with `products` (a many-to-many relationship).

<!-- dc:schema tables="customers,orders,products,order_items" -->

## Summary

By splitting data into tables with clear responsibilities, we can manage different objects and events within one system.

A **primary key** uniquely identifies a record. A **foreign key** describes a reference between tables and, when declared as a constraint, helps protect referential integrity.

Through one-to-many and many-to-many relationships, we can represent a business without gathering all information into a single table. This is the foundation of one of SQL's most important abilities: **combining data from several tables** to answer questions no single table can answer fully.

In the **Quiz** step at the end of the lesson, you will check the ideas you just learned. It is a separate step after the reading; you do not need to write SQL in this lesson.

### References

- Alan Beaulieu, *Learning SQL*, 3rd Edition (2020), Chapter 1: *The Relational Model* and *Some Terminology*.
- Allen G. Taylor, *SQL For Dummies*, 9th Edition (2019), Chapter 5: *Building a Multi-table Relational Database*.
- [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html).
