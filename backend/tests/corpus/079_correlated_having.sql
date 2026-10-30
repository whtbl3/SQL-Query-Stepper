SELECT customer_id, COUNT(*) AS n FROM orders o GROUP BY customer_id HAVING COUNT(*) > (SELECT COUNT(*) FROM payments p WHERE p.order_id = o.customer_id)
