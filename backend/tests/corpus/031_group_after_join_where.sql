SELECT c.name, COUNT(o.order_id) AS orders FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id WHERE c.customer_id < 4 GROUP BY c.name HAVING COUNT(o.order_id) >= 1
