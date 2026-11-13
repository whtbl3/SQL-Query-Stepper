"""Lessons in English beside Vietnamese (spec 060): lesson.en.md, quizzes.en.json and
exercises.en.json must be the same lesson in other words."""

import json
import shutil

import pytest

from sqlstepper.content_system import CONTENT, ContentError, load_content
from sqlstepper.quiz_grading import grade_quiz, load_keys, validate_keys

LESSON = "basic/01-du-lieu-database/01-database-la-gi"


@pytest.fixture
def content(tmp_path):
    target = tmp_path / "sql"
    shutil.copytree(CONTENT, target)
    return target


def lesson_of(index, lesson_id):
    return next(item for item in index["lessons"] if item["id"] == lesson_id)


def edit_json(path, change):
    data = json.loads(path.read_text())
    change(data)
    path.write_text(json.dumps(data, ensure_ascii=False))


def test_a_translated_lesson_carries_its_english():
    index, _ = load_content()
    lesson = lesson_of(index, "sql-basic-database-la-gi")
    assert lesson["title"] == "Database là gì?"
    assert lesson["en"]["title"] == "What is a database?"
    assert [q["id"] for q in lesson["en"]["quizzes"]] == [q["id"] for q in lesson["quizzes"]]
    assert lesson["en"]["quizzes"][0]["prompt"].startswith("In Chalkline Store")
    chapter = next(c for c in index["chapters"] if c["id"] == "sql-du-lieu-database")
    assert chapter["title_en"] == "Data & Databases"


def test_an_untranslated_lesson_has_no_english():
    index, _ = load_content()
    assert all("en" not in item for item in index["lessons"] if item["id"] == "sql-pilot-select")


def test_moved_or_missing_markers_are_refused(content):
    path = content / LESSON / "lesson.en.md"
    path.write_text(path.read_text().replace('<!-- dc:quiz id="sql-basic-db-quiz-sql" -->', ""))
    with pytest.raises(ContentError, match="markers must match"):
        load_content(content)


def test_changed_option_ids_are_refused(content):
    def rename(data):
        data["quizzes"][0]["options"][0]["id"] = "renamed"

    edit_json(content / LESSON / "quizzes.en.json", rename)
    with pytest.raises(ContentError, match="options IDs differ"):
        load_content(content)


def test_a_missing_hint_or_question_is_refused(content):
    edit_json(content / LESSON / "quizzes.en.json", lambda d: d["quizzes"].pop())
    with pytest.raises(ContentError, match="IDs or their order differ"):
        load_content(content)


def test_english_activities_without_the_lesson_are_refused(content):
    (content / LESSON / "lesson.en.md").unlink()
    with pytest.raises(ContentError, match="without lesson.en.md"):
        load_content(content)


def test_quiz_feedback_comes_in_the_lesson_language():
    index, _ = load_content()
    keys = load_keys()
    english = grade_quiz(
        index, keys, "sql-basic-database-la-gi", "sql-basic-db-quiz-dbms", ["manager"], lang="en"
    )
    vietnamese = grade_quiz(
        index, keys, "sql-basic-database-la-gi", "sql-basic-db-quiz-dbms", ["manager"]
    )
    assert english == {"status": "correct", "message": english["message"]}
    assert english["message"].startswith("PostgreSQL is the database management system")
    assert vietnamese["message"].startswith("PostgreSQL là hệ quản trị")
    wrong = grade_quiz(
        index, keys, "sql-basic-database-la-gi", "sql-basic-db-quiz-dbms", ["data"], lang="en"
    )
    assert wrong["message"].startswith("A collection of records is not a management system.")


def test_a_translated_lesson_needs_every_explanation_in_english():
    index, _ = load_content()
    keys = load_keys()
    keys.lessons["sql-basic-database-la-gi"]["sql-basic-db-quiz-sql"].explanation_en = None
    with pytest.raises(Exception, match="not valid"):
        validate_keys(index, keys, "sql-basic-database-la-gi")


def test_english_briefs_mark_their_names_in_backticks():
    """An English brief sets as code only what it puts in backticks (Instructions.tsx), since
    words such as customers or name are table and column names too. So every name with an
    underscore, which can only be a name, must be in backticks."""
    import re

    index, _ = load_content()
    unmarked = []
    for lesson in index["lessons"]:
        for exercise in lesson.get("en", {}).get("exercises", []):
            if not exercise["type"].startswith("sql_"):
                continue
            text = re.sub(r"`[^`]+`|'[^']*'", "", exercise["instructions"])
            unmarked += [
                f"{exercise['id']}: {word}"
                for word in re.findall(r"\b[a-z]+(?:_[a-z0-9]+)+\b", text)
            ]
    assert unmarked == []
