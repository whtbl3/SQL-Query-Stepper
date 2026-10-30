SELECT customer_id FROM orders UNION SELECT customer_id FROM customers ORDER BY customer_id DESC NULLS LAST LIMIT 3 OFFSET 1
