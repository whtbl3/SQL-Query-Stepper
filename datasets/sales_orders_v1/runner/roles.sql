-- Provision ONLY in a dedicated Chalkline learning database, as PostgreSQL superuser.
-- Changes PUBLIC TEMP/CREATE/EXECUTE rights in this database/dataset, not other databases.
-- No password literal here. pg_setup.py stores native credentials outside version control.
BEGIN;
DO $$ BEGIN
  IF obj_description(to_regnamespace('sales_orders_v1'),'pg_namespace')
     IS DISTINCT FROM 'Chalkline sales_orders_v1 schema revision 1' THEN
    RAISE EXCEPTION 'Initialize the recognized dataset first';
  END IF;
  IF EXISTS(SELECT FROM pg_roles WHERE rolname='chalkline_reader') THEN
    IF shobj_description((SELECT oid FROM pg_roles WHERE rolname='chalkline_reader'),'pg_authid')
       IS DISTINCT FROM 'Chalkline managed read-only runner v1' THEN
      RAISE EXCEPTION 'Refusing to adopt an unrecognized chalkline_reader role';
    END IF;
  ELSE
    CREATE ROLE chalkline_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
      NOINHERIT NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 4;
    COMMENT ON ROLE chalkline_reader IS 'Chalkline managed read-only runner v1';
  END IF;
  IF EXISTS(SELECT FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname='chalkline_reader')) THEN
    RAISE EXCEPTION 'Reader must not be a member of another role';
  END IF;
  IF EXISTS(SELECT FROM pg_namespace WHERE nspname='sales_orders_v1'
      AND nspowner=(SELECT oid FROM pg_roles WHERE rolname='chalkline_reader')) THEN
    RAISE EXCEPTION 'Reader must not own the dataset';
  END IF;
  EXECUTE format('REVOKE TEMPORARY, CREATE ON DATABASE %I FROM PUBLIC',current_database());
  EXECUTE format('REVOKE ALL ON DATABASE %I FROM chalkline_reader',current_database());
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO chalkline_reader',current_database());
END $$;
ALTER ROLE chalkline_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
  NOINHERIT NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 4;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM chalkline_reader;
REVOKE CREATE ON SCHEMA sales_orders_v1 FROM PUBLIC;
REVOKE ALL ON SCHEMA sales_orders_v1 FROM chalkline_reader;
GRANT USAGE ON SCHEMA sales_orders_v1 TO chalkline_reader;
REVOKE ALL ON ALL TABLES IN SCHEMA sales_orders_v1 FROM PUBLIC, chalkline_reader;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA sales_orders_v1 FROM PUBLIC, chalkline_reader;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA sales_orders_v1 FROM PUBLIC, chalkline_reader;
GRANT SELECT ON sales_orders_v1.customers, sales_orders_v1.stores,
  sales_orders_v1.employees, sales_orders_v1.categories, sales_orders_v1.products,
  sales_orders_v1.vendors, sales_orders_v1.product_vendors, sales_orders_v1.orders,
  sales_orders_v1.order_items, sales_orders_v1.payments TO chalkline_reader;
-- No grants on future tables or sequences; schema additions require explicit review.
ALTER ROLE chalkline_reader SET default_transaction_read_only=on;
ALTER ROLE chalkline_reader SET search_path=pg_catalog,sales_orders_v1;
ALTER ROLE chalkline_reader SET timezone='UTC';
ALTER ROLE chalkline_reader SET statement_timeout='2s';
ALTER ROLE chalkline_reader SET lock_timeout='250ms';
ALTER ROLE chalkline_reader SET idle_in_transaction_session_timeout='2s';
ALTER ROLE chalkline_reader SET work_mem='4MB';
ALTER ROLE chalkline_reader SET temp_file_limit='16MB';
ALTER ROLE chalkline_reader SET max_parallel_workers_per_gather=0;
ALTER ROLE chalkline_reader SET jit=off;
COMMIT;
