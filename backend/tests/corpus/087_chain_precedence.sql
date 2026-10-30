SELECT customer_id FROM customers UNION SELECT customer_id FROM orders INTERSECT SELECT order_id FROM payments EXCEPT SELECT 4 FROM customers
