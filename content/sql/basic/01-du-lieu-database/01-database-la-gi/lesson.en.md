---
schema_version: 1
title: What is a database?
description: From related data to databases, the relational model, the DBMS and the role of SQL.
---

# What is a database?

The morning shift at Chalkline Store gets a request about order 8. An employee needs to know which account placed it and whether that account has an email address. Yesterday the checkout screen reported that the order was saved. Follow order 8 from the moment the store records it to the moment the employee looks it up. Those two operations will show why the tables, the software that manages them, and the request to read them have different jobs.

## Why does the store need a database?

If the morning shift only needs a list of customers to call, a spreadsheet can sort the names, mark completed calls and count how many calls were made. CSV is also useful for exporting a list from one tool and sending it to another. A file with one line per item on a list is often easy to read and share.

Recording order 8 raises a different question. The store needs to keep the customer, the items, their quantities and prices at checkout, and what happened to the payment. A customer can place several orders. An order can include several items and several payment attempts. Putting all of that on one row means deciding how many cells to reserve for items and payments. Spreading it across several rows can repeat the customer's name and email on each order line. If that customer changes their email, someone has to find all the copies. The next lesson shows how missing one copy can give orders 8 and 9 different answers to the same lookup.

Several people and programs also use the data at once. Checkout records a new order while support looks up an earlier one and operations imports payment records. Files and spreadsheets can serve as useful inputs and outputs. The system still needs to decide where the official records live, who may read or change them, and which rules to check on every write. For example, an order that refers to customer 1 must still reach the same account after that person changes their name.

A **database** is a collection of data organized for storage, retrieval and updates. In Chalkline Store, the orders table records purchases and the customers table holds accounts. The customer ID connects them when a question needs information from both. Other databases use document, graph, hierarchical or network models. Chalkline Store uses the **relational model**, proposed by Edgar F. Codd in 1970. In this chapter you will work with its familiar representation as tables.

## What does one row represent?

Here is part of `orders`. Each **row** represents an order. Each **column** records one attribute of it. The `order_id` identifies the order and `customer_id` carries the registered account ID when one exists.

| order_id | customer_id |
| ---: | ---: |
| 1 | 2 |
| 7 | NULL |
| 8 | 1 |
| 9 | 1 |

Find 8 in the order ID column, then read across to customer 1. That value takes us to `customers`. Each row in this table represents a **customer account**, so the same value 1 now helps us find the row that holds the name and email. The excerpt below shows three accounts we can compare.

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

The ID takes us to the account for order 8. Its email is `NULL` because there is no address on record. Searching the table by Alex Rivers would find two accounts. Look back at order 1 and predict which account it opens. The same name appears on screen, so the decisive piece of information is the ID 2 on the order. Order 7 still has an order row, but its registered-customer cell is `NULL`. We will use the difference between a missing cell and a missing row in the lesson on data types.

A table's structure declares its column names, data types and rules called **constraints**. Names and email addresses both use the text type `TEXT`. Order timestamps use `TIMESTAMPTZ` to record when an event happened. One constraint on `customers` requires each account ID to occur only once. What checks those rules and carries out a read across the two tables?

## Who manages the tables and the data?

**PostgreSQL** is a **database management system** (DBMS). It creates and manages structure, checks writes and returns data to the requesting program. One PostgreSQL server can manage several databases. Within a database, PostgreSQL groups tables into named **schemas**. The `sales_orders_v1` schema holds the tables in the **Chalkline Store** practice dataset, including the `orders` and `customers` tables we just read.

Return to the moment when order 8 was saved. Checkout sends customer ID 1 with the request to write the order. `orders.customer_id` has a **foreign key**, a constraint that requires a supplied ID to have a matching account in `customers`. The name `customer_id` helps us spot the relationship. The foreign key declaration tells PostgreSQL to enforce it on writes. Suppose checkout and the order import tool each try the following two IDs. Predict the result of the reference check for each source.

| Supplied customer ID | Matching account | Storefront checkout | Order import tool |
| ---: | --- | --- | --- |
| 1 | Account 1 exists | Passes the reference check | Passes the reference check |
| 999 | No account 999 | PostgreSQL rejects the write | PostgreSQL rejects the write |

The application needs a separate verification step to check whether an account's email address can receive mail.

Programs writing to the same account also need to coordinate. If two employees open account 1, one to change the email and one to change the phone number, the second write can overwrite the new email if it sends back the entire account. PostgreSQL has mechanisms for coordinating concurrent operations. The application needs to send the intended change.

