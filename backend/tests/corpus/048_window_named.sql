SELECT order_id, SUM(order_id) OVER w AS s, MAX(order_id) OVER w AS m FROM orders WINDOW w AS (PARTITION BY status ORDER BY order_id)
