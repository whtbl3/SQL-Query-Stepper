#!/usr/bin/env python3
"""Real PostgreSQL tests. stdlib only; psql or socket-free postgres --single.

Never point --single at an existing cluster: it ALWAYS creates its own temporary cluster.
--psql requires an explicit PGDATABASE; SQL mutations are rolled back or use owned probes.
"""

import argparse
import base64
import hashlib
import json
import os
import re
import select
import subprocess
import tempfile
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLES = [
    "customers",
    "stores",
    "employees",
    "categories",
    "products",
    "vendors",
    "product_vendors",
    "orders",
    "order_items",
    "payments",
]


class Database:
    def __init__(self, args, data=None):
        self.args, self.data, self.notices = args, data, []
        if args.single:
            self.command = [
                str(Path(args.pg_bin) / "postgres"),
                "--single",
                "-j",
                "-D",
                str(data),
                "-c",
                "timezone=UTC",
                "-c",
                "log_min_messages=notice",
                "postgres",
            ]
        else:
            self.command = [args.psql_bin]
            self.command += ["-X", "-v", "ON_ERROR_STOP=1", "-qAt"]

    def execute(self, sql, expected_error=None):
        # Single-user -j has no SQL-aware delimiter. Remove blank lines, then EOF sends
        # the entire script. No schema/seed/test string relies on embedded blank lines.
        if self.args.single:
            sql = re.sub(r"\n[ \t]*\n", "\n", sql)
        result = subprocess.run(
            self.command, input=sql, text=True, capture_output=True, timeout=90, check=False
        )
        failed = result.returncode != 0 or re.search(r"\b(?:ERROR|FATAL|PANIC):", result.stderr)
        if expected_error:
            if not failed or expected_error not in result.stderr:
                raise RuntimeError(f"Expected database error {expected_error!r}: {result.stderr}")
        elif failed:
            raise RuntimeError(f"PostgreSQL failed:\n{result.stderr}\n{result.stdout[-1000:]}")
        self.notices.extend(re.findall(r"NOTICE:\s+PASS: (.+)", result.stderr))
        return result.stdout

    def scalar(self, expression):
        # Base64 is just an output framing convention, not an evaluator/database mock.
        sql = (
            "SELECT replace(encode(convert_to(("
            + expression
            + ")::text,'UTF8'),'base64'), E'\\n','') AS chalkline_result;"
        )
        output = self.execute(sql)
        if self.args.single:
            match = re.search(r'chalkline_result = "([A-Za-z0-9+/=]*)"', output)
            if not match:
                raise RuntimeError(f"Missing scalar result: {output}")
            encoded = match[1]
        else:
            encoded = output.strip()
        return base64.b64decode(encoded).decode()

    def fingerprint(self, schema="sales_orders_v1"):
        parts = [
            f"(SELECT COALESCE(string_agg(to_jsonb(t)::text,'|' "
            f"ORDER BY to_jsonb(t)::text COLLATE \"C\"),'') FROM {schema}.{t} t)"
            for t in TABLES
        ]
        return self.scalar("md5(concat_ws('|' ," + ",".join(parts) + "))")

    def initialize(self, schema="sales_orders_v1"):
        for filename in ["schema.sql", "seed.sql"]:
            self.execute((HERE / filename).read_text().replace("sales_orders_v1", schema))


