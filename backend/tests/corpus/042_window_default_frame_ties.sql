SELECT order_id, status, COUNT(*) OVER (ORDER BY status) AS c FROM orders
