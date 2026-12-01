---
schema_version: 1
title: Tables, keys and relationships
description: How records are identified, primary keys, foreign keys, one-to-many and many-to-many relationships.
---

# Tables, keys and relationships

In the previous lesson, we took customer ID 1 from order 8 and found the correct Alex Rivers account. If `customers` contained two rows with ID 1, the application would get two matches. If no row had ID 1, the lookup would stop halfway. Preventing those cases takes a rule in each place. The customer table must let one ID identify one row. The order table must check the ID it refers to.

## How do we identify the right customer?

One row in `customers` represents one account. We want to open the account for order 8 and update its email address. Read the excerpt and predict whether the name Alex Rivers on screen is enough to select the row to update.

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

The first two accounts have the same name. A person can also change their name while keeping the same account. Moving to a row's position does not solve the problem. Sorting by name or showing filtered results can change where it appears. Queries that omit sorting have no guaranteed result order either. When order 8 stores ID 1, the application needs a value that still identifies the same row the next time it reads the table.

A **primary key** (PK) is a constraint that uses a column or a combination of columns to identify each row. The value must be **unique** because two rows with the same ID would give the application two destinations for one lookup. The value must also be **present**. Allowing `NULL` in a primary key would let a row exist without the value the application needs to identify it. PostgreSQL checks both requirements on writes. Predict the outcome for these three hypothetical inputs before reading the last column. The table only judges the primary key, leaving other columns and constraints aside.

| Supplied customer_id | name | Primary key check |
| ---: | --- | --- |
| 31 | Alex Rivers | Passes because ID 31 is unused |
| 1 | Jordan Lee | Rejected because ID 1 already exists, even with a different name |
| NULL | Jordan Lee | Rejected because the record lacks an identifier |

Chalkline Store uses numeric customer IDs. Issuing a new ID is a separate design choice. A text column can be a primary key if its values are assigned, present and able to identify distinct rows. Declaring a primary key constrains the values. It does not make a column generate numbers by itself.

## Why does an order need to reference the customer table?

Return to order 8. We know why an ID in the customer table leads to one account. Then why is there also a column called `orders.customer_id`? Each `orders` row already has an `order_id` to identify the order. The customer ID has another job. It stores the value to take to the customer table when looking up the account. The table below keeps the four familiar orders. The last column is the lookup we did by hand. It is not stored in `orders`.

| order_id | customer_id | Account found |
| ---: | ---: | --- |
| 1 | 2 | Alex Rivers · ID 2 |
| 7 | NULL | Guest order with no account ID |
| 8 | 1 | Alex Rivers · ID 1 |
| 9 | 1 | Alex Rivers · ID 1 |

A **foreign key** (FK) is a constraint that requires a reference to have a valid target. In Chalkline Store, when `orders.customer_id` has a value, PostgreSQL must find that ID in `customers.customer_id`. The shared column name helps the reader see the design. If the columns merely share a name and no FK is declared, PostgreSQL has no rule to enforce that relationship. A reference often targets a primary key or a suitable unique column or group of columns. Another design can use a foreign key that references its own table.

Suppose an import tool supplies ID 999. The question PostgreSQL has to check is whether account 999 exists. If the tool supplies `NULL`, it first matters whether the column may omit an ID. A guest order is valid in this design, so the column allows `NULL`. Maintaining valid references is called **referential integrity**.

| Supplied customer_id | PostgreSQL check in Chalkline Store |
| ---: | --- |
| 1 | Account 1 exists, so the reference is valid |
| 999 | The account is missing, so the FK rejects the value |
| NULL | With the default `MATCH SIMPLE`, the one-column foreign key skips the lookup. The column allows `NULL`, as in order 7 |

The column's design determines whether it accepts `NULL`. If every order must have a registered customer, add `NOT NULL` to this column. If a customer ID should occur only once on the order side, add a uniqueness constraint there. The foreign key itself checks the reference.

When a target row is deleted or its key changes, PostgreSQL follows the action on the foreign key. If the options are omitted, PostgreSQL 16 uses `NO ACTION` for both `ON DELETE` and `ON UPDATE`. This action raises an error if the reference is still invalid when the constraint is checked.

Here is the foreign key declaration from the practice `orders` table. Find the action specified for a delete and the action specified for an update.

```sql
CONSTRAINT fk_orders_customer_id
  FOREIGN KEY (customer_id) REFERENCES sales_orders_v1.customers (customer_id)
  ON DELETE RESTRICT ON UPDATE NO ACTION NOT DEFERRABLE
```

`ON DELETE RESTRICT` blocks deletion of an account that still has references. If you try to delete customer 1 while orders 8 and 9 still carry ID 1, PostgreSQL rejects the delete. For a change to an account ID, the sample uses `ON UPDATE NO ACTION`.

| Question | Primary key | Foreign key |
| --- | --- | --- |
| What is the value used for? | Identifying a row in its own table | Finding a referenced row |
| May the same value occur on several rows? | No | Possibly, as with ID 1 in orders 8 and 9 |
| May the value be NULL? | No | Possibly, as with order 7 if the column allows it |
| Example in this lesson | `customers.customer_id` or `orders.order_id` | `orders.customer_id` |

## How can one customer have several orders and one order have several lines?

From an order, its customer ID can lead to zero or one account. The ID can be missing, as in order 7. When it is present, the foreign key requires a target and the ID in the customer table is unique. To read in the other direction, start with account 1 and look for order rows with `customer_id = 1`. The excerpt has two matches, 8 and 9. A **one-to-many** relationship describes what the design allows. A new account may have zero orders, and customer 1 could place another order tomorrow.

