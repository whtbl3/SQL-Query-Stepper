-- All mutations roll back. No hidden exercise answers or learner grading here.
BEGIN;
SET LOCAL timezone='UTC';
SET LOCAL search_path=sales_orders_v1,pg_catalog;

SELECT pg_temp.assert_test('catalog: ten base tables',
 (SELECT count(*)=10 FROM information_schema.tables WHERE table_schema='sales_orders_v1' AND table_type='BASE TABLE'));
SELECT pg_temp.assert_test('catalog: 78 columns',
 (SELECT count(*)=78 FROM information_schema.columns WHERE table_schema='sales_orders_v1'));
SELECT pg_temp.assert_test('catalog: eight identity columns',
 (SELECT count(*)=8 AND bool_and(identity_generation='BY DEFAULT') FROM information_schema.columns WHERE table_schema='sales_orders_v1' AND is_identity='YES'));
SELECT pg_temp.assert_test('catalog: ten PK and thirteen immediate FK constraints',
 (SELECT count(*) FILTER(WHERE contype='p')=10 AND count(*) FILTER(WHERE contype='f')=13
   AND bool_and(NOT condeferrable) FILTER(WHERE contype='f')
 FROM pg_constraint WHERE connamespace='sales_orders_v1'::regnamespace));
SELECT pg_temp.assert_test('catalog: generated numeric line_total',
 (SELECT is_generated='ALWAYS' AND data_type='numeric' AND numeric_precision=18 AND numeric_scale=2
 FROM information_schema.columns WHERE table_schema='sales_orders_v1' AND table_name='order_items' AND column_name='line_total'));
SELECT pg_temp.assert_test('catalog: partial unique preferred vendor',
 (SELECT indisunique AND indpred IS NOT NULL FROM pg_index WHERE indexrelid='sales_orders_v1.uq_product_vendors_preferred'::regclass));
SELECT pg_temp.assert_test('seed: fixed canonical counts',
 (SELECT count(*)=30 FROM customers WHERE customer_id<=30) AND
 (SELECT count(*)=4 FROM stores WHERE store_id<=4) AND
 (SELECT count(*)=16 FROM employees WHERE employee_id<=16) AND
 (SELECT count(*)=10 FROM categories WHERE category_id<=10) AND
 (SELECT count(*)=30 FROM products WHERE product_id<=30) AND
 (SELECT count(*)=8 FROM vendors WHERE vendor_id<=8) AND
 (SELECT count(*)=46 FROM product_vendors WHERE product_id<=23) AND
 (SELECT count(*)=120 FROM orders WHERE order_id<=120) AND
 (SELECT count(*)=238 FROM order_items WHERE order_id<=120));

-- F01-F18: non-vacuous, explicit fixture assertions plus whole-baseline invariants.
SELECT pg_temp.assert_test('F01: never-bought, repeat and guest customers; multiple NULLs',
 EXISTS(SELECT FROM customers c WHERE NOT EXISTS(SELECT FROM orders o WHERE o.customer_id=c.customer_id)) AND
 EXISTS(SELECT FROM orders WHERE customer_id IS NULL) AND
 EXISTS(SELECT FROM orders WHERE customer_id IS NOT NULL GROUP BY customer_id HAVING count(*)>1) AND
 (SELECT count(*)>=2 FROM customers WHERE email IS NULL) AND (SELECT count(*)>=2 FROM customers WHERE city IS NULL));
SELECT pg_temp.assert_test('F02: duplicate names and dirty display names; clean emails',
 EXISTS(SELECT FROM customers GROUP BY name HAVING count(*)>1) AND
 EXISTS(SELECT FROM customers WHERE name<>btrim(name)) AND
 EXISTS(SELECT FROM customers GROUP BY lower(btrim(name)) HAVING count(DISTINCT name)>1) AND
 NOT EXISTS(SELECT FROM customers WHERE email<>lower(btrim(email))));
SELECT pg_temp.assert_test('F03: salary NULL/zero/ties, all-NULL store and multiple managers',
 EXISTS(SELECT FROM employees WHERE salary IS NULL) AND EXISTS(SELECT FROM employees WHERE salary=0) AND
 EXISTS(SELECT FROM employees WHERE salary IS NOT NULL GROUP BY salary HAVING count(*)>1) AND
 EXISTS(SELECT FROM employees GROUP BY store_id HAVING count(salary)=0) AND
 (SELECT count(*)>1 FROM employees WHERE manager_id IS NULL));
