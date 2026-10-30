SELECT customer_id * 10 AS k, status, COUNT(*) FROM orders GROUP BY k, 2
