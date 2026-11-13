-- Offline/native ACL proof using a real PostgreSQL backend. This is not a login/API test.
-- roles.sql must already have been run by the administrator of this isolated database.
SET SESSION AUTHORIZATION chalkline_reader;
SET default_transaction_read_only=off;
BEGIN READ WRITE;
DO $$
DECLARE statement text; rejected boolean;
BEGIN
  IF current_user<>'chalkline_reader' OR session_user<>'chalkline_reader' THEN
    RAISE EXCEPTION 'FAIL reader identity';
  END IF;
  IF (SELECT rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls
      FROM pg_roles WHERE rolname=current_user) THEN RAISE EXCEPTION 'FAIL elevated reader'; END IF;
  RAISE NOTICE 'PASS: reader identity and no elevated flags';
  FOREACH statement IN ARRAY ARRAY[
    'UPDATE sales_orders_v1.customers SET name=name WHERE customer_id=1',
    'DELETE FROM sales_orders_v1.orders WHERE order_id=-1',
    'TRUNCATE sales_orders_v1.customers',
    'CREATE TABLE sales_orders_v1.forbidden(a int)',
    'CREATE TABLE public.forbidden(a int)',
    'CREATE TEMP TABLE forbidden(a int)',
    'SELECT nextval(''sales_orders_v1.customers_customer_id_seq'')',
    'SET ROLE pg_read_server_files'
  ] LOOP
    rejected:=false;
    BEGIN EXECUTE statement;
    EXCEPTION WHEN insufficient_privilege THEN rejected:=true;
    END;
    IF NOT rejected THEN RAISE EXCEPTION 'FAIL write ACL: %',statement; END IF;
    RAISE NOTICE 'PASS: reader denied %',split_part(statement,' ',1);
  END LOOP;
  IF (SELECT count(*) FROM sales_orders_v1.customers)<>30 THEN RAISE EXCEPTION 'FAIL customers'; END IF;
  IF (SELECT count(*) FROM sales_orders_v1.orders)<>120 THEN RAISE EXCEPTION 'FAIL orders'; END IF;
  RAISE NOTICE 'PASS: seed counts unchanged';
END $$;
ROLLBACK;
BEGIN READ ONLY;
DO $$ BEGIN
  IF current_setting('transaction_read_only')<>'on' THEN RAISE EXCEPTION 'FAIL readonly'; END IF;
  IF (SELECT sum(total) FROM sales_orders_v1.orders) IS NULL THEN RAISE EXCEPTION 'FAIL read'; END IF;
  RAISE NOTICE 'PASS: read-only transaction can read dataset';
END $$;
DECLARE chalkline_result CURSOR FOR SELECT customer_id,name FROM sales_orders_v1.customers ORDER BY customer_id;
FETCH 1 FROM chalkline_result;
CLOSE chalkline_result;
ROLLBACK;
RESET SESSION AUTHORIZATION;
