SELECT name FROM customers WHERE EXISTS (SELECT 1 FROM payments WHERE order_id = customer_id)
