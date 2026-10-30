WITH c AS (SELECT customer_id, name FROM customers) SELECT a.name, b.name FROM c a JOIN c b ON a.customer_id = b.customer_id - 1
