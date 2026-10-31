WITH RECURSIVE t(n, sq) AS (SELECT 1, 1 UNION ALL SELECT n + 1, (n + 1) * (n + 1) FROM t WHERE n < 4), big AS (SELECT * FROM t WHERE sq > 3) SELECT * FROM big ORDER BY n
