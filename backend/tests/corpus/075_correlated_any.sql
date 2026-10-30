SELECT order_id, amount FROM payments p WHERE amount > ANY (SELECT amount FROM payments q WHERE q.order_id = p.order_id)
