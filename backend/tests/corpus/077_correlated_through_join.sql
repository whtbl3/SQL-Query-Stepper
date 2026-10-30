SELECT c.name, o.order_id FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE EXISTS (SELECT 1 FROM payments p WHERE p.order_id = o.order_id)
