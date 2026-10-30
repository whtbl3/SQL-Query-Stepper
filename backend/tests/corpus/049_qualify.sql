SELECT order_id, status FROM orders QUALIFY ROW_NUMBER() OVER (PARTITION BY status ORDER BY order_id DESC) = 1
