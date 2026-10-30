WITH t(who, n) AS (SELECT name, customer_id FROM customers) SELECT who, n * 2 AS twice FROM t WHERE n > 1
