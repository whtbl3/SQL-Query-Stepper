SELECT c.name, p.total FROM customers c JOIN (SELECT order_id, SUM(amount) AS total FROM payments GROUP BY order_id) p ON c.customer_id = p.order_id