def check_catalog(db):
    """Independent dictionary/ERD comparison against actual PostgreSQL catalogs."""
    text = (HERE / "DATA_DICTIONARY.md").read_text()
    sections = re.split(r"^## `([a-z_]+)`\s*$", text, flags=re.M)
    expected = {}
    for i in range(1, len(sections), 2):
        table, body = sections[i : i + 2]
        block = body.split("| Column", 1)[1].split("\n\n", 1)[0]
        expected[table] = [
            list(map(str.strip, line.strip("|").split("|")))[:4]
            for line in block.splitlines()
            if re.match(r"^\| [a-z]", line)
        ]
    raw = db.scalar("""SELECT json_agg(x ORDER BY table_name,ordinal_position) FROM (
      SELECT table_name,column_name,is_nullable,ordinal_position,
             CASE WHEN data_type='character varying' THEN 'varchar('||character_maximum_length||')'
                  WHEN data_type='numeric' THEN
                       'numeric('||numeric_precision||','||numeric_scale||')'
                  WHEN data_type='timestamp with time zone' THEN 'timestamptz'
                  ELSE data_type END AS type,
             is_identity,is_generated,column_default
      FROM information_schema.columns WHERE table_schema='sales_orders_v1') x""")
    actual = json.loads(raw)
    assert len(actual) == 78
    assert {r["table_name"] for r in actual} == set(expected)
    for table, columns in expected.items():
        rows = [row for row in actual if row["table_name"] == table]
        assert [r["column_name"] for r in rows] == [c[0] for c in columns], table
        for row, (name, typ, nullable, default) in zip(rows, columns, strict=True):
            assert row["type"] == typ and row["is_nullable"] == (
                "NO" if nullable == "NN" else "YES"
            ), (table, name, row)
            assert (row["is_identity"] == "YES") == (default == "ID"), (table, name)
            assert (row["is_generated"] == "ALWAYS") == (default == "generated STORED"), (
                table,
                name,
            )
            if default == "—":
                assert row["column_default"] is None, (table, name)
    raw = db.scalar("""SELECT json_agg(x) FROM (
      SELECT c.conname,child.relname AS child,parent.relname AS parent,
             c.confdeltype AS delete_action,c.confupdtype AS update_action,c.condeferrable,
             (SELECT string_agg(a.attname,',' ORDER BY k.n) FROM unnest(c.conkey)
               WITH ORDINALITY k(id,n)
               JOIN pg_attribute a ON a.attrelid=c.conrelid AND a.attnum=k.id) AS child_columns,
             (SELECT string_agg(a.attname,',' ORDER BY k.n) FROM unnest(c.confkey)
               WITH ORDINALITY k(id,n)
               JOIN pg_attribute a ON a.attrelid=c.confrelid AND a.attnum=k.id) AS parent_columns
      FROM pg_constraint c JOIN pg_class child ON child.oid=c.conrelid
        JOIN pg_class parent ON parent.oid=c.confrelid
      WHERE c.connamespace='sales_orders_v1'::regnamespace AND c.contype='f') x""")
    foreign_keys = json.loads(raw)
    expected_fk = [
        ("orders", "customer_id", "customers", "customer_id", "r"),
        ("employees", "store_id", "stores", "store_id", "r"),
        ("employees", "manager_id", "employees", "employee_id", "n"),
        ("categories", "parent_category_id", "categories", "category_id", "r"),
        ("products", "category_id", "categories", "category_id", "r"),
        ("product_vendors", "product_id", "products", "product_id", "c"),
        ("product_vendors", "vendor_id", "vendors", "vendor_id", "c"),
        ("orders", "store_id", "stores", "store_id", "r"),
        ("orders", "employee_id", "employees", "employee_id", "n"),
        ("order_items", "order_id", "orders", "order_id", "c"),
        ("order_items", "product_id", "products", "product_id", "r"),
        ("payments", "order_id", "orders", "order_id", "r"),
        ("payments", "order_id,refund_of_payment_id", "payments", "order_id,payment_id", "r"),
    ]
    assert {
        (f["child"], f["child_columns"], f["parent"], f["parent_columns"], f["delete_action"])
        for f in foreign_keys
    } == set(expected_fk)
    assert all(not f["condeferrable"] and f["update_action"] == "a" for f in foreign_keys)
    registry = json.loads((HERE.parents[1] / "content/datasets.json").read_text())[
        "sales_orders_v1"
    ]
    assert {t["name"] for t in registry["tables"]} == set(expected)
    for table in registry["tables"]:
        assert [c.split()[0] for c in table["columns"]] == [c[0] for c in expected[table["name"]]]
    assert len(registry["relationships"]) == 13
    return (
        "78 columns/types/nullability/identity/generated, "
        "13 FK targets/actions and public metadata matched"
    )


