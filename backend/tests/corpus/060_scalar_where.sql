SELECT * FROM payments WHERE amount > (SELECT AVG(amount) FROM payments)
