SELECT name FROM customers c WHERE 'Completed' IN (SELECT status FROM orders o WHERE o.customer_id = c.customer_id)
