SELECT status, COUNT(*) FROM orders WHERE order_id > 99 GROUP BY status
