SELECT c.name, o.order_id, ROW_NUMBER() OVER (PARTITION BY c.customer_id ORDER BY o.order_id) AS k FROM customers c JOIN orders o ON c.customer_id = o.customer_id ORDER BY o.order_id