SELECT pg_temp.assert_test('F04: unmatched dimensions, many vendors, optional preference',
 EXISTS(SELECT FROM categories c WHERE NOT EXISTS(SELECT FROM products p WHERE p.category_id=c.category_id)) AND
 EXISTS(SELECT FROM products p WHERE NOT EXISTS(SELECT FROM product_vendors v WHERE v.product_id=p.product_id)) AND
 EXISTS(SELECT FROM vendors v WHERE NOT EXISTS(SELECT FROM product_vendors p WHERE p.vendor_id=v.vendor_id)) AND
 EXISTS(SELECT FROM product_vendors GROUP BY product_id HAVING count(*)>1) AND
 EXISTS(SELECT FROM product_vendors GROUP BY product_id HAVING count(*) FILTER(WHERE is_preferred)=0) AND
 NOT EXISTS(SELECT FROM product_vendors GROUP BY product_id HAVING count(*) FILTER(WHERE is_preferred)>1) AND
 EXISTS(SELECT FROM product_vendors WHERE lead_time_days=0) AND EXISTS(SELECT FROM product_vendors WHERE lead_time_days IS NULL));
SELECT pg_temp.assert_test('F05: unsold/free/zero-stock products and ties within category',
 EXISTS(SELECT FROM products p WHERE NOT EXISTS(SELECT FROM order_items i WHERE i.product_id=p.product_id)) AND
 EXISTS(SELECT FROM products WHERE unit_price=0) AND EXISTS(SELECT FROM products WHERE stock_quantity=0) AND
 EXISTS(SELECT FROM products GROUP BY category_id,unit_price HAVING count(*)>1));
WITH RECURSIVE tree AS (
 SELECT category_id,parent_category_id,1 AS depth,ARRAY[category_id] AS path,false AS cycle FROM categories WHERE parent_category_id IS NULL
 UNION ALL SELECT c.category_id,c.parent_category_id,t.depth+1,t.path||c.category_id,c.category_id=ANY(t.path)
 FROM categories c JOIN tree t ON c.parent_category_id=t.category_id WHERE NOT t.cycle
), staff AS (
 SELECT employee_id,manager_id,1 AS depth,ARRAY[employee_id] AS path,false AS cycle FROM employees WHERE manager_id IS NULL
 UNION ALL SELECT e.employee_id,e.manager_id,t.depth+1,t.path||e.employee_id,e.employee_id=ANY(t.path)
 FROM employees e JOIN staff t ON e.manager_id=t.employee_id WHERE NOT t.cycle
)
SELECT pg_temp.assert_test('F06: forests >=3 levels, complete traversal and no cycles',
 (SELECT max(depth)>=3 AND max(depth)<=5 AND NOT bool_or(cycle) AND count(*)=(SELECT count(*) FROM categories) FROM tree) AND
 (SELECT max(depth)>=3 AND max(depth)<=5 AND NOT bool_or(cycle) AND count(*)=(SELECT count(*) FROM employees) FROM staff));
SELECT pg_temp.assert_test('F07: exact numeric boundaries and empty draft',
 EXISTS(SELECT FROM orders WHERE total=99.99) AND EXISTS(SELECT FROM orders WHERE total=100) AND EXISTS(SELECT FROM orders WHERE total=100.01) AND
 EXISTS(SELECT FROM orders WHERE total=0 AND status='completed') AND
 EXISTS(SELECT FROM orders o WHERE status='draft' AND NOT EXISTS(SELECT FROM order_items i WHERE i.order_id=o.order_id)));
SELECT pg_temp.assert_test('F08: all states and non-empty placed/shipped/completed orders',
 (SELECT count(DISTINCT status)=5 FROM orders) AND
 NOT EXISTS(SELECT FROM orders o WHERE status IN('placed','shipped','completed') AND NOT EXISTS(SELECT FROM order_items i WHERE i.order_id=o.order_id)));
SELECT pg_temp.assert_test('F09: duplicate totals, repeated SKU lines and 2x3 fan-out',
 EXISTS(SELECT FROM orders GROUP BY total HAVING count(*)>1) AND
 EXISTS(SELECT FROM order_items GROUP BY order_id,product_id HAVING count(*)>1) AND
 (SELECT count(*)=6 FROM order_items i JOIN payments p USING(order_id) WHERE i.order_id=1));
