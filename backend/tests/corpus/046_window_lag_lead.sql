SELECT order_id, LAG(status) OVER (ORDER BY order_id) AS prev, LEAD(order_id, 2, 0) OVER (ORDER BY order_id) AS next2 FROM orders
