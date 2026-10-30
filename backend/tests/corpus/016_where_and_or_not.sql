SELECT * FROM orders WHERE NOT (status = 'Cancelled' AND customer_id > 1)