To open order 8 and see what it contains, read its detail table. Define the **grain** before reading the diagram. Grain means *what one row represents*. In `orders`, each row is one order. In `order_items`, each row is one line in an order. Follow customer 1 to orders 8 and 9, then read the two values in each box in the last column.

![Orders 8 and 9 both have customer_id 1. Each order leads to two order ID and line number pairs in order_items.](/images/lessons/sql-basic-customer-order-lines.svg)

The two boxes in the middle show order IDs. Read the customer ID column for those same rows to see why the first arrow connects account 1 to both orders. The matching value at this step is the customer ID. The next step uses the order ID to find its lines.

| customers.customer_id | orders.customer_id | orders.order_id | Key pairs in `order_items` |
| ---: | ---: | ---: | --- |
| 1 | 1 | 8 | `(8, 1)`, `(8, 2)` |
| 1 | 1 | 9 | `(9, 1)`, `(9, 2)` |

Boxes `(8, 1)` and `(8, 2)` both belong to order 8. They are separate lines because their line numbers differ. Line number 1 also occurs in order 9. To identify one row, combine the order ID with the line number. PostgreSQL allows at most one primary-key constraint per table, and it can cover several columns. The `order_items` table declares its **composite primary key** with `PRIMARY KEY (order_id, line_number)`. The pair must be unique. PostgreSQL applies `NOT NULL` to each column even if the key declaration does not spell it out.

Suppose the four pairs in the diagram have been saved. Check just the primary-key rule for each proposed line.

| order_id | line_number | Primary key check |
| ---: | ---: | --- |
| 8 | 3 | Passes because (8, 3) is a new pair |
| 9 | 3 | Passes because (9, 3) is a new pair. Both orders can use line number 3 |
| 8 | 1 | Rejected because (8, 1) already exists |
| 9 | NULL | Rejected because `line_number` is part of the key and requires a value |

Now ask about products. An order can include several products, and the same product can be sold in several orders. In the practice data, orders 1 and 21 both contain products 1 and 2. They show both directions. The query returns four rows, one per item line from the two orders. `OR` accepts either order ID. `ORDER BY` presents the rows by order ID and then by line number so they are easy to read together.

```sql runnable
SELECT order_id, line_number, product_id, quantity
FROM order_items
WHERE order_id = 1 OR order_id = 21
ORDER BY order_id, line_number;
```

| order_id | line_number | product_id | quantity |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 1 |
| 21 | 1 | 1 | 1 |
| 21 | 2 | 2 | 1 |

Read across the first row. Product ID 1 takes you from line `(1, 1)` to one row in `products`. The quantity of 2 means that order 1 bought two units even though the purchase is recorded on one line. Reading down `product_id`, you can see product 1 in order 21 too. Each side can connect to several rows on the other side. This is a **many-to-many** relationship between orders and products. Each line links to an order through the foreign key `order_items.order_id → orders.order_id` and to a product through `order_items.product_id → products.product_id`. From the target tables, one order can have several lines and one product can appear on several lines.

If each order stored only the string `'1,2'`, we could read both IDs but would lose a clear place for quantities and prices by product. PostgreSQL could not use an ordinary foreign key to check each member of the string either. Individual item lines let us store the quantity, sale price and discount at the transaction grain. A foreign key answers whether the product exists. Checking for sufficient stock needs a business rule of its own.

## Why store the email and the purchase price in different places?

A combined table is convenient for **reading** a report. The problem appears if it becomes the main place to **write** data. Suppose customer 1 had an old email and the store copied it to every order row. These addresses are hypothetical. The practice data still has a `NULL` email for customer 1.

| order_id | customer_id | Email copied into the hypothetical orders table |
| ---: | ---: | --- |
| 8 | 1 | alex.old@example.test |
| 9 | 1 | alex.old@example.test |

Customer 1 now asks to use `alex.new@example.test`. The employee has order 8 open and only updates that row. Predict what another employee will see when opening order 9. Here is the state after the incomplete update.

| order_id | customer_id | Email read after the update |
| ---: | ---: | --- |
| 8 | 1 | alex.new@example.test |
| 9 | 1 | alex.old@example.test |

The store has a single account 1, yet the report gives two answers about the current email address. This is an **update anomaly**. Updating the address has become several operations, and any copy can be missed. To fix the design, keep the current address once in `customers` and put the `customer_id` reference on each order.

| customers.customer_id | customers.email after the update |
| ---: | --- |
| 1 | alex.new@example.test |

| orders.order_id | orders.customer_id |
| ---: | ---: |
| 8 | 1 |
| 9 | 1 |

Opening order 8 or 9 now leads to the same account and the same new address. Organizing tables to reduce unnecessary duplication and avoid problems when inserting, updating or deleting data is part of **normalization**. The designer decides which table holds each value, and PostgreSQL enforces the constraints declared on those tables.

In the practice data, line `(1, 1)` records a unit price of 60.00. Product 1 has a list price of 75.00. Which table would you use to find the unit price recorded at checkout, before the discount? `products` holds the list price, and `order_items` holds the unit price at checkout. A report about the purchase reads 60.00 from the item line.

Read the schema below in the order we followed. Find the PK in `customers`, the FK in `orders` and both parts of the PK in `order_items`. If ID 1 appears on two orders, which column would you check before calling the rows duplicates? Then look back at order 7. To explain how an integer column can have a missing value, the next lesson separates type, permission to store `NULL` and the business rules for a value that is present.

<!-- dc:schema tables="customers,orders,products,order_items" -->