SELECT pg_temp.assert_test('F10: split charge, retry, pending, unpaid; no baseline overpayment',
 (SELECT count(*)=2 FROM payments WHERE order_id=8 AND status='succeeded' AND type='charge') AND
 EXISTS(SELECT FROM payments p JOIN payments q USING(order_id) WHERE p.status='failed' AND q.status='pending' AND p.requested_at<q.requested_at) AND
 EXISTS(SELECT FROM orders o WHERE status='placed' AND total>0 AND NOT EXISTS(SELECT FROM payments p WHERE p.order_id=o.order_id)) AND
 NOT EXISTS(SELECT FROM orders o JOIN payments p USING(order_id) GROUP BY o.order_id,o.total HAVING COALESCE(sum(amount) FILTER(WHERE p.status='succeeded' AND type='charge'),0)>o.total));
SELECT pg_temp.assert_test('F11: partial/full/multiple refunds and pre-ship cancellation',
 (SELECT sum(amount)=30 AND count(*)=2 FROM payments WHERE order_id=1 AND type='refund' AND status='succeeded') AND
 (SELECT sum(CASE type WHEN 'charge' THEN amount ELSE -amount END)=0 FROM payments WHERE order_id=14 AND status='succeeded') AND
 (SELECT status='cancelled' AND shipped_at IS NULL FROM orders WHERE order_id=13) AND
 (SELECT sum(CASE type WHEN 'charge' THEN amount ELSE -amount END)=0 FROM payments WHERE order_id=13 AND status='succeeded'));
SELECT pg_temp.assert_test('F12: unknown cost, loss, discount and free lines',
 EXISTS(SELECT FROM order_items WHERE unit_cost IS NULL) AND EXISTS(SELECT FROM order_items WHERE unit_cost>unit_price) AND
 EXISTS(SELECT FROM order_items WHERE discount_amount>0) AND EXISTS(SELECT FROM order_items WHERE unit_price=0));
SELECT pg_temp.assert_test('F13: fixed years, leap day, boundaries and equal timestamps',
 EXISTS(SELECT FROM orders WHERE ordered_at::date=DATE '2024-02-29') AND
 EXISTS(SELECT FROM orders WHERE ordered_at=TIMESTAMPTZ '2024-12-31 23:59+00') AND
 EXISTS(SELECT FROM orders WHERE ordered_at=TIMESTAMPTZ '2025-03-31 23:59+00') AND
 EXISTS(SELECT FROM orders GROUP BY ordered_at HAVING count(*)>1) AND
 NOT EXISTS(SELECT FROM orders WHERE ordered_at<TIMESTAMPTZ '2024-01-01+00' OR ordered_at>=TIMESTAMPTZ '2026-01-01+00'));
WITH months AS (SELECT generate_series(DATE '2024-01-01',DATE '2025-12-01',INTERVAL '1 month')::date AS month),
revenue AS (
 SELECT date_trunc('month',delivered_at)::date AS month,total AS value FROM orders WHERE status='completed'
 UNION ALL SELECT date_trunc('month',p.processed_at)::date,-p.amount FROM payments p JOIN orders o USING(order_id)
 WHERE o.status='completed' AND p.type='refund' AND p.status='succeeded'
), totals AS (SELECT m.month,COALESCE(sum(value),0) AS value FROM months m LEFT JOIN revenue r USING(month) GROUP BY m.month)
SELECT pg_temp.assert_test('F14: empty months, zero previous month and later refund',
 EXISTS(SELECT FROM months m WHERE NOT EXISTS(SELECT FROM orders o WHERE date_trunc('month',o.ordered_at)::date=m.month)) AND
 EXISTS(SELECT FROM totals WHERE value=0) AND EXISTS(SELECT FROM totals a JOIN totals b ON b.month=(a.month+INTERVAL '1 month')::date WHERE a.value=0 AND b.value>0) AND
 EXISTS(SELECT FROM payments p JOIN orders o USING(order_id) WHERE p.type='refund' AND p.status='succeeded' AND date_trunc('month',p.processed_at)>date_trunc('month',o.delivered_at)));
