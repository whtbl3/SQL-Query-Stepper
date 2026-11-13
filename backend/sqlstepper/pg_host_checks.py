"""Run on native HOST after runner-init. Produces credential-free multi-user evidence."""

import json
import os
import subprocess
import sys

import psycopg2

from sqlstepper.pg_runner import ROOT, connection_options, verify_reader


def main():
    directory = ROOT / "datasets/sales_orders_v1/runner"
    # Real LOGIN, not SET ROLE from a superuser. This must fail on wrong credentials/ACLs.
    connection = psycopg2.connect(**connection_options())
    try:
        connection.set_session(readonly=True)
        with connection.cursor() as cursor:
            verify_reader(cursor)
            cursor.execute("SELECT version(),current_user,session_user,current_database()")
            version, user, session, database = cursor.fetchone()
    finally:
        connection.rollback()
        connection.close()
    dataset_report = directory / "HOST_DATASET_RESULTS.json"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "datasets/sales_orders_v1/run_tests.py"),
            "--psql",
            "--report",
            str(dataset_report),
        ],
        check=True,
    )
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests/test_pg_live.py"],
        cwd=ROOT / "backend",
        env={**os.environ, "CHALKLINE_TEST_POSTGRES": "1"},
        check=False,
        capture_output=True,
        text=True,
        timeout=180,
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    dataset = json.loads(dataset_report.read_text())
    report = {
        "engine": version,
        "mode": "native PostgreSQL multi-user real login",
        "current_user": user,
        "session_user": session,
        "database": database,
        "reader_privilege_audit": "PASS",
        "dataset_sql_assertions": dataset["sql_assertions_passed"],
        "dataset_concurrency": dataset["concurrency"],
        "api_live_tests_exit_code": result.returncode,
        "api_live_tests": "PASS" if result.returncode == 0 else "FAIL",
        "pytest_summary": result.stdout.strip().splitlines()[-1] if result.stdout.strip() else "",
        "automatic_grading": False,
        "ddl_dml_workspaces": False,
    }
    (directory / "HOST_RESULTS.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    )
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