def test_replay(db):
    probe = "chalkline_probe_" + uuid.uuid4().hex
    try:
        db.initialize(probe)
        db.execute(
            f"INSERT INTO {probe}.customers(customer_id,name,joined_on) "
            "VALUES(900001,'Replay sentinel',DATE '2020-01-01'); "
            f"SELECT setval('{probe}.customers_customer_id_seq',1000000,true);"
        )
        before = db.fingerprint(probe)
        db.initialize(probe)
        assert db.fingerprint(probe) == before, "Replay changed existing rows"
        assert int(db.scalar(f"SELECT nextval('{probe}.customers_customer_id_seq')")) > 1000000
        db.execute(
            f"UPDATE {probe}.customers SET name='Deliberate seed conflict' WHERE customer_id=30;"
        )
        changed = db.fingerprint(probe)
        db.execute(
            (HERE / "seed.sql").read_text().replace("sales_orders_v1", probe),
            expected_error="Canonical seed conflict",
        )
        assert db.fingerprint(probe) == changed, "Failed seed was not atomic"
        db.execute(
            f"UPDATE {probe}.customers SET name='Customer 30' WHERE customer_id=30; "
            f"DELETE FROM {probe}.customers WHERE customer_id=30; "
            f"INSERT INTO {probe}.customers(customer_id,name,email,joined_on) "
            "VALUES(900002,'Natural key sentinel','customer30@example.test',DATE '2020-01-01');"
        )
        occupied = db.fingerprint(probe)
        db.execute(
            (HERE / "seed.sql").read_text().replace("sales_orders_v1", probe),
            expected_error="uq_customers_email",
        )
        assert db.fingerprint(probe) == occupied, "Natural-key conflict was not atomic"

    finally:
        db.execute(f"DROP SCHEMA IF EXISTS {probe} CASCADE;")
    return (
        "replay preserves extra rows and advanced identities; "
        "canonical and natural-key conflicts fail atomically"
    )


def two_sessions(db, schema, read_expression, writes):
    clients = []
    try:
        for _ in range(2):
            p = subprocess.Popen(
                db.command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )
            clients.append(p)
            p.stdin.write(
                f"SET search_path={schema},pg_catalog; BEGIN; "
                f"SELECT 'READY:'||({read_expression})::text;\n"
            )
            p.stdin.flush()
        snapshots = []
        for p in clients:
            if not select.select([p.stdout], [], [], 20)[0]:
                raise RuntimeError("Timed out waiting for concurrent-session read barrier")
            snapshots.append(p.stdout.readline().strip())
        assert snapshots[0].startswith("READY:") and snapshots[0] == snapshots[1], snapshots
        # Both transactions have already read the same value. Serializing the writes
        # AFTER that barrier reproduces stale decisions without timing-dependent sleeps.
        for p, sql in zip(clients, writes, strict=True):
            stdout, stderr = p.communicate(sql + "; COMMIT;\n", timeout=20)
            if p.returncode:
                raise RuntimeError(f"Concurrent probe failed: {stderr} {stdout}")
    finally:
        for p in clients:
            if p.poll() is None:
                p.kill()
            p.wait()


