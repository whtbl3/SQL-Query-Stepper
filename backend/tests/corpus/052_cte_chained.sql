WITH big AS (SELECT * FROM orders WHERE order_id > 2), per_customer AS (SELECT customer_id, COUNT(*) AS n FROM big GROUP BY customer_id) SELECT * FROM per_customer
