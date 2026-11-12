-- Test helpers are session-local; no extensions or persistent test objects.
CREATE OR REPLACE FUNCTION pg_temp.assert_test(label text, passed boolean) RETURNS void
LANGUAGE plpgsql AS $$ BEGIN
  IF passed IS DISTINCT FROM true THEN RAISE EXCEPTION 'FAIL: %',label; END IF;
  RAISE NOTICE 'PASS: %',label;
END $$;

CREATE OR REPLACE FUNCTION pg_temp.rejects(label text, statement text, expected_state text)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE rejected boolean := false;
BEGIN
  BEGIN
    EXECUTE statement;
  EXCEPTION WHEN OTHERS THEN
    IF SQLSTATE <> expected_state THEN RAISE EXCEPTION 'FAIL: % expected SQLSTATE %, got %: %',label,expected_state,SQLSTATE,SQLERRM; END IF;
    rejected := true;
  END;
  PERFORM pg_temp.assert_test(label,rejected);
END $$;
