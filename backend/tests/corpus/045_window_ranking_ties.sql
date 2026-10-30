SELECT order_id, RANK() OVER (ORDER BY status) AS r, DENSE_RANK() OVER (ORDER BY status) AS d, ROW_NUMBER() OVER (ORDER BY status, order_id) AS n FROM orders
