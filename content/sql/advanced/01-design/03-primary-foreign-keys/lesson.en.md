---
schema_version: 1
title: "PRIMARY KEY, FOREIGN KEY, and relationships"
description: "Follow each key check when an order refers to a customer."
---

# PRIMARY KEY, FOREIGN KEY, and relationships

Order 101 belongs to customer 1. PostgreSQL has two questions to answer at insert time: is the order ID new, and does the supplied customer ID exist?

Use one scratch PostgreSQL session for the table setup and the customer ID changes below.

## PRIMARY KEY and FOREIGN KEY

```sql
CREATE TEMP TABLE demo_customers (
    customer_id integer PRIMARY KEY,
    name text NOT NULL
);
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    customer_id integer REFERENCES demo_customers(customer_id)
);
INSERT INTO demo_customers VALUES (1, 'Alex');
INSERT INTO demo_orders VALUES (101, 1), (102, 1), (103, NULL);
```

Order 101 passes both checks. Order 102 has a different order ID and can refer to the same customer. Try changing its order ID to 101. That would violate the primary key even though the customer ID is valid. An order with a new ID and customer 9 instead fails the foreign key.

![Both orders with customer ID 1 have a matching parent. Order 104 points to ID 9, which is absent from customers.](/images/lessons/sql-advanced-03-primary-foreign-keys.svg)

Order 103 is accepted with a NULL customer ID because that column permits NULL. Add NOT NULL if every order in your business must have a customer.

## FOREIGN KEY and UNIQUE

### Two orders can share a customer. Can two profiles?

Orders already has (101, 1) and (102, 1). Read them from the customer side: both find profile 1. If the loyalty program allows one card per customer, cards needs a separate UNIQUE(customer_id) rule. Suppose card 201 already belongs to customer 1. Row (202, 1) finds that customer and passes the foreign key, but fails uniqueness because cards already uses ID 1.

| Second row | FOREIGN KEY | UNIQUE(customer_id) |
| --- | --- | --- |
| Order (102, 1) | Finds customer 1 | Orders has no such rule |
| Card (202, 1) | Finds customer 1 | Conflicts with card 201 |

Guest order 103 shows another choice. If every card must belong to a customer, cards.customer_id also needs NOT NULL. On a large orders table, looking up all orders for customer 1 can benefit from an index on demo_orders.customer_id. PostgreSQL does not create that child-side index merely because the column is a foreign key.

## Composite PRIMARY KEY

### Choose a key based on how a product appears in an order

Order 101 has two PEN lines. Line 1 uses lot A at 5 and line 2 uses lot B at 4. With (order_id, product_code) as the key, both rows carry (101, 'PEN') and the second is rejected even though the business permits it. Using (order_id, line_no) gives separate keys (101, 1) and (101, 2). Choose the key that matches what a line represents, then use the full pair to change the price on line 2.

## INSERT and ON UPDATE

### Predict what the write will change

Return to demo_customers. Customer 1 is named Alex and owns orders 101 and 102. A different person is also named Alex, with ID 2. Predict how many profiles named Alex the INSERT will leave.

```sql
INSERT INTO demo_customers VALUES (2, 'Alex');
SELECT customer_id, name FROM demo_customers ORDER BY customer_id;
```

The result contains (1, 'Alex') and (2, 'Alex'). The primary key applies to customer_id, so the name can repeat. Now try changing customer 1’s ID to **7**, which is unused. Choosing 7 isolates the foreign-key behavior. Choosing 2 would conflict with the other Alex profile’s primary key. Run the next statement on its own with the SQL client in autocommit mode.

```sql
UPDATE demo_customers
SET customer_id = 7
WHERE customer_id = 1;
```

PostgreSQL reports a foreign-key violation. If the write succeeded, orders 101 and 102 would still point to 1 with no matching profile. The existing foreign key uses the default NO ACTION, so PostgreSQL rejects the update. Reading demo_orders now still shows customer_id 1 on both orders and NULL on order 103.

To compare ON UPDATE CASCADE, change the policy on **the lesson’s temporary table** and retry the same ID change. The ALTER replaces the existing foreign key with one that uses the same column and target, with a new update rule.

```sql
ALTER TABLE demo_orders
    DROP CONSTRAINT demo_orders_customer_id_fkey,
    ADD CONSTRAINT demo_orders_customer_id_fkey
        FOREIGN KEY (customer_id) REFERENCES demo_customers (customer_id)
        ON UPDATE CASCADE;

UPDATE demo_customers
SET customer_id = 7
WHERE customer_id = 1;

SELECT order_id, customer_id
FROM demo_orders
ORDER BY order_id;
```

| order_id | customer_id |
| ---: | ---: |
| 101 | 7 |
| 102 | 7 |
| 103 | NULL |

Orders 101 and 102 follow their profile from ID 1 to 7. Order 103 did not reference 1, so it stays as it was. Alex with ID 2 is untouched as well: the relationship uses IDs, not names.

## SELECT

### Find a supplied customer ID with no target

First skip guest orders. Then use NOT EXISTS to keep orders whose supplied ID does not appear in the customer fixture.

```sql runnable
WITH customers(customer_id) AS (
    VALUES (1), 
           (2)
)
SELECT o.order_id FROM (VALUES (101,1),(102,9),(103,NULL),(104,3)) AS o(order_id,customer_id) WHERE o.customer_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM customers AS c WHERE c.customer_id=o.customer_id) ORDER BY o.order_id;
```

The result contains 102 and 104. Order 101 finds customer 1. Order 103 is removed by `IS NOT NULL` because it supplies no customer ID. Orders 102 and 104 supply IDs 9 and 3, neither of which has a profile. Investigate those two records before adding a foreign key to old data.

## Further reading

[PostgreSQL 16: Documentation](https://www.postgresql.org/docs/16/ddl.html)
