SELECT order_id, COUNT(*) OVER (PARTITION BY status) AS n FROM orders
