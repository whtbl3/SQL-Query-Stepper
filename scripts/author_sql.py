"""Author a SQL interview problem from its YAML file (spec 068).

    backend/.venv/bin/python scripts/author_sql.py check <file.yaml>
    CHALKLINE_AUTHORING_WRITE=1 backend/.venv/bin/python scripts/author_sql.py save <file>

check reads the file, then runs the same checks as the author page: the solution runs on the
sample data and returns the brief's columns in order. save does the same, checks that the file
name is <id>.yaml, and appends the problem to catalog.json and briefs.json. The YAML file stays
the source; the JSON files are what the app reads. Run manage.sh interviews-init after saving.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from fastapi import HTTPException
from sqlstepper import authoring, authoring_api


def read(path: Path) -> dict:
    try:
        return authoring.load_file(path)
    except (OSError, ValueError) as error:
        sys.exit(f"{path}: {error}")


def checked(draft: dict) -> dict:
    try:
        result, _ = authoring_api.verify_draft(draft)
    except HTTPException as error:
        problems = (
            error.detail.get("problems", [error.detail])
            if isinstance(error.detail, dict)
            else [error.detail]
        )
        sys.exit("\n".join(f"{draft.get('id', '?')}: {item}" for item in problems))
    print(
        f"ok: {draft['id']} returns {', '.join(result['columns'])} ({result['row_count']} rows)"
    )
    for test in result["tests"]:
        print(f"   test {test['name']!r}: {len(test['rows'])} rows")
    for check in result["engine_checks"].values():
        print(
            f"   {check['label']}: sample and {len(check['hidden'])} hidden tests passed"
        )
    return result


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in ("check", "save"):
        print(__doc__)
        return 2
    command, path = argv[1], Path(argv[2])
    draft = read(path)
    if command == "check":
        checked(draft)
        return 0
    if not authoring.writes_enabled():
        sys.exit(
            "save works on the local machine only: set CHALKLINE_AUTHORING_WRITE=1"
        )
    if path.stem != draft.get("id"):
        sys.exit(f"the file name must be {draft.get('id')}.yaml, not {path.name}")
    with authoring.publication_lock():
        result = checked(draft)
        authoring.write_draft(draft, result["tests"])
    print(
        f"saved {draft['id']}: run datasets/sales_orders_v1/manage.sh interviews-init"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
