SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id HAVING n > 1 OR MAX(order_id) = 5
