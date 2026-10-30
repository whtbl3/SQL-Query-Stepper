SELECT order_id, amount - (SELECT MIN(amount) FROM payments) AS above_min FROM payments
