WITH RECURSIVE ids(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM ids WHERE i < 5) SELECT ids.i, c.name FROM ids LEFT JOIN customers c ON c.customer_id = ids.i ORDER BY ids.i
