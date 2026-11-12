-- Chalkline sales_orders_v1 seed revision 1. Synthetic fixed 2024-2025 data.
-- Add missing canonical rows, never overwrite/delete user data. Conflicting seed IDs
-- or natural keys fail atomically. Generated columns are never assigned explicitly.
BEGIN;
SET LOCAL timezone = 'UTC';
SET LOCAL search_path = sales_orders_v1, pg_catalog;
SELECT pg_advisory_xact_lock(73001, 1);
DO $$ BEGIN
  IF obj_description(to_regnamespace('sales_orders_v1'), 'pg_namespace')
      IS DISTINCT FROM 'Chalkline sales_orders_v1 schema revision 1' THEN
    RAISE EXCEPTION 'Run the recognized schema.sql first';
  END IF;
END $$;

CREATE TEMP TABLE seed_customers (LIKE customers INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_stores (LIKE stores INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_employees (LIKE employees INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_categories (LIKE categories INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_products (LIKE products INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_vendors (LIKE vendors INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_product_vendors (LIKE product_vendors INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_orders (LIKE orders INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_order_items (LIKE order_items INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;
CREATE TEMP TABLE seed_payments (LIKE payments INCLUDING DEFAULTS INCLUDING GENERATED) ON COMMIT DROP;

INSERT INTO seed_customers
SELECT g, CASE g WHEN 1 THEN 'Alex Rivers' WHEN 2 THEN 'Alex Rivers' WHEN 3 THEN '  ALEX RIVERS  '
  ELSE 'Customer ' || g END,
  CASE WHEN g<=2 THEN NULL ELSE 'customer' || g || '@example.test' END,
  CASE WHEN g%2=0 THEN NULL ELSE '+1-202-555-' || lpad(g::text,4,'0') END,
  CASE WHEN g<=2 THEN NULL WHEN g%2=0 THEN 'Boston' ELSE 'New York' END,
  DATE '2020-01-01', true
FROM generate_series(1,30) g;

INSERT INTO seed_stores VALUES
(1,'STORE-NY','North Store','New York','2020-01-01',true),
(2,'STORE-BOS','East Store','Boston','2020-01-01',true),
(3,'STORE-SEA','West Store','Seattle','2020-01-01',true),
(4,'STORE-AUS','Training Store','Austin','2020-01-01',true);

INSERT INTO seed_employees (employee_id,store_id,manager_id,name,email,job_title,hired_on,salary,is_active)
SELECT id,store,manager,'Employee '||id,'employee'||id||'@example.test',
  CASE WHEN manager IS NULL THEN 'Manager' ELSE 'Associate' END, DATE '2020-01-01',salary,true
FROM (VALUES
(1,2,NULL::integer,5000::numeric),(2,1,NULL,5000),(3,1,2,4000),(4,1,3,0),
(5,2,1,NULL),(6,2,5,3000),(7,3,NULL,4500),(8,3,7,4500),(9,3,8,3500),
(10,4,NULL,NULL),(11,4,10,NULL),(12,4,11,NULL),(13,1,2,2000),(14,2,1,2500),
(15,3,7,NULL),(16,4,10,NULL)) AS e(id,store,manager,salary);

INSERT INTO seed_categories VALUES
(1,NULL,'RETAIL','Retail',true),(2,1,'HOME','Home',true),(3,2,'KITCHEN','Kitchen',true),
(4,NULL,'OUTDOOR','Outdoor',true),(5,4,'SPORTS','Sports',true),(6,5,'TEAM','Team',true),
(7,NULL,'OFFICE','Office',true),(8,7,'WRITING','Writing',true),
(9,7,'EMPTY','Empty category',true),(10,NULL,'CLEARANCE','Clearance',true);

INSERT INTO seed_products
SELECT g, (ARRAY[3,6,8,10])[1+(g-1)%4], 'SKU-'||lpad(g::text,3,'0'), 'Product '||g,
  CASE WHEN g=1 THEN 75 WHEN g=30 THEN 0 ELSE (1+g%5)*10 END,
  CASE WHEN g>=29 THEN 0 ELSE 100+g END,
  CASE WHEN g=30 THEN DATE '2025-12-01' ELSE NULL END, g<>30
FROM generate_series(1,30) g;

INSERT INTO seed_vendors
SELECT g,'VENDOR-'||g,CASE WHEN g<=2 THEN 'Alex Rivers' ELSE 'Vendor '||g END,
  CASE WHEN g<=2 THEN NULL ELSE 'vendor'||g||'@example.test' END,
  CASE WHEN g<=2 THEN NULL WHEN g%2=0 THEN 'Boston' ELSE 'Portland' END, true
FROM generate_series(1,8) g;

INSERT INTO seed_product_vendors
SELECT p, v, 'VP-'||p||'-'||v, (10+p)::numeric,
  CASE WHEN p%4=0 THEN NULL WHEN p=5 THEN 0 ELSE 2+p%7 END,
  slot=1 AND p%3<>0
FROM generate_series(1,23) p CROSS JOIN generate_series(1,2) slot
CROSS JOIN LATERAL (SELECT 1+(p+slot-2)%7 AS v) x;

-- Store 1 / employee 1 on order 1 is an intentional historical transfer (F18).
INSERT INTO seed_orders (order_id,order_number,customer_id,store_id,employee_id,ordered_at,status,
  shipped_at,delivered_at,cancelled_at,total,notes)
SELECT g,'ORDER-'||lpad(g::text,4,'0'),
  CASE WHEN g=7 THEN NULL WHEN g BETWEEN 8 AND 12 THEN 1 ELSE 1+(g%25) END,
  CASE WHEN g=1 THEN 1 ELSE 1+g%3 END,
  CASE WHEN g=1 THEN 1 WHEN g%10=0 THEN NULL ELSE (ARRAY[2,1,7])[1+g%3] END,
  at,status,
  CASE WHEN status IN ('shipped','completed') THEN at + CASE WHEN g=6 THEN INTERVAL '0 days' ELSE INTERVAL '1 day' END END,
  CASE WHEN status='completed' THEN at + CASE WHEN g=6 THEN INTERVAL '2 hours'
    WHEN g=15 THEN INTERVAL '14 days' ELSE INTERVAL '2 days' END END,
  CASE WHEN status='cancelled' THEN at+INTERVAL '2 days' END,
  0, CASE WHEN g=1 THEN 'Synthetic historical transfer and partial refund fixture' END
FROM generate_series(1,120) g
CROSS JOIN LATERAL (SELECT CASE g
  WHEN 1 THEN TIMESTAMPTZ '2024-01-15 10:00+00' WHEN 2 THEN TIMESTAMPTZ '2024-01-15 10:00+00'
  WHEN 3 THEN TIMESTAMPTZ '2024-02-29 10:00+00' WHEN 4 THEN TIMESTAMPTZ '2024-03-31 10:00+00'
  WHEN 5 THEN TIMESTAMPTZ '2024-04-01 10:00+00' WHEN 6 THEN TIMESTAMPTZ '2024-04-03 10:00+00'
  WHEN 7 THEN TIMESTAMPTZ '2024-04-10 09:00+00' WHEN 8 THEN TIMESTAMPTZ '2024-04-10 10:00+00'
  WHEN 9 THEN TIMESTAMPTZ '2024-04-11 10:00+00' WHEN 10 THEN TIMESTAMPTZ '2024-04-12 10:00+00'
  WHEN 11 THEN TIMESTAMPTZ '2024-04-15 10:00+00' WHEN 12 THEN TIMESTAMPTZ '2024-04-10 10:00+00'
  WHEN 13 THEN TIMESTAMPTZ '2024-05-10 10:00+00' WHEN 14 THEN TIMESTAMPTZ '2024-06-10 10:00+00'
  WHEN 15 THEN TIMESTAMPTZ '2024-07-01 10:00+00' WHEN 16 THEN TIMESTAMPTZ '2024-12-31 23:59+00'
  WHEN 17 THEN TIMESTAMPTZ '2025-01-31 23:59+00' WHEN 18 THEN TIMESTAMPTZ '2025-03-31 23:59+00'
  WHEN 19 THEN TIMESTAMPTZ '2025-06-30 23:59+00' WHEN 20 THEN TIMESTAMPTZ '2025-12-31 10:00+00'
  WHEN 120 THEN TIMESTAMPTZ '2025-12-20 10:00+00'
  ELSE CASE WHEN g<71 THEN TIMESTAMPTZ '2024-05-01 10:00+00'+(g-21)*INTERVAL '3 days'
    ELSE TIMESTAMPTZ '2025-03-01 10:00+00'+(g-71)*INTERVAL '4 days' END END AS at) dates
CROSS JOIN LATERAL (SELECT CASE
  WHEN g=120 THEN 'draft' WHEN g IN (1,2,3,6,10,11,14,15,16,17,18) THEN 'completed'
  WHEN g IN (4,19) THEN 'shipped' WHEN g=13 THEN 'cancelled' WHEN g<=20 THEN 'placed'
  ELSE (ARRAY['placed','completed','shipped','cancelled'])[1+g%4] END AS status) states;

INSERT INTO seed_order_items (order_id,line_number,product_id,quantity,unit_price,discount_amount,unit_cost)
SELECT g,line,
  CASE WHEN g=6 THEN 30 WHEN g=2 THEN 2 ELSE 1+(g+line-2)%20 END,
  CASE WHEN g=1 AND line=1 THEN 2 ELSE 1 END,
  CASE WHEN g=1 THEN CASE line WHEN 1 THEN 60 ELSE 50 END
    WHEN g IN (2,4) THEN 50 WHEN g=3 THEN CASE line WHEN 1 THEN 50 ELSE 49.99 END
    WHEN g=5 THEN CASE line WHEN 1 THEN 50 ELSE 50.01 END WHEN g=6 THEN 0 ELSE 60 END,
  CASE WHEN g=1 AND line=1 THEN 20 ELSE 0 END,
  CASE WHEN g=6 OR (g=3 AND line=1) THEN NULL WHEN g=15 THEN 70 ELSE 30 END
FROM generate_series(1,119) g CROSS JOIN generate_series(1,2) line;
UPDATE seed_orders o SET total=(SELECT COALESCE(SUM(i.line_total),0) FROM seed_order_items i WHERE i.order_id=o.order_id);

-- IDs 10*order_id are the successful original charge (except free order 6).
INSERT INTO seed_payments (payment_id,order_id,refund_of_payment_id,type,status,method,amount,
  requested_at,processed_at,provider_reference,failure_reason)
SELECT o.order_id*10,o.order_id,NULL,'charge','succeeded','card',
  CASE WHEN o.order_id=14 THEN o.total/2 ELSE o.total END,
  ordered_at,ordered_at+INTERVAL '5 minutes','DEMO-CHARGE-'||o.order_id,NULL
FROM seed_orders o WHERE (status IN ('completed','shipped') AND total>0) OR order_id=13;

INSERT INTO seed_payments (payment_id,order_id,refund_of_payment_id,type,status,method,amount,
  requested_at,processed_at,provider_reference,failure_reason) VALUES
(11,1,10,'refund','succeeded','card',20,'2024-02-10 10:00+00','2024-02-10 10:05+00','DEMO-REFUND-1',NULL),
(12,1,10,'refund','succeeded','card',10,'2024-02-11 10:00+00','2024-02-11 10:05+00','DEMO-REFUND-2',NULL),
(51,5,NULL,'charge','failed','card',100.01,'2024-04-01 10:00+00','2024-04-01 10:01+00','DEMO-FAILED-5','Synthetic declined attempt'),
(52,5,NULL,'charge','pending','card',100.01,'2024-04-01 10:02+00',NULL,'DEMO-PENDING-5',NULL),
(81,8,NULL,'charge','succeeded','card',30,'2024-04-10 10:00+00','2024-04-10 10:01+00','DEMO-SPLIT-8-A',NULL),
(82,8,NULL,'charge','succeeded','card',20,'2024-04-10 10:02+00','2024-04-10 10:03+00','DEMO-SPLIT-8-B',NULL),
(121,12,NULL,'charge','pending','bank_transfer',120,'2024-04-10 10:00+00',NULL,'DEMO-PENDING-12',NULL),
(131,13,130,'refund','succeeded','card',120,'2024-05-11 10:00+00','2024-05-12 10:00+00','DEMO-CANCEL-13',NULL),
(141,14,NULL,'charge','succeeded','card',60,'2024-06-10 10:06+00','2024-06-10 10:07+00','DEMO-SPLIT-14',NULL),
(142,14,140,'refund','succeeded','card',60,'2024-06-20 10:00+00','2024-06-20 10:01+00','DEMO-REFUND-14-A',NULL),
(143,14,141,'refund','succeeded','card',60,'2024-06-20 10:02+00','2024-06-20 10:03+00','DEMO-REFUND-14-B',NULL),
(201,20,NULL,'charge','failed','cash',120,'2025-12-31 10:00+00','2025-12-31 10:01+00',NULL,'Synthetic failed cash collection');

-- Detect changed canonical rows BEFORE inserting anything. Extra non-canonical rows
-- are preserved. Natural-key collisions fail via real UNIQUE constraints, not ignored.
DO $$
DECLARE t text; keys text; difference boolean; cols text;
BEGIN
  FOREACH t IN ARRAY ARRAY['customers','stores','employees','categories','products','vendors',
      'product_vendors','orders','order_items','payments'] LOOP
    keys := CASE t WHEN 'product_vendors' THEN 'd.product_id=s.product_id AND d.vendor_id=s.vendor_id'
      WHEN 'order_items' THEN 'd.order_id=s.order_id AND d.line_number=s.line_number'
      ELSE format('d.%I=s.%I', CASE t WHEN 'categories' THEN 'category_id'
        ELSE regexp_replace(t,'s$','')||'_id' END,
        CASE t WHEN 'categories' THEN 'category_id' ELSE regexp_replace(t,'s$','')||'_id' END) END;
    -- employees -> employee_id, customers -> customer_id, etc.
    EXECUTE format('SELECT EXISTS (SELECT FROM sales_orders_v1.%I d JOIN pg_temp.%I s ON %s WHERE to_jsonb(d) IS DISTINCT FROM to_jsonb(s))',t,'seed_'||t,keys) INTO difference;
    IF difference THEN RAISE EXCEPTION 'Canonical seed conflict in %. No rows were overwritten; use a new workspace or explicit migration.',t; END IF;
  END LOOP;
  FOREACH t IN ARRAY ARRAY['customers','stores','employees','categories','products','vendors',
      'product_vendors','orders','order_items','payments'] LOOP
    SELECT string_agg(quote_ident(attname),', ' ORDER BY attnum) INTO cols
      FROM pg_attribute WHERE attrelid=format('sales_orders_v1.%I',t)::regclass
      AND attnum>0 AND NOT attisdropped AND attgenerated='';
    EXECUTE format('INSERT INTO sales_orders_v1.%I (%s) SELECT %s FROM pg_temp.%I ON CONFLICT ON CONSTRAINT %I DO NOTHING',t,cols,cols,'seed_'||t,'pk_'||t);
  END LOOP;
END $$;

-- Advance identities without rewinding sequences used by extra learner rows.
DO $$
DECLARE t text; col text; sequence_name text; maximum bigint; previous bigint;
BEGIN
  FOREACH t IN ARRAY ARRAY['customers','stores','employees','categories','products','vendors','orders','payments'] LOOP
    col := CASE t WHEN 'categories' THEN 'category_id' ELSE regexp_replace(t,'s$','')||'_id' END;
    sequence_name := pg_get_serial_sequence('sales_orders_v1.'||t,col);
    EXECUTE format('SELECT max(%I) FROM sales_orders_v1.%I',col,t) INTO maximum;
    EXECUTE format('SELECT last_value FROM %s',sequence_name) INTO previous;
    PERFORM setval(sequence_name, GREATEST(maximum,previous), true);
  END LOOP;
END $$;
COMMIT;
