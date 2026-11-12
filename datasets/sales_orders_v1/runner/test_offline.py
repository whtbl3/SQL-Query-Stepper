#!/usr/bin/env python3
"""Real PostgreSQL single-user role/SQL checks; explicitly not a multi-user API report."""

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "backend"))
from sqlstepper.pg_policy import TABLES, compile_query  # noqa: E402
from sqlstepper.pg_runner import ROLE, verify_reader  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pg-bin", required=True)
    p.add_argument("--report", type=Path)
    args = p.parse_args()
    spec = importlib.util.spec_from_file_location("dataset_checks", HERE.parent / "run_tests.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix="chalkline-runner-acl-") as temporary:
        data = Path(temporary) / "data"
        subprocess.run(
            [
                str(Path(args.pg_bin) / "initdb"),
                "-D",
                str(data),
                "-A",
                "trust",
                "-U",
                "chalkline_test",
                "--encoding=UTF8",
                "--locale=C",
            ],
            check=True,
            capture_output=True,
        )
        db = module.Database(SimpleNamespace(single=True, pg_bin=args.pg_bin), data)
        db.initialize()
        fingerprint = db.fingerprint()
        db.execute((HERE / "roles.sql").read_text())
        db.execute((HERE / "roles.sql").read_text())
        db.execute((HERE / "test_role.sql").read_text())

        class CaptureAudit:
            def __init__(self):
                self.calls = []

            def execute(self, query, parameters=None):
                self.calls.append((query, parameters))

            def fetchone(self):
                if len(self.calls) == 1:
                    return (ROLE, ROLE, False, False, False, False, False, False, 4, *([False] * 7))
                return ("16MB",) if len(self.calls) == 2 else ("on",)

        capture = CaptureAudit()
        verify_reader(capture)
        query, parameters = capture.calls[0]
        query = query.replace("%s", str(parameters[0])).replace("%%", "%")
        audit = (
            "SELECT count(*) FROM (" + query + ") q(cu,su,su_flag,db_flag,role_flag,repl,"
            "bypass,inherit,conn_limit,membership,temp,owner,create_priv,"
            "write_priv,seq_priv,funcs) "
            "WHERE cu='chalkline_reader' AND su='chalkline_reader' AND NOT su_flag "
            "AND NOT db_flag AND NOT role_flag AND NOT repl AND NOT bypass AND NOT inherit "
            "AND conn_limit=4 AND NOT membership AND NOT temp AND NOT owner AND NOT create_priv "
            "AND NOT write_priv AND NOT seq_priv AND NOT funcs"
        )
        db.execute(
            "SET SESSION AUTHORIZATION chalkline_reader; BEGIN READ ONLY; "
            "DO $$ DECLARE n int; BEGIN "
            + audit.replace("SELECT count(*)", "SELECT count(*) INTO n", 1)
            + "; IF n<>1 THEN RAISE EXCEPTION 'FAIL privilege audit'; END IF; "
            "RAISE NOTICE 'PASS: actual backend privilege audit SQL'; END $$; "
            "ROLLBACK; RESET SESSION AUTHORIZATION;"
        )

        queries = [
            (
                "SELECT COUNT(*) FROM customers c WHERE EXISTS(SELECT 1 FROM orders o "
                "WHERE o.customer_id=c.customer_id)",
                1,
            ),
            ("WITH months(d) AS(VALUES(DATE '2024-01-01')) SELECT * FROM months", 1),
            ("SELECT customer_id,name FROM customers ORDER BY customer_id", 30),
            (
                "SELECT c.customer_id,count(o.order_id) FROM customers c LEFT JOIN orders o "
                "USING(customer_id) GROUP BY c.customer_id",
                30,
            ),
            ("WITH x AS(SELECT total FROM orders) SELECT SUM(total) FROM x", 1),
            (
                "SELECT order_id,ROW_NUMBER() OVER(ORDER BY order_id),SUM(total) OVER(ORDER "
                "BY order_id) FROM orders",
                120,
            ),
        ]
        for query, expected in queries:
            compiled = compile_query(query, set(TABLES))
            # --single does not apply login defaults; explicitly establish transaction mode.
            db.execute(
                "SET SESSION AUTHORIZATION chalkline_reader; BEGIN READ ONLY; "
                "DO $$ DECLARE n bigint; BEGIN SELECT count(*) INTO n FROM (" + compiled + ") x; "
                f"IF n<>{expected} THEN RAISE EXCEPTION 'FAIL compiled query count'; END IF; "
                "RAISE NOTICE 'PASS: compiled query executes as reader'; END $$; "
                "ROLLBACK; RESET SESSION AUTHORIZATION;"
            )
        assert fingerprint == db.fingerprint()
        assert len(db.notices) == 18, "Missing role/audit/compiled-query assertions"
        report = {
            "engine": db.scalar("SELECT version()"),
            "mode": "real PostgreSQL single-user; SESSION AUTHORIZATION reader",
            "role_sql_replay": "PASS",
            "role_assertions": db.notices,
            "compiled_select_join_cte_window": "6 PASS",
            "baseline_unchanged": "PASS",
            "api_driver_login": "NOT RUN: sandbox denies socket connections",
            "multi_user_concurrency": "NOT RUN",
        }
        output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
        if args.report:
            args.report.write_text(output)
        print(output)


if __name__ == "__main__":
    main()
