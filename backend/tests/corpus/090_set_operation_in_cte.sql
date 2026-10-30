WITH ids AS (SELECT customer_id FROM orders INTERSECT SELECT customer_id FROM customers) SELECT c.name FROM customers c JOIN ids ON c.customer_id = ids.customer_id
