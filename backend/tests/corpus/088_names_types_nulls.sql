SELECT order_id AS id, amount FROM payments UNION SELECT order_id, customer_id * 1.5 FROM orders WHERE customer_id IS NULL OR customer_id > 1