SELECT pg_temp.assert_test('F15: consecutive purchase days, gap and same-day duplicates',
 (SELECT count(DISTINCT ordered_at::date)=4 FROM orders WHERE order_id BETWEEN 8 AND 12 AND customer_id=1) AND
 (SELECT array_agg(DISTINCT ordered_at::date ORDER BY ordered_at::date)=ARRAY[DATE '2024-04-10',DATE '2024-04-11',DATE '2024-04-12',DATE '2024-04-15'] FROM orders WHERE order_id BETWEEN 8 AND 12));
SELECT pg_temp.assert_test('F16: set intersection/differences, duplicate names and NULL cities',
 EXISTS(SELECT name FROM customers INTERSECT SELECT name FROM vendors) AND
 EXISTS(SELECT name FROM customers EXCEPT SELECT name FROM vendors) AND
 EXISTS(SELECT name FROM vendors EXCEPT SELECT name FROM customers) AND
 EXISTS(SELECT FROM vendors GROUP BY name HAVING count(*)>1) AND EXISTS(SELECT FROM vendors WHERE city IS NULL));
SELECT pg_temp.assert_test('F17: slow, missing and same-day delivery, valid chronology',
 EXISTS(SELECT FROM orders WHERE delivered_at-ordered_at>=INTERVAL '14 days') AND
 EXISTS(SELECT FROM orders WHERE delivered_at IS NULL) AND
 EXISTS(SELECT FROM orders WHERE delivered_at::date=ordered_at::date) AND
 NOT EXISTS(SELECT FROM orders WHERE delivered_at<shipped_at OR shipped_at<ordered_at OR cancelled_at<ordered_at));
SELECT pg_temp.assert_test('F18: catalog price change and historical employee store',
 EXISTS(SELECT FROM order_items i JOIN products p USING(product_id) WHERE i.unit_price<>p.unit_price) AND
 EXISTS(SELECT FROM orders o JOIN employees e USING(employee_id) WHERE o.store_id<>e.store_id));

SELECT pg_temp.assert_test('invariant: every cached total equals sum of generated line totals',
 NOT EXISTS(SELECT FROM orders o WHERE total IS DISTINCT FROM (SELECT COALESCE(sum(line_total),0) FROM order_items i WHERE i.order_id=o.order_id)));
SELECT pg_temp.assert_test('invariant: refund source, method, timestamps and per-charge cap',
 NOT EXISTS(SELECT FROM payments r JOIN payments c ON c.payment_id=r.refund_of_payment_id JOIN orders o ON o.order_id=r.order_id WHERE
  r.type='refund' AND (c.type<>'charge' OR c.status<>'succeeded' OR c.method<>r.method OR c.order_id<>r.order_id OR c.processed_at>r.requested_at OR (o.status='completed' AND r.requested_at<o.delivered_at))) AND
 NOT EXISTS(SELECT FROM payments c JOIN payments r ON r.refund_of_payment_id=c.payment_id WHERE r.status='succeeded' GROUP BY c.payment_id,c.amount HAVING sum(r.amount)>c.amount));
SELECT pg_temp.assert_test('invariant: net collections, zero orders, shipment/cancellation funds',
 NOT EXISTS(SELECT FROM orders o LEFT JOIN LATERAL (
 SELECT COALESCE(sum(amount) FILTER(WHERE type='charge' AND status='succeeded'),0) c,
 COALESCE(sum(amount) FILTER(WHERE type='refund' AND status='succeeded'),0) r,
 count(*) FILTER(WHERE status='pending') pending, count(*) attempts FROM payments p WHERE p.order_id=o.order_id) p ON true
 WHERE p.r>p.c OR p.c>o.total OR (o.total=0 AND p.attempts>0) OR
 (o.status IN('draft','cancelled') AND p.pending>0) OR (o.status='draft' AND p.c>0) OR
 (o.status='cancelled' AND p.c<>p.r) OR (o.status='shipped' AND (p.c-p.r<>o.total OR p.pending>0)) OR
 (o.status='completed' AND p.c<>o.total)));
SELECT pg_temp.assert_test('invariant: payment time after order time',
 NOT EXISTS(SELECT FROM payments p JOIN orders o USING(order_id) WHERE p.requested_at<o.ordered_at));
