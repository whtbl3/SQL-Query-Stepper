SELECT status, SUM(customer_id) FROM orders WHERE customer_id IS NULL OR status = 'Cancelled' GROUP BY status
