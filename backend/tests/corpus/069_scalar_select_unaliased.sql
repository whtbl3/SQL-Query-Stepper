SELECT order_id, (SELECT MAX(amount) FROM payments) FROM payments
