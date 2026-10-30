WITH ranked AS (SELECT order_id, status, ROW_NUMBER() OVER (PARTITION BY status ORDER BY order_id DESC) AS k FROM orders) SELECT order_id, status FROM ranked WHERE k = 1 ORDER BY order_id LIMIT 5
