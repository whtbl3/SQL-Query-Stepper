WITH RECURSIVE c AS (SELECT order_id FROM orders WHERE order_id = 1 UNION ALL SELECT o.order_id FROM orders o JOIN c ON o.order_id = c.order_id + 1) SELECT * FROM c ORDER BY order_id
