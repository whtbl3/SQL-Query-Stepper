"""Build-time loader of the Python course (spec 061): content/python, checked against Python
Content v1, as the public index the frontend reads. Answers and hidden cases stay in
private/grading/python and are loaded only by the grading server (python_grading.py)."""

import argparse
import json
import re
import sys
from pathlib import Path

from sqlstepper.content_system import (
    ROOT,
    ContentError,
    check_translation,
    parse_markdown,
    parse_yaml,
    unique_json,
)
from sqlstepper.python_contract import (
    Chapter,
    Curriculum,
    Exercises,
    Lesson,
    LessonTranslation,
    Quizzes,
)

CONTENT = ROOT / "content" / "python"
FRONTMATTER = re.compile(r"\A---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)([\s\S]*)\Z")
FOLDER = re.compile(r"[a-z0-9][a-z0-9-]*")


def course_of(level_id: str) -> str:
    """The course a Python level is on the shelf as: python-basic, python-intermediate…"""
    return f"python-{level_id}"


def load_python(root: Path = CONTENT, include_drafts: bool = False):
    root = Path(root).resolve()
    ids: set[str] = set()
    chapter_ids: set[str] = set()
    warnings: list[str] = []

    def safe(path: str) -> Path:
        target = (root / path).resolve()
        if not target.is_relative_to(root) or target == root:
            raise ContentError(f"Path outside content root: {path}")
        return target

    def read(path: str) -> str:
        try:
            return safe(path).read_text(encoding="utf-8")
        except OSError as error:
            raise ContentError(f"{path}: {error}") from error

    def structured(path: str, model):
        try:
            value = json.loads(read(path), object_pairs_hook=unique_json)
            return model.model_validate(value).model_dump()
        except ValueError as error:
            raise ContentError(f"{path}: {error}") from error

    def markdown(path: str, model):
        match = FRONTMATTER.match(read(path))
        if not match:
            raise ContentError(f"{path}: Missing YAML frontmatter")
        try:
            metadata = model.model_validate(parse_yaml(match[1])).model_dump()
        except ValueError as error:
            raise ContentError(f"{path}: {error}") from error
        return metadata, parse_markdown(match[2])

    def claim(identifier: str, taken: set[str] = ids) -> None:
        # Chapters have IDs of their own: a chapter may share its name with a lesson in it
        # (python-basic-conditionals), never with another chapter.
        if not identifier.startswith("python-"):
            raise ContentError(f"Python IDs start with python-: {identifier}")
        if identifier in taken:
            raise ContentError(f"Duplicate ID: {identifier}")
        taken.add(identifier)

    def ordered(items: list[dict], context: str) -> list[dict]:
        if len({item["order"] for item in items}) != len(items):
            raise ContentError(f"{context}: Duplicate ordering")
        return sorted(items, key=lambda item: item["order"])

    curriculum = structured("curriculum.json", Curriculum)
    curriculum["levels"] = ordered(curriculum["levels"], "levels")
    chapters: list[dict] = []
    lessons: list[dict] = []
    listed: set[Path] = set()
    for level in curriculum["levels"]:
        level["chapters"] = ordered(level["chapters"], level["id"])
        for reference in level["chapters"]:
            path = reference["path"]
            if not re.fullmatch(rf"{level['id']}/[a-z0-9][a-z0-9-]*", path):
                raise ContentError(f"Invalid chapter path: {path}")
            chapter = structured(f"{path}/chapter.json", Chapter)
            claim(chapter["id"], chapter_ids)
            if chapter["order"] != reference["order"]:
                raise ContentError(f"{path}: Chapter ordering disagrees with curriculum")
            chapter["level_id"] = level["id"]
            chapter["course"] = course_of(level["id"])
            found = []
            for folder in chapter["lessons"]:
                if not FOLDER.fullmatch(folder):
                    raise ContentError(f"Invalid lesson directory: {folder}")
                lesson_path = f"{path}/{folder}"
                if safe(lesson_path) in listed:
                    raise ContentError(f"Duplicate lesson reference: {lesson_path}")
                listed.add(safe(lesson_path))
                try:
                    found.append(lesson_at(lesson_path, markdown, structured, read, claim))
                except ContentError as error:
                    raise ContentError(f"{lesson_path}: {error}") from error
                found[-1].update(
                    slug=f"python/{lesson_path}",
                    chapter_id=chapter["id"],
                    level_id=level["id"],
                    course=chapter["course"],
                )
            lessons.extend(ordered(found, chapter["id"]))
            chapters.append(chapter)
    for path in root.rglob("lesson.md"):
        if path.parent.resolve() not in listed:
            raise ContentError(f"Missing lesson reference in chapter manifest: {path}")

    by_id = {lesson["id"]: lesson for lesson in lessons}
    for chapter in chapters:
        # A chapter's prerequisites are lessons (the last one of the level before).
        for prerequisite in chapter["prerequisites"]:
            if prerequisite not in by_id:
                raise ContentError(f"{chapter['id']}: Missing prerequisite {prerequisite}")
    for lesson in lessons:
        for prerequisite in lesson["prerequisites"]:
            target = by_id.get(prerequisite)
            if not target or prerequisite == lesson["id"]:
                raise ContentError(f"{lesson['id']}: Missing prerequisite {prerequisite}")
            if lesson["status"] == "published" and target["status"] != "published":
                raise ContentError(f"{lesson['id']}: Published lesson depends on draft")
    graph = {item["id"]: item["prerequisites"] for item in lessons}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(identifier: str) -> None:
        if identifier in visiting:
            raise ContentError(f"Prerequisite cycle: {identifier}")
        if identifier in visited:
            return
        visiting.add(identifier)
        for dependency in graph.get(identifier, []):
            visit(dependency)
        visiting.remove(identifier)
        visited.add(identifier)

    for identifier in graph:
        visit(identifier)
    public = [lesson for lesson in lessons if include_drafts or lesson["status"] == "published"]
    shown = {lesson["chapter_id"] for lesson in public}
    return {
        **curriculum,
        "chapters": [chapter for chapter in chapters if chapter["id"] in shown],
        "lessons": public,
    }, warnings


