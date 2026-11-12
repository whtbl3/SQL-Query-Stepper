"""Explicit native-host provisioning. Never run on API requests or during frontend builds."""

import json
import os
import secrets
import time
from pathlib import Path

import psycopg2
from psycopg2 import sql

from sqlstepper.pg_runner import ROLE, ROOT, RunnerError, verify_reader


def main():
    state = ROOT / ".local/sales-orders-postgres"
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    passfile = state / "reader.pgpass"
    configfile = state / "runner.json"
    # PG* here are ADMIN environment from manage.sh, never used by learner execution.
    admin = psycopg2.connect(connect_timeout=3)
    admin.autocommit = True
    try:
        with admin.cursor() as cursor:
            cursor.execute("SELECT rolsuper FROM pg_roles WHERE rolname=current_user")
            if cursor.fetchone() != (True,):
                raise RuntimeError("Runner provisioning requires an administrator connection.")
        with admin.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(),current_setting('port'),current_setting('hba_file')"
            )
            database, port, hba_name = cursor.fetchone()
            host = admin.info.host
            if database != "chalkline_sales_orders":
                raise RuntimeError("Use the dedicated chalkline_sales_orders database.")
            cursor.execute((ROOT / "datasets/sales_orders_v1/runner/roles.sql").read_text())
            if passfile.exists():
                password = passfile.read_text().strip().rsplit(":", 1)[1]
            else:
                password = secrets.token_urlsafe(32)
            cursor.execute("SET password_encryption='scram-sha-256'")
            cursor.execute(
                sql.SQL("ALTER ROLE {} PASSWORD {}").format(
                    sql.Identifier(ROLE), sql.Literal(password)
                )
            )
            hba = Path(hba_name).resolve()
            managed = state / "data/pg_hba.conf"
            if hba == managed.resolve():
                rule = f"local {database} {ROLE} scram-sha-256"
                lines = [line for line in hba.read_text().splitlines() if line.strip() != rule]
                hba.write_text(rule + "\n" + "\n".join(lines) + "\n")
                cursor.execute("SELECT pg_reload_conf()")
            # External servers: administrator manages HBA/SCRAM separately. Never edit system HBA.

        def escape(value):
            return str(value).replace("\\", "\\\\").replace(":", "\\:")

        record = ":".join(map(escape, [host, port, database, ROLE, password])) + "\n"
        fd = os.open(passfile, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as file:
            file.write(record)
        os.chmod(passfile, 0o600)
        config = {
            "host": host,
            "port": port,
            "dbname": database,
            "user": ROLE,
            "passfile": str(passfile),
        }
        # Verify the real login before advertising configuration to the backend.
        for attempt in range(10):
            try:
                with psycopg2.connect(**config, connect_timeout=3) as reader:
                    reader.set_session(readonly=True)
                    with reader.cursor() as cursor:
                        verify_reader(cursor)
                break
            except psycopg2.OperationalError:
                if attempt == 9:
                    raise
                time.sleep(0.05)  # pg_reload_conf signals the server asynchronously.

        temporary = configfile.with_suffix(".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as file:
            json.dump(config, file)
        temporary.replace(configfile)
    finally:
        admin.close()
    print(f"Read-only PostgreSQL runner configured: {configfile}")


if __name__ == "__main__":
    try:
        main()
    except (psycopg2.Error, OSError, RuntimeError, ValueError, RunnerError):
        raise SystemExit(
            "Runner provisioning failed. Check admin PG* connection and the local "
            "chalkline_reader SCRAM rule. Credentials were not printed."
        ) from None
