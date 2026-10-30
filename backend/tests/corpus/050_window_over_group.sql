SELECT customer_id, COUNT(*) AS n, RANK() OVER (ORDER BY COUNT(*) DESC, customer_id) AS r FROM orders GROUP BY customer_id
