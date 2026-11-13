---
schema_version: 1
title: What is a database?
description: From related data to databases, the relational model, the DBMS and the role of SQL.
---
# What is a database?

Think of a telephone directory. Each person in it is recorded with details such as their name, address and phone number. That information is not scattered about: it is gathered and ordered so that a reader who knows someone's name can find their number.

In a broad sense, that directory is already a kind of **database**: a collection of related information, organized to serve a particular purpose.

How the information is organized, though, decides how easily we can use it.

A directory sorted by name works well when you want one person's number. But what if you want everyone who lives on the same street? You might have to look through a great many pages. And if someone changes their number, the printed page cannot update itself.

The problem is not that the directory lacks data. It is **how the data is stored, organized, searched and updated**.

Those are exactly the problems computer database systems were built to solve.

## 1. From data to a database on a computer

Once data lives on a computer, we have many more ways to organize and use it than we do with paper.

A customer list can be kept in a CSV file, an Excel workbook or Google Sheets. These tools can serve well for recording, searching, calculating and sharing data.

But when you build an application, the needs rarely stop at keeping one list.

Take a sales system. It has to manage customers, products, orders, payments and staff. That data is connected: one customer can place many orders, one order can hold many products, and one order can lead to several payments.

The application does not only store that information. It also has to answer questions such as: which orders has a customer placed; how many orders has a product appeared in; which orders have been paid; and what was the revenue of each month.

To handle requests like these, the system needs to know what data is stored, what it means, and how the pieces relate to one another.

**A database on a computer gives data a systematic organization, so applications can store, access and make use of information.**

That does not mean every system needs a complex database. For a small list or a one-off analysis, an ordinary file may be enough. A database proves its worth when many kinds of data must be managed together, with clear relationships, and must be read and updated consistently.

## 2. How is data organized in a database?

Not every database organizes data the same way.

Historically, some systems used the *hierarchical model* or the *network model*. Today there are also systems that store data as JSON documents, as graphs, and in many other models.

Still, one of the most important and widely used is the **relational model**, proposed by Edgar F. Codd in 1970.

Its core idea is to represent data as *relations*, usually shown as *tables*.

### Data as tables

Back to the sales system. In Chalkline Store, the `customers` table holds information about customers. Here are a few records from the practice dataset:

| customer_id | name | email |
| --- | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Each *row* represents one customer record, and each *column* represents one attribute, such as the name or the email. The value `NULL` here means the email has no data yet; we will study `NULL` closely in a later lesson.

What matters is that every record in the table follows the same column structure. That is how the system knows a value in the `email` column is contact information, while a value in `customer_id` identifies a customer.

A table in a relational database looks a lot like a spreadsheet. But beyond laying data out in rows and columns, a table's structure is defined with data types and can carry constraints.

For example, `customer_id` is declared as the primary key: no two records can share a customer ID. Two people can both be named `Alex Rivers` and still be told apart by the IDs `1` and `2`.

### Relationships between tables

A shop also has an `orders` table that records orders. In the practice data, orders `8` and `9` both belong to customer `1`, while order `1` belongs to customer `2`:

| order_id | customer_id |
| --- | --- |
| 8 | 1 |
| 9 | 1 |
| 1 | 2 |

Tables can be related through shared identifying values. Here, `orders.customer_id` refers to the matching customer in `customers`.

This is the defining trait of a relational database: **data is organized into tables that can be linked together**, instead of putting every piece of information into a single table.

If a customer changes their email address, the system can update the customer's record without copying that change into every order. Some data, though, such as the price at the moment of the order, should still be stored with the transaction to keep an accurate history. Not every repeated value is a mistake.

In the next lesson we will look at how keys and relationships work.

## 3. Who manages the database?

By now we know a database holds data and describes its structure. But having tables of data is not enough for an application to run.

When a customer places an order, the application has to record the new information. When staff search for a product, it has to fetch the matching data. When two people update the same information, the system needs a way to control changes that might conflict.

That is the job of a **Database Management System (DBMS)**.

A DBMS is software for creating, managing and giving access to a database.

Picture a library. The books are classified and shelved according to a system, but for the library to work it also needs a catalogue, a record of loans and returns, and rules on who may do what. In this comparison, the organized collection of information is like the database, and the library's management system gives a sense of what a DBMS does.

A DBMS can check declared constraints, manage access rights and support transactions, so that related changes are handled consistently. It also provides ways to back up and restore data.

That does not mean a DBMS knows on its own whether data is right or wrong for the business. It can only enforce the rules that have been defined and the mechanisms it supports.

### How is a database different from a DBMS?

A **database** is the organized, stored collection of data.

A **DBMS** is the software used to create, manage and access that collection.

For example, PostgreSQL is a DBMS. The sales database used in Chalkline Store is data that PostgreSQL manages. One PostgreSQL server can manage many different databases.

## 4. How do we work with a database?

Now back to the original question: how do we find the information we want in a database?

An application does not need to know where records sit on disk, or how to read the DBMS's internal data files. Instead, it can send a request to the database system.

For relational databases, the common language for expressing those requests is **SQL (Structured Query Language)**.

SQL lets us define data structures, query information, and add, change or delete data.

The key point is that when we write an SQL query, we mostly describe **what data we want**, not program each step of reading and searching through records.

For instance, to see customers' names and emails, a query might look like this:

```sql
SELECT name, email
FROM customers;
```

This statement asks for the two columns `name` and `email` from the `customers` table. PostgreSQL receives the request, chooses how to carry it out, and returns a result made of rows and columns.

You do not need to memorize the syntax yet. The SELECT & WHERE lessons will show you how to write and run your first queries.

## 5. What you will learn in Chalkline

In this course we use **Chalkline Store**, a database that simulates a shop's business. It has tables for customers, products, orders, staff and payments.

You will start with simple queries on one table. As you progress, you will learn to combine several tables, calculate revenue and solve data analysis problems.

Every practice exercise uses the same database. You do not need to memorize its whole structure up front; we will get to know it piece by piece as we need it.

## Summary

A database is not just a place that holds a lot of data. Its real value is that the data is organized so it can be managed, linked, accessed and used systematically.

In a relational database, information is represented as tables that can be linked to one another. The DBMS provides what is needed to manage those tables and the data inside them. SQL is the language we use to ask the database system to work with that data.

---

### References

- Alan Beaulieu, *Learning SQL*, 3rd Edition (2020), Chapter 1: *A Little Background*.
- Allen G. Taylor, *SQL For Dummies*, 9th Edition (2019), Chapter 1: *Relational Database Fundamentals*.
- [PostgreSQL 16 — SQL Language](https://www.postgresql.org/docs/16/sql.html).

## Check your understanding

<!-- dc:quiz id="sql-basic-db-quiz-dbms" -->

<!-- dc:quiz id="sql-basic-db-quiz-sql" -->
