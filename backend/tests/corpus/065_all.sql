SELECT * FROM payments WHERE amount >= ALL (SELECT amount FROM payments WHERE order_id = 1)
