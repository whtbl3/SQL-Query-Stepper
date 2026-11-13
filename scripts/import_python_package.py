"""Import a Python authoring package (python-authoring-proposal-v1) into the app (spec 061).

    python3.12 -I scripts/import_python_package.py <unzipped package> [--publish]

The proposal's `format` marker becomes `schema_version: 1` (Python Content v1, the contract
in backend/sqlstepper/python_contract.py); nothing else in the words is changed. Public files
go to content/python/, grading keys and reference solutions to private/grading/python/.
With --publish every lesson's status becomes "published". Run `make content-validate` after.
"""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
PROPOSAL = "python-authoring-proposal-v1"


def migrate_json(source: Path, target: Path) -> None:
    value = json.loads(source.read_text(encoding="utf-8"))
    if value.get("format") != PROPOSAL:
        raise SystemExit(f"{source}: not a {PROPOSAL} file")
    value = {"schema_version": 1, **{k: v for k, v in value.items() if k != "format"}}
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def migrate_lesson(source: Path, target: Path, publish: bool) -> None:
    text = source.read_text(encoding="utf-8")
    head = re.match(r"\A---\n([\s\S]*?)\n---\n", text)
    if not head or f"format: {PROPOSAL}" not in head[1].splitlines():
        raise SystemExit(f"{source}: not a {PROPOSAL} lesson")
    front = head[1].replace(f"format: {PROPOSAL}", "schema_version: 1")
    if publish:
        front = re.sub(r"^status: draft$", "status: published", front, flags=re.M)
    target.write_text(f"---\n{front}\n---\n{text[head.end() :]}", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    parser.add_argument("--publish", action="store_true")
    # A staging folder to import into instead of the app (to compare before replacing).
    parser.add_argument("--into", type=Path, default=APP)
    args = parser.parse_args()
    package = args.package.resolve()
    manifest = json.loads((package / "IMPORT_MANIFEST.json").read_text(encoding="utf-8"))
    if manifest.get("format") != PROPOSAL or manifest.get("course_id") != "python":
        raise SystemExit("Not a Python authoring package")
    root = args.into.resolve()
    content, private = root / "content" / "python", root / "private" / "grading" / "python"
    for root in (content, private):
        if root.exists():
            shutil.rmtree(root)
        root.mkdir(parents=True)
    migrate_json(package / "content/python/curriculum.json", content / "curriculum.json")
    for chapter in manifest["chapters"]:
        source = package / chapter
        target = content / Path(chapter).relative_to("content/python")
        target.parent.mkdir(parents=True, exist_ok=True)
        migrate_json(source, target)
    for lesson in manifest["lessons"]:
        source = package / lesson["path"]
        target = content / Path(lesson["path"]).relative_to("content/python")
        target.mkdir(parents=True, exist_ok=True)
        migrate_lesson(source / "lesson.md", target / "lesson.md", args.publish)
        migrate_lesson(source / "lesson.en.md", target / "lesson.en.md", False)
        for name in ("exercises", "quizzes"):
            for suffix in ("", ".en"):
                migrate_json(source / f"{name}{suffix}.json", target / f"{name}{suffix}.json")
        shutil.copyfile(source / "starter.py", target / "starter.py")
        keys = package / lesson["private_path"]
        key_target = private / lesson["id"]
        key_target.mkdir()
        migrate_json(keys / "grading.json", key_target / "grading.json")
        # A reading-only lesson (the orientation) has no exercise, so no reference solution.
        if (keys / "reference_solution.py").exists():
            shutil.copyfile(keys / "reference_solution.py", key_target / "reference_solution.py")
    print(f"Imported {len(manifest['lessons'])} lessons into {content} and {private}")


if __name__ == "__main__":
    sys.exit(main())
