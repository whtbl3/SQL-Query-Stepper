SELECT order_id, LAST_VALUE(order_id) OVER (PARTITION BY status ORDER BY order_id) AS lv FROM orders
