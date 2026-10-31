SELECT v.n, c.name FROM (VALUES (1), (3), (9)) AS v(n) LEFT JOIN customers c ON c.customer_id = v.n
