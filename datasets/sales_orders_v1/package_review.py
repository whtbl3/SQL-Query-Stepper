#!/usr/bin/env python3
"""Create app/chalkline-review.zip using source-only allowlists; never collect secrets."""

import hashlib
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "datasets/sales_orders_v1"
ALLOWED_SUFFIXES = {
    ".md",
    ".json",
    ".yaml",
    ".sql",
    ".py",
    ".sh",
    ".ts",
    ".tsx",
    ".mjs",
    ".mts",
    ".toml",
    ".lock",
}
EXCLUDED_PARTS = {
    "private",
    ".local",
    ".git",
    ".aws",
    ".codex",
    ".agents",
    "node_modules",
    ".venv",
    "dist",
    "build",
    "test-results",
    "playwright-report",
    "__pycache__",
    "pgdata",
}
CONTEXT = [
    "backend/sqlstepper/app.py",
    "backend/sqlstepper/pg_api.py",
    "backend/sqlstepper/pg_policy.py",
    "backend/sqlstepper/pg_runner.py",
    "backend/sqlstepper/pg_setup.py",
    "backend/sqlstepper/pg_host_checks.py",
    "backend/tests/test_pg_api.py",
    "backend/tests/test_pg_policy.py",
    "backend/tests/test_pg_runner.py",
    "backend/tests/test_pg_live.py",
    "backend/sqlstepper/content_contract.py",
    "backend/sqlstepper/content_system.py",
    "backend/tests/test_content_system.py",
    "backend/pyproject.toml",
    "backend/uv.lock",
    "frontend/src/learn/curriculum.ts",
    "frontend/src/learn/curriculum.test.ts",
    "frontend/src/learn/lesson.ts",
    "frontend/src/learn/UnitPage.tsx",
    "frontend/src/learn/router.ts",
    "frontend/src/learn/router.test.ts",
    "frontend/src/learn/progress.ts",
    "frontend/src/learn/progress.test.ts",
    "frontend/src/learn/SqlCode.tsx",
    "frontend/src/learn/SqlCode.test.tsx",
    "frontend/src/SqlEditor.tsx",
    "frontend/src/api.ts",
    "frontend/src/learn/LessonBlocks.tsx",
    "frontend/src/learn/Quiz.tsx",
    "frontend/src/learn/LearnContents.tsx",
    "frontend/src/learn/LessonFigure.tsx",
    "frontend/src/learn/bits.tsx",
    "frontend/src/learn/StepBar.tsx",
    "frontend/src/learn/UnitComplete.tsx",
    "frontend/src/learn/CoursePage.tsx",
    "frontend/src/Shell.tsx",
    "frontend/vite.config.ts",
    "frontend/tsconfig.json",
    "frontend/biome.json",
    "frontend/package.json",
    "frontend/package-lock.json",
    "frontend/e2e/content-system.spec.ts",
    "frontend/e2e/learn.spec.ts",
    "Makefile",
    "docs/syllabus.md",
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    paths = {ROOT / name for name in CONTEXT}
    for directory in [
        DATASET,
        ROOT / "content",
        ROOT / "frontend/src/content",
        ROOT / "frontend/scripts",
    ]:
        paths.update(
            p
            for p in directory.rglob("*")
            if p.is_file() and not set(p.relative_to(ROOT).parts) & EXCLUDED_PARTS
        )
    blobs, modes = {}, {}
    for path in sorted(paths):
        name = path.relative_to(ROOT).as_posix()
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Not a regular source file: {name}")
        parts = Path(name).parts
        if set(parts) & EXCLUDED_PARTS or any(p.startswith(".env") for p in parts):
            raise ValueError(f"Excluded path: {name}")
        if path.suffix not in ALLOWED_SUFFIXES and path.name not in {"Makefile", ".gitkeep"}:
            raise ValueError(f"Unrecognized source type: {name}")
        data = path.read_bytes()
        source = data.decode("utf8")
        secret_patterns = [
            r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            r"AKIA[0-9A-Z]{16}",
            r"\b(?:sk-proj-|ghp_)[A-Za-z0-9_-]{20,}",
            r"""(?i)(?:api_key|api_secret|password)\s*[:=]\s*["'][^"']{4,}["']""",
        ]
        if any(re.search(pattern, source) for pattern in secret_patterns):
            # Report filename only; never print candidate secret material.
            raise ValueError(f"Credential signature requires review: {name}")
        blobs[name] = data
        modes[name] = 0o100755 if path.suffix in {".sh"} else 0o100644
    report = json.loads((DATASET / "TEST_RESULTS.json").read_text())
    for sql in ["schema", "seed"]:
        if report[sql + "_sha256"] != digest((DATASET / f"{sql}.sql").read_bytes()):
            raise ValueError(f"Test report is stale for {sql}.sql; run PostgreSQL tests again")
    blobs["REVIEW_README.md"] = b"""# Chalkline - Phase 4 read-only PostgreSQL runner review

Start with datasets/sales_orders_v1/runner/README.md and runner/RESULTS.md.
Review backend/sqlstepper/pg_policy.py, pg_runner.py, pg_api.py, pg_setup.py,
runner/roles.sql, the real-login opt-in tests/test_pg_live.py, and frontend adapters.
All Phase 3 schema, seed, tests and design documents remain included for context.

The user reports native PostgreSQL16 host dataset init/test passed 68 assertions.
Raw host JSON is not yet in this snapshot. Historical Phase3 TEST_RESULTS.json is
not rewritten as fabricated multi-user proof. Agent role/compiled-query proof ran on
real PostgreSQL16.15 single-user with reader SESSION AUTHORIZATION; it is not login.
125 backend unit/content/DuckDB tests passed; 33 live host tests are deferred.
Frontend: 237 passed. See RESULTS.md for exact distinctions and limitations.
Run make runner-init and make runner-test on the native host, then repackage to attach
HOST_RESULTS.json and HOST_DATASET_RESULTS.json. No container workflow is used.

Phase4 has a separate real SELECT runner with a restricted DB role, read-only transaction,
AST/table/function allowlists, time/result/resource limits and server-resolved content IDs.
No production SQL is executed by the owner/superuser. No automatic grading, DDL/DML
workspace, legacy course rewrite or automatic next phase is included. DuckDB is retained.
Content Contract and stable IDs are unchanged; one pilot runtime notice is corrected.

This is a curated source snapshot, not a complete standalone application checkout.
No credentials, local pgpass/HBA/runner config, auth state, private grading, dependencies,
pgdata, build output, other ZIPs or unrelated legacy lesson data are included.
Reports contain public synthetic dataset facts and sanitized execution evidence.
REVIEW_MANIFEST.json hashes each other entry, not itself; source bytes match workspace.
"""
    manifest = {
        "product": "Chalkline",
        "phase": 4,
        "dataset_id": "sales_orders_v1",
        "historical_dataset_test_engine": report["engine"],
        "historical_dataset_test_mode": report["mode"],
        "historical_dataset_sql_assertions": report["sql_assertions_passed"],
        "host_attestation": "User reports native PostgreSQL16 dataset tests: 68 assertions passed",
        "phase4_live_host_verification": (
            "See runner/HOST_RESULTS.json if present; otherwise pending"
        ),
        "phase4_evidence": "datasets/sales_orders_v1/runner/RESULTS.md",
        "concurrency": report["concurrency"],
        "transaction_guards_implemented": False,
        "private_grading_included": False,
        "excluded": [
            "credentials/.env",
            "private/**",
            "auth state",
            "node_modules/.venv",
            "pgdata",
            "build/dist",
            "test logs/reports from browser",
            "other ZIPs",
        ],
        "entries": [
            {"path": name, "bytes": len(data), "sha256": digest(data)}
            for name, data in sorted(blobs.items())
        ],
        "note": "Manifest does not hash itself; source entries preserve workspace bytes.",
    }
    blobs["REVIEW_MANIFEST.json"] = (
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    ).encode()
    output = ROOT / "chalkline-review.zip"
    temporary = ROOT / "chalkline-review.zip.tmp"
    try:
        with ZipFile(temporary, "w", ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(blobs.items()):
                info = ZipInfo(name, date_time=(2026, 11, 10, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = modes.get(name, 0o100644) << 16
                archive.writestr(info, data)
        with ZipFile(temporary) as archive:
            if archive.testzip() is not None or set(archive.namelist()) != set(blobs):
                raise ValueError("ZIP integrity failed")
            for entry in manifest["entries"]:
                if digest(archive.read(entry["path"])) != entry["sha256"]:
                    raise ValueError(f"ZIP hash mismatch: {entry['path']}")
            for path in paths:
                name = path.relative_to(ROOT).as_posix()
                if archive.read(name) != path.read_bytes():
                    raise ValueError(f"Source changed during packaging: {name}")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"{output}: {len(blobs)} entries, {output.stat().st_size} bytes, ZIP/hash audit PASS")
    print(f"SHA-256: {digest(output.read_bytes())}")


if __name__ == "__main__":
    main()
