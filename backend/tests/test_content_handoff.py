"""The content handoff's templates (docs/content-handoff/TEMPLATES) stay true to the code:
merged into a copy of the real content, the template lesson passes the same validation, its
private keys fit its activities, and (live) every activity grades right with its own key."""

import os
import shutil
from pathlib import Path

import pytest
import yaml

from sqlstepper.content_system import CONTENT, load_content
from sqlstepper.exercise_grading import grade_exercise, load_references
from sqlstepper.quiz_grading import grade_quiz, load_keys, validate_keys

PACKAGE = Path(__file__).resolve().parents[2] / "docs" / "content-handoff" / "TEMPLATES" / "package"
LESSON_ID = "sql-basic-bai-moi"
LIVE = pytest.mark.skipif(
    os.environ.get("CHALKLINE_TEST_POSTGRES") != "1",
    reason="Requires native host PostgreSQL and provisioned reader; explicitly opt in",
)


@pytest.fixture
def merged(tmp_path: Path) -> Path:
    """The real content with the template chapter imported, as README_IMPORT.md describes."""
    root = tmp_path / "sql"
    shutil.copytree(CONTENT, root)
    shutil.copytree(
        PACKAGE / "content" / "sql" / "basic" / "04-chuong-moi", root / "basic" / "04-chuong-moi"
    )
    curriculum = yaml.safe_load((root / "curriculum.yaml").read_text(encoding="utf-8"))
    entry = yaml.safe_load(
        (PACKAGE / "content" / "sql" / "curriculum.chapter-entry.yaml").read_text(encoding="utf-8")
    )
    basic = next(level for level in curriculum["levels"] if level["id"] == "basic")
    # The course grows past the template's sample numbers (Bài 12 is real now): give the
    # sample a free chapter order, a free legacy ID and IDs of its own, as a new package would.
    order = max(chapter["order"] for chapter in basic["chapters"]) + 1
    entry[0]["order"] = order
    basic["chapters"].extend(entry)
    (root / "curriculum.yaml").write_text(yaml.safe_dump(curriculum), encoding="utf-8")
    chapter = root / "basic" / "04-chuong-moi" / "chapter.yaml"
    chapter.write_text(chapter.read_text().replace("order: 4", f"order: {order}"))
    taken = {
        line.split(":", 1)[1].strip()
        for path in root.rglob("lesson.md")
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("replaces_legacy_id:")
    }
    free = next(f"basic-{n:02}" for n in range(1, 51) if f"basic-{n:02}" not in taken)
    for path in (root / "basic" / "04-chuong-moi").rglob("*"):
        if path.is_file():
            text = path.read_text(encoding="utf-8").replace("sql-basic-12-", SAMPLE)
            path.write_text(
                text.replace("replaces_legacy_id: basic-05", f"replaces_legacy_id: {free}")
            )
    return root


SAMPLE = "sql-basic-mau-"


def sample_keys(tmp_path: Path, name: str) -> Path:
    """A private file of the template with the sample's own IDs (see `merged`)."""
    source = PACKAGE / "private" / "grading" / "sql" / name
    target = tmp_path / "private" / name
    target.parent.mkdir(exist_ok=True)
    target.write_text(source.read_text(encoding="utf-8").replace("sql-basic-12-", SAMPLE))
    return target


def lesson_of(index: dict) -> dict:
    return next(item for item in index["lessons"] if item["id"] == LESSON_ID)


def test_the_template_lesson_passes_validation_with_all_four_types(merged):
    index, _warnings = load_content(merged, include_drafts=True)
    lesson = lesson_of(index)
    types = {item["type"] for item in lesson["exercises"] + lesson["quizzes"]}
    assert {"sql_read_only", "multiple_choice", "multiple_select", "matching"} <= types
    # The public index carries no answer of any kind.
    text = str(lesson)
    for field in ("correct_option", "correct_matches", "reference_sql", "explanation"):
        assert field not in text


def test_the_template_keys_fit_its_activities(merged, tmp_path):
    index, _warnings = load_content(merged, include_drafts=True)
    keys = load_keys(sample_keys(tmp_path, "lessons-12-12.json"))
    validate_keys(index, keys, LESSON_ID)
    sample_keys(tmp_path, "exercise-reference-12-12.json")
    references = load_references(tmp_path / "private")
    sql = [item for item in lesson_of(index)["exercises"] if item["type"].startswith("sql_")]
    assert sql and all(references[item["id"]][1].lesson_id == LESSON_ID for item in sql)


def test_every_template_choice_activity_grades_right_with_its_key(merged, tmp_path):
    index, _warnings = load_content(merged, include_drafts=True)
    keys = load_keys(sample_keys(tmp_path, "lessons-12-12.json"))
    for activity_id, answer in keys.lessons[LESSON_ID].items():
        result = grade_quiz(
            index,
            keys,
            LESSON_ID,
            activity_id,
            [answer.correct_option_id] if answer.correct_option_id else answer.correct_option_ids,
            allow_draft=True,
            matches=answer.correct_matches,
        )
        assert result["status"] == "correct", activity_id


@LIVE
def test_the_template_sql_exercise_grades_its_reference_right(merged, tmp_path):
    index, _warnings = load_content(merged, include_drafts=True)
    sample_keys(tmp_path, "exercise-reference-12-12.json")
    references = load_references(tmp_path / "private")
    reference = references[f"{SAMPLE}ex-01"][1]
    result = grade_exercise(
        index, references, LESSON_ID, f"{SAMPLE}ex-01", reference.reference_sql, True
    )
    assert result["status"] == "correct", result
