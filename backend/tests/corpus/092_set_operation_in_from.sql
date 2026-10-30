SELECT status, COUNT(*) AS n FROM (SELECT status FROM orders UNION ALL SELECT 'Paid' FROM payments) AS s GROUP BY status