Imagine replaying checkout for order 8 from before the order existed. The website creates the order row, saves the first item line and then tries to save the second item line. The first two writes succeed, but the second item line is rejected because its quantity is zero. A **transaction** groups statements into one unit that can be saved together (*committed*) or rolled back together. Before reading the table, predict what a later lookup sees if checkout groups the three writes in one transaction, and if each statement commits separately.

| How checkout sends the writes in this example | What happens when the second item line fails | What a later lookup finds |
| --- | --- | --- |
| All three statements share one transaction | Checkout rolls back the transaction, including the first two writes | Neither order 8 nor any of its item lines |
| Each statement has its own transaction | The first two writes have already committed. Only the write for the second item line fails | Order 8 and its first item line |

When checkout sends statements one at a time without opening a shared transaction, PostgreSQL defaults to running each statement in its own transaction. Checkout needs a shared transaction to save or roll back the order and its lines together.

A support employee may need to read order 8 without having permission to delete it. Read-only rights block that operation at the database. If a disk fails, the store also needs a backup it can restore. For instance, when last night's copy includes order 8, the store can use the backup to recover it. The store needs to account for orders placed after the backup when planning its recovery.

## How does SQL carry a request to PostgreSQL?

When the employee opens the history for order 8, the application has to ask PostgreSQL for data. For a relational database, **SQL** (Structured Query Language) is a common language for expressing that request. We will follow the read in two short requests. The first gets the customer ID from the order. The second uses that ID to get the name and email. Read these statements to follow the inputs and results. The SELECT and FROM lesson will show how to write them from scratch.

Start at **Application**, the storefront website. Follow **SQL Request** down to PostgreSQL, then follow **Result** to see which component replies to the website. Look at the **Database** layer to find where the tables live.

![The website sends an SQL request to PostgreSQL and receives the result from PostgreSQL. PostgreSQL reads and writes Chalkline Store tables such as customers, orders and products.](/images/lessons/sql-basic-database-request-flow.svg)

PostgreSQL sits between the website and the data. The short pair of arrows below PostgreSQL represents reading and writing tables. The **Database** layer shows where the Chalkline Store data lives. In the practice database, the tables shown here belong to the `sales_orders_v1` schema. The four boxes inside PostgreSQL show what the software handles. During a lookup, it checks read permissions, processes the query and returns the matching rows. During checkout, it checks the customer ID and handles the transaction as in the two examples above.

For order 8, the first read gets the customer ID from `orders`. PostgreSQL returns the ID to the application. The application uses it to send a second request, this time reading `customers` for the name and email.

For the first read, predict a single row containing `(8, 1)`. `FROM` identifies the table to read. `WHERE` keeps the row for order ID 8. `SELECT` names the columns to return.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE order_id = 8;
```

| order_id | customer_id |
| ---: | ---: |
| 8 | 1 |

The second read uses `customers` and returns the account ID, name and email. Take the value 1 from the previous result and use it in `WHERE customer_id = 1`. Before running the query, predict how many rows it returns when the account exists and the email cell has no value.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE customer_id = 1;
```

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |

SQL describes what data we need, including which rows qualify and which columns to return after `SELECT`. PostgreSQL chooses how to find and return the data. When a query returns several rows, omitting `ORDER BY` leaves their order unspecified. To show orders by ID, request `ORDER BY order_id`. SQL can also declare structures and add, update or delete records.

Replace order 8 with order 1 in the first read and predict the ID to use in the second. For order 7, decide whether the application has enough information to make the second request. Check your predictions against the path for each order below.

| Order to look up | Row returned from `orders` | Lookup in `customers` |
| ---: | --- | --- |
| 8 | `(8, 1)` | Look up ID 1 and get `(1, Alex Rivers, NULL)` |
| 1 | `(1, 2)` | Look up ID 2 and get `(2, Alex Rivers, NULL)` |
| 7 | `(7, NULL)` | Stop before the second lookup because the customer ID is missing |

Orders 8 and 1 lead to the same name and both accounts have a missing email. The `customer_id` in the result shows that they are separate accounts. The next lesson uses these cases to explain how an ID identifies a single account and how an order can refer to it.

## Check your understanding

<!-- dc:quiz id="sql-basic-db-quiz-dbms" -->

<!-- dc:quiz id="sql-basic-db-quiz-sql" -->