SELECT pg_temp.assert_test('revenue: delivered gross minus refunds equals lifetime net',
 (SELECT sum(value) FROM (
 SELECT total value FROM orders WHERE status='completed'
 UNION ALL SELECT -p.amount FROM payments p JOIN orders o USING(order_id) WHERE o.status='completed' AND p.status='succeeded' AND p.type='refund') x)
 = (SELECT sum(total-COALESCE(r.amount,0)) FROM orders o LEFT JOIN LATERAL (
 SELECT sum(amount) amount FROM payments p WHERE p.order_id=o.order_id AND p.type='refund' AND p.status='succeeded') r ON true WHERE o.status='completed'));
SELECT pg_temp.assert_test('revenue: order 1 lifetime 120, separate from receipt 150',
 (SELECT total-(SELECT sum(amount) FROM payments WHERE order_id=1 AND type='refund')=120 FROM orders WHERE order_id=1) AND
 (SELECT sum(amount)=150 FROM payments WHERE order_id=1 AND type='charge' AND status='succeeded'));

-- F19: negative cases MUST fail for the correct SQLSTATE, not merely any exception.
SELECT pg_temp.rejects('F19 PK','INSERT INTO customers(customer_id,name) VALUES(1,''Duplicate'')','23505');
SELECT pg_temp.rejects('F19 FK','UPDATE orders SET customer_id=2147483647 WHERE order_id=1','23503');
SELECT pg_temp.rejects('F19 NN','UPDATE customers SET name=NULL WHERE customer_id=1','23502');
SELECT pg_temp.rejects('F19 UNIQUE','UPDATE customers SET email=''customer3@example.test'' WHERE customer_id=1','23505');
SELECT pg_temp.rejects('F19 CHECK quantity','UPDATE order_items SET quantity=0 WHERE order_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK negative stock','UPDATE products SET stock_quantity=-1 WHERE product_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK NaN','UPDATE products SET unit_price=''NaN'' WHERE product_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK blank name','UPDATE customers SET name=''  '' WHERE customer_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK email normalization','UPDATE customers SET email=''A@EXAMPLE.TEST'' WHERE customer_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK finite date','UPDATE customers SET joined_on=''infinity'' WHERE customer_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK lifecycle timestamp','UPDATE orders SET status=''shipped'' WHERE order_id=9','23514');
SELECT pg_temp.rejects('F19 CHECK discount cap','UPDATE order_items SET discount_amount=99999 WHERE order_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK payment amount','UPDATE payments SET amount=0 WHERE payment_id=10','23514');
SELECT pg_temp.rejects('F19 CHECK payment times','UPDATE payments SET processed_at=requested_at-INTERVAL ''1 minute'' WHERE payment_id=10','23514');
SELECT pg_temp.rejects('F19 CHECK failed reason','UPDATE payments SET status=''failed'' WHERE payment_id=10','23514');
SELECT pg_temp.rejects('F19 composite FK forbids cross-order refund','UPDATE payments SET refund_of_payment_id=20 WHERE payment_id=11','23503');
SELECT pg_temp.rejects('F19 CHECK self manager','UPDATE employees SET manager_id=employee_id WHERE employee_id=1','23514');
SELECT pg_temp.rejects('F19 CHECK self category','UPDATE categories SET parent_category_id=category_id WHERE category_id=1','23514');
SELECT pg_temp.rejects('F19 partial UNIQUE','UPDATE product_vendors SET is_preferred=true WHERE product_id=1','23505');
SELECT pg_temp.rejects('F19 generated column write','UPDATE order_items SET line_total=1 WHERE order_id=1','428C9');
SELECT pg_temp.rejects('F19 wrong input type','UPDATE order_items SET quantity=''not-an-integer'' WHERE order_id=1','22P02');
SELECT pg_temp.rejects('F19 DELETE RESTRICT product','DELETE FROM products WHERE product_id=1','23503');
SELECT pg_temp.rejects('F19 DELETE RESTRICT paid order','DELETE FROM orders WHERE order_id=1','23503');

SAVEPOINT delete_checks;
DELETE FROM vendors WHERE vendor_id=1;
SELECT pg_temp.assert_test('F19 DELETE CASCADE vendor links',NOT EXISTS(SELECT FROM product_vendors WHERE vendor_id=1));
DELETE FROM employees WHERE employee_id=1;
SELECT pg_temp.assert_test('F19 DELETE SET NULL employee and manager',
 (SELECT employee_id IS NULL FROM orders WHERE order_id=1) AND (SELECT manager_id IS NULL FROM employees WHERE employee_id=5));
