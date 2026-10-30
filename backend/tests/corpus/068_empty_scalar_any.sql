SELECT * FROM payments WHERE amount > (SELECT amount FROM payments WHERE order_id = 99) OR order_id = ANY (SELECT order_id FROM orders WHERE status = 'Cancelled')