def test_concurrency(db):
    if db.args.single:
        return {
            "status": "NOT RUN",
            "reason": (
                "Single-user PostgreSQL has no real concurrent sessions; sandbox denies sockets."
            ),
        }
    probe = "chalkline_concurrency_" + uuid.uuid4().hex
    try:
        db.initialize(probe)
        two_sessions(
            db,
            probe,
            "SELECT COALESCE(sum(amount),0) FROM payments "
            "WHERE order_id=9 AND type='charge' AND status='succeeded'",
            [
                "INSERT INTO payments(payment_id,order_id,type,status,method,amount,"
                "requested_at,processed_at) "
                "VALUES(900001,9,'charge','succeeded','card',80,"
                "'2024-04-11 10:00+00','2024-04-11 10:01+00')",
                "INSERT INTO payments(payment_id,order_id,type,status,method,amount,"
                "requested_at,processed_at) "
                "VALUES(900002,9,'charge','succeeded','card',80,"
                "'2024-04-11 10:00+00','2024-04-11 10:01+00')",
            ],
        )
        assert db.scalar(f"SELECT sum(amount)>120 FROM {probe}.payments WHERE order_id=9") == "true"
        two_sessions(
            db,
            probe,
            "SELECT count(*) FROM employees WHERE employee_id IN(2,7) AND manager_id IS NULL",
            [
                "UPDATE employees SET manager_id=7 WHERE employee_id=2",
                "UPDATE employees SET manager_id=2 WHERE employee_id=7",
            ],
        )
        assert (
            db.scalar(
                f"SELECT count(*)=2 FROM {probe}.employees "
                "WHERE (employee_id,manager_id) IN((2,7),(7,2))"
            )
            == "true"
        )
        db.execute(f"UPDATE {probe}.products SET stock_quantity=1 WHERE product_id=29;")
        two_sessions(
            db,
            probe,
            "SELECT stock_quantity FROM products WHERE product_id=29",
            [
                "UPDATE products SET stock_quantity=0 WHERE product_id=29",
                "UPDATE products SET stock_quantity=0 WHERE product_id=29",
            ],
        )
        assert (
            db.scalar(f"SELECT stock_quantity=0 FROM {probe}.products WHERE product_id=29")
            == "true"
        )
    finally:
        db.execute(f"DROP SCHEMA IF EXISTS {probe} CASCADE;")
    return {
        "status": "GAPS CONFIRMED",
        "cases": [
            "stale overpayment decisions",
            "concurrent manager cycle",
            "lost stock reservation intent",
        ],
        "note": "These reproduce missing guards, not protection against races.",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--single", action="store_true")
    mode.add_argument("--psql", action="store_true")
    p.add_argument("--pg-bin", default=os.environ.get("CHALKLINE_PG_BIN", ""))
    p.add_argument("--psql-bin", default="psql")
    p.add_argument("--report", type=Path)
    args = p.parse_args()
    if args.single and not args.pg_bin:
        p.error("--single requires --pg-bin or CHALKLINE_PG_BIN")
    if args.psql and not os.environ.get("PGDATABASE"):
        p.error("--psql requires explicit PGDATABASE; no default database is chosen")
    with tempfile.TemporaryDirectory(prefix="chalkline-pg-test-") as scratch:
        data = Path(scratch) / "cluster"
        if args.single:
            result = subprocess.run(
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
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            if result.returncode:
                raise RuntimeError(result.stderr)
        db = Database(args, data)
        version = db.scalar("SELECT version()")
        assert int(db.scalar("SELECT current_setting('server_version_num')")) >= 160000
        db.initialize()
        original = db.fingerprint()
        seed_manifest = json.loads((HERE / "SEED_MANIFEST.json").read_text())
        assert original == seed_manifest["expected_baseline_fingerprint"], (
            "Seed data differs from revision 1"
        )
        inventory = json.loads(
            db.scalar("""SELECT json_object_agg(product_id,opening) FROM (
          SELECT p.product_id, p.stock_quantity+COALESCE(sum(i.quantity)
            FILTER(WHERE o.status IN('placed','shipped','completed')),0) AS opening
          FROM sales_orders_v1.products p
          LEFT JOIN sales_orders_v1.order_items i USING(product_id)
          LEFT JOIN sales_orders_v1.orders o USING(order_id)
          GROUP BY p.product_id,p.stock_quantity) x""")
        )
        assert inventory == seed_manifest["opening_stock_assumption"], (
            "Opening stock reconciliation failed"
        )
        db.initialize()
        assert original == db.fingerprint(), "Second initialization changed rows"
        catalog = check_catalog(db)
        helpers = (HERE / "tests/assertions.sql").read_text()
        test_sql = (HERE / "tests/test_dataset.sql").read_text()
        db.execute(helpers + "\n" + test_sql)
        declared = len(re.findall(r"SELECT pg_temp\.(?:assert_test|rejects)\(", test_sql))
        assert len(db.notices) == declared, "SQL assertion count differs from declared tests"
        assert original == db.fingerprint(), "Tests left baseline mutations"
        replay = test_replay(db)
        concurrency = test_concurrency(db)
        counts = {t: int(db.scalar(f"SELECT count(*) FROM sales_orders_v1.{t}")) for t in TABLES}
        assert counts == seed_manifest["counts"], "Seed row counts changed"
        report = {
            "engine": version,
            "mode": "single-user real PostgreSQL" if args.single else "multi-user PostgreSQL",
            "schema_seed_replay": "PASS",
            "catalog_and_metadata": catalog,
            "sql_assertions_passed": len(db.notices),
            "assertions": db.notices,
            "baseline_rows_unchanged": "PASS",
            "opening_stock_reconciliation": "PASS",
            "idempotency_and_conflict_test": replay,
            "counts": counts,
            "baseline_fingerprint": original,
            "concurrency": concurrency,
            "schema_sha256": hashlib.sha256((HERE / "schema.sql").read_bytes()).hexdigest(),
            "seed_sha256": hashlib.sha256((HERE / "seed.sql").read_bytes()).hexdigest(),
            "transaction_guards_implemented": False,
        }
        output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.report:
            args.report.write_text(output)
        print(output)


if __name__ == "__main__":
    main()
