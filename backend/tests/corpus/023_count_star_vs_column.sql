SELECT o.customer_id, COUNT(*), COUNT(p.amount), SUM(p.amount), AVG(p.amount) FROM orders o LEFT JOIN payments p ON o.order_id = p.order_id GROUP BY o.customer_id