ROLLBACK TO delete_checks;
SELECT pg_temp.assert_test('F19 rollback restored employee, vendor and refs',
 EXISTS(SELECT FROM vendors WHERE vendor_id=1) AND (SELECT employee_id=1 FROM orders WHERE order_id=1));

SAVEPOINT defaults_checks;
INSERT INTO customers(customer_id,name) VALUES(900001,'Defaults test');
SELECT pg_temp.assert_test('defaults: active/date and nullable email',
 (SELECT is_active AND joined_on=CURRENT_DATE AND email IS NULL FROM customers WHERE customer_id=900001));
INSERT INTO customers(name) VALUES('Identity allocation test');
SELECT pg_temp.assert_test('identity: default allocation follows explicit seed IDs',
 (SELECT customer_id>30 FROM customers WHERE name='Identity allocation test'));
INSERT INTO orders(order_id,order_number,store_id) VALUES(900001,'DEFAULT-TEST',1);
SELECT pg_temp.assert_test('defaults: draft/total/ordered_at',
 (SELECT status='draft' AND total=0 AND ordered_at=CURRENT_TIMESTAMP FROM orders WHERE order_id=900001));
INSERT INTO order_items(order_id,line_number,product_id,unit_price) VALUES(900001,1,1,12.34);
SELECT pg_temp.assert_test('defaults: quantity/discount and generated line total',
 (SELECT quantity=1 AND discount_amount=0 AND line_total=12.34 FROM order_items WHERE order_id=900001));
UPDATE order_items SET quantity=2 WHERE order_id=900001;
SELECT pg_temp.assert_test('generated line total recalculated',
 (SELECT line_total=24.68 FROM order_items WHERE order_id=900001));
DELETE FROM orders WHERE order_id=900001;
SELECT pg_temp.assert_test('F19 DELETE CASCADE draft lines',NOT EXISTS(SELECT FROM order_items WHERE order_id=900001));
ROLLBACK TO defaults_checks;

-- F20 is an explicit GAP probe, not a claimed transaction guard success.
-- Two stale decisions are replayed sequentially here; real multi-session test is separate.
SAVEPOINT gap_checks;
UPDATE orders SET total=total+1 WHERE order_id=9;
SELECT pg_temp.assert_test('F20 GAP: cached total drift is currently accepted',
 (SELECT total<>(SELECT sum(line_total) FROM order_items WHERE order_id=9) FROM orders WHERE order_id=9));
UPDATE employees SET manager_id=4 WHERE employee_id=2;
SELECT pg_temp.assert_test('F20 GAP: multi-node hierarchy cycle currently accepted',
 (SELECT manager_id=4 FROM employees WHERE employee_id=2));
INSERT INTO payments(payment_id,order_id,type,status,method,amount,requested_at,processed_at)
VALUES(900001,9,'charge','succeeded','card',80,'2024-04-11 10:00+00','2024-04-11 10:01+00'),
      (900002,9,'charge','succeeded','card',80,'2024-04-11 10:00+00','2024-04-11 10:01+00');
SELECT pg_temp.assert_test('F20 GAP: two charge decisions exceed cap without guard',
 (SELECT sum(amount)>(SELECT total FROM orders WHERE order_id=9) FROM payments WHERE order_id=9 AND status='succeeded'));
UPDATE products SET stock_quantity=1 WHERE product_id=29;
UPDATE products SET stock_quantity=0 WHERE product_id=29;
UPDATE products SET stock_quantity=0 WHERE product_id=29;
SELECT pg_temp.assert_test('F20 GAP: stale stock assignments lose reservation intent',
 (SELECT stock_quantity=0 FROM products WHERE product_id=29));
ROLLBACK TO gap_checks;
SELECT pg_temp.assert_test('F20 rollback keeps baseline free of deliberate anomalies',
 (SELECT total=120 FROM orders WHERE order_id=9) AND (SELECT manager_id IS NULL FROM employees WHERE employee_id=2)
 AND NOT EXISTS(SELECT FROM payments WHERE payment_id IN(900001,900002)));
ROLLBACK;
