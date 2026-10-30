SELECT status, COUNT(DISTINCT customer_id), SUM(order_id) FILTER (WHERE order_id > 2) FROM orders GROUP BY ALL
