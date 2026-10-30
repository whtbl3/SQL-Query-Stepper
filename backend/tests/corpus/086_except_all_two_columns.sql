SELECT customer_id, status FROM orders EXCEPT ALL SELECT customer_id, 'Cancelled' FROM customers
