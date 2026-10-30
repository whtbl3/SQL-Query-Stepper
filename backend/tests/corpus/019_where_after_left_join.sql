SELECT c.name, o.status FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'Completed'
