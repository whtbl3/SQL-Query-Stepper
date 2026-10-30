SELECT name FROM customers WHERE NOT EXISTS (SELECT 1 FROM payments WHERE amount > 100)
