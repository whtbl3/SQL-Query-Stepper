WITH done AS (SELECT * FROM orders WHERE status = 'Completed') SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id HAVING COUNT(*) >= (SELECT COUNT(*) FROM done WHERE customer_id = 1)