def lesson_at(path: str, markdown, structured, read, claim) -> dict:
    metadata, blocks = markdown(f"{path}/lesson.md", Lesson)
    exercises = structured(f"{path}/exercises.json", Exercises)
    quizzes = structured(f"{path}/quizzes.json", Quizzes)
    claim(metadata["id"])
    for activity in exercises["exercises"] + quizzes["quizzes"]:
        if not activity["id"].startswith(f"{metadata['id']}-"):
            raise ContentError(f"Activity ID must start with its lesson's: {activity['id']}")
        claim(activity["id"])
    for exercise in exercises["exercises"]:
        if exercise["public_examples"][0]["stdin"] != exercise["stdin"]:
            raise ContentError(f"{exercise['id']}: stdin must be the first public example's")
    starter = read(f"{path}/starter.py")
    if exercises["exercises"] and exercises["exercises"][0]["starter_code"] != starter:
        raise ContentError("starter.py differs from the first exercise's starter_code")
    if any(block["type"] in {"exercise", "quiz", "schema"} for block in blocks):
        raise ContentError("Python lessons place no activity markers in the text")
    words, en_blocks = markdown(f"{path}/lesson.en.md", LessonTranslation)
    en_exercises = structured(f"{path}/exercises.en.json", Exercises)
    en_quizzes = structured(f"{path}/quizzes.en.json", Quizzes)
    check_translation(blocks, en_blocks, {**exercises, **quizzes}, {**en_exercises, **en_quizzes})
    for ours, theirs in zip(exercises["exercises"], en_exercises["exercises"], strict=True):
        for field in ("stdin", "public_examples"):
            if ours[field] != theirs[field]:
                raise ContentError(f"exercises.en.json: {ours['id']}: {field} differs")
    return {
        **metadata,
        # The SQL lesson shape the shared lesson screens read: no dataset, no tables.
        "dataset_id": "",
        "tables_used": [],
        "blocks": blocks,
        "exercises": exercises["exercises"],
        "quizzes": quizzes["quizzes"],
        "en": {
            "title": words["title"],
            "description": words["description"],
            "blocks": en_blocks,
            "exercises": en_exercises["exercises"],
            "quizzes": en_quizzes["quizzes"],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--include-drafts", action="store_true")
    args = parser.parse_args()
    try:
        index, warnings = load_python(include_drafts=args.include_drafts)
        for warning in warnings:
            print(f"WARNING: {warning}", file=sys.stderr)
        print(
            json.dumps(index, ensure_ascii=False)
            if args.json
            else f"Python Content v1: {len(index['chapters'])} chapters, "
            f"{len(index['lessons'])} published lessons validated."
        )
    except (ValueError, OSError) as error:
        parser.exit(1, f"Python content validation failed: {error}\n")


if __name__ == "__main__":
    main()
