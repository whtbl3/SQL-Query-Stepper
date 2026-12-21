"""Quiz grading stays server-side and uses stable lesson/quiz/option IDs."""

import asyncio
import json

import httpx
import pytest

from sqlstepper import auth
from sqlstepper.app import app
from sqlstepper.content_system import load_content
from sqlstepper.quiz_grading import (
    ANSWER_KEYS,
    SINGLE,
    GradingError,
    choice_activities,
    grade_quiz,
    load_keys,
    validate_keys,
)


@pytest.fixture
def fixture_keys():
    # Chapter 1 key file: it carries a reason for every wrong option.
    return load_keys(ANSWER_KEYS)


def test_correct_wrong_and_invalid_selection(fixture_keys):
    index, _ = load_content(include_drafts=True)
    validate_keys(index, fixture_keys)
    assert [
        len(fixture_keys.lessons[lesson])
        for lesson in ("sql-basic-database-la-gi", "sql-basic-bang-khoa-quan-he")
    ] == [2, 5]
    correct = grade_quiz(
        index,
        fixture_keys,
        "sql-basic-database-la-gi",
        "sql-basic-db-quiz-dbms",
        ["manager"],
        allow_draft=True,
    )
    assert correct["status"] == "correct"
    assert "PostgreSQL là hệ quản trị" in correct["message"]
    wrong = grade_quiz(
        index,
        fixture_keys,
        "sql-basic-database-la-gi",
        "sql-basic-db-quiz-dbms",
        ["data"],
        allow_draft=True,
    )
    assert wrong["status"] == "incorrect"
    assert "Tập hợp bản ghi không phải hệ quản trị" in wrong["message"]
    assert correct["message"] in wrong["message"]
    second = grade_quiz(
        index,
        fixture_keys,
        "sql-basic-bang-khoa-quan-he",
        "sql-basic-rel-quiz-pk",
        ["notunique"],
        allow_draft=True,
    )
    assert second["status"] == "correct"
    assert "Khóa chính" in second["message"]
    for choices in ([], ["unknown"], ["data", "manager"], ["data", "data"]):
        with pytest.raises(GradingError, match="The chosen answer is not valid"):
            grade_quiz(
                index,
                fixture_keys,
                "sql-basic-database-la-gi",
                "sql-basic-db-quiz-dbms",
                choices,
                allow_draft=True,
            )


def test_lesson_boundary_and_draft_gate(fixture_keys):
    index, _ = load_content(include_drafts=True)
    index["lessons"][0]["status"] = "draft"
    with pytest.raises(GradingError) as hidden:
        grade_quiz(
            index, fixture_keys, "sql-basic-database-la-gi", "sql-basic-db-quiz-dbms", ["manager"]
        )
    assert hidden.value.status == 404
    with pytest.raises(GradingError) as other_lesson:
        grade_quiz(
            index,
            fixture_keys,
            "sql-basic-bang-khoa-quan-he",
            "sql-basic-db-quiz-dbms",
            ["manager"],
            allow_draft=True,
        )
    assert other_lesson.value.code == "QUIZ_NOT_FOUND"


def test_every_imported_answer_and_explanation(fixture_keys):
    index, _ = load_content(include_drafts=True)
    for lesson_id, answers in fixture_keys.lessons.items():
        lesson = next(item for item in index["lessons"] if item["id"] == lesson_id)
        for quiz in lesson["quizzes"]:
            key = answers[quiz["id"]]
            right = grade_quiz(
                index,
                fixture_keys,
                lesson_id,
                quiz["id"],
                [key.correct_option_id],
                allow_draft=True,
            )
            wrong_id = next(
                option["id"] for option in quiz["options"] if option["id"] != key.correct_option_id
            )
            wrong = grade_quiz(
                index, fixture_keys, lesson_id, quiz["id"], [wrong_id], allow_draft=True
            )
            assert right == {"status": "correct", "message": key.explanation}
            assert wrong["status"] == "incorrect"
            assert key.wrong_option_reasons[wrong_id] in wrong["message"]
            assert key.explanation in wrong["message"]


def test_full_lesson_scores_from_real_keys(fixture_keys):
    index, _ = load_content(include_drafts=True)
    for lesson_id, answers in fixture_keys.lessons.items():
        quiz_ids = [
            quiz["id"]
            for quiz in next(lesson for lesson in index["lessons"] if lesson["id"] == lesson_id)[
                "quizzes"
            ]
        ]
        all_correct = [
            grade_quiz(
                index,
                fixture_keys,
                lesson_id,
                quiz_id,
                [answers[quiz_id].correct_option_id],
                allow_draft=True,
            )
            for quiz_id in quiz_ids
        ]
        assert sum(item["status"] == "correct" for item in all_correct) == len(quiz_ids)
        first_wrong = next(iter(answers[quiz_ids[0]].wrong_option_reasons))
        all_correct[0] = grade_quiz(
            index, fixture_keys, lesson_id, quiz_ids[0], [first_wrong], allow_draft=True
        )
        assert sum(item["status"] == "correct" for item in all_correct) == len(quiz_ids) - 1


def test_bad_private_data_rejected(tmp_path):
    path = tmp_path / "keys.json"
    for body in (
        "{bad",
        '{"schema_version":1,"lessons":{},"lessons":{}}',
        json.dumps(
            {
                "schema_version": 1,
                "lessons": {"q": {"x": {"correct_option_id": "x", "explanation": "why"}}},
            }
        ),
    ):
        path.write_text(body)
        with pytest.raises(GradingError) as error:
            load_keys(path)
        assert error.value.code == "GRADING_DATA_INVALID"


def test_private_options_must_match_public_quiz(fixture_keys):
    index, _ = load_content(include_drafts=True)
    broken = fixture_keys.model_copy(deep=True)
    answer = broken.lessons["sql-basic-database-la-gi"]["sql-basic-db-quiz-dbms"]
    answer.wrong_option_reasons.pop("data")
    with pytest.raises(GradingError) as error:
        validate_keys(index, broken)
    assert error.value.code == "GRADING_DATA_INVALID"


def request(payload):
    async def call():
        async def heartbeat():
            while True:
                await asyncio.sleep(0.01)

        ticker = asyncio.create_task(heartbeat())
        try:
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app),
                base_url="http://test",
                cookies={auth.COOKIE: auth.open_session("admin")},
            ) as client:
                return await asyncio.wait_for(
                    client.post("/api/content/quiz/grade", json=payload), timeout=10
                )
        finally:
            ticker.cancel()
            await asyncio.gather(ticker, return_exceptions=True)

    return asyncio.run(call())


def test_api_grades_draft_without_leaking_key(monkeypatch):
    monkeypatch.setenv("CHALKLINE_ENABLE_DRAFT_GRADING", "1")
    base = {
        "lesson_id": "sql-basic-database-la-gi",
        "quiz_id": "sql-basic-db-quiz-dbms",
        "option_ids": ["manager"],
        "preview": True,
    }
    correct = request(base)
    wrong = request({**base, "option_ids": ["data"]})
    assert correct.status_code == wrong.status_code == 200
    assert correct.json()["status"] == "correct"
    assert wrong.json()["status"] == "incorrect"
    assert "PostgreSQL là hệ quản trị" in correct.json()["message"]
    assert "Tập hợp bản ghi không phải hệ quản trị" in wrong.json()["message"]
    assert "correct_option_ids" not in correct.text
    assert "manager" not in wrong.text
    assert request({**base, "option_ids": ["missing"]}).status_code == 422
    second = {
        "lesson_id": "sql-basic-bang-khoa-quan-he",
        "quiz_id": "sql-basic-rel-quiz-pk",
        "option_ids": ["notunique"],
        "preview": True,
    }
    assert request(second).json()["status"] == "correct"
    wrong_second = request({**second, "option_ids": ["string"]}).json()
    assert wrong_second["status"] == "incorrect"
    assert "Khóa chính không bắt buộc là số nguyên" in wrong_second["message"]
    monkeypatch.delenv("CHALKLINE_ENABLE_DRAFT_GRADING")
    assert request(base).status_code == 404


def test_published_lessons_grade_all_questions_via_api(monkeypatch, fixture_keys):
    monkeypatch.delenv("CHALKLINE_ENABLE_DRAFT_GRADING", raising=False)
    for lesson_id, answers in fixture_keys.lessons.items():
        for quiz_id, key in answers.items():
            base = {"lesson_id": lesson_id, "quiz_id": quiz_id, "preview": False}
            right = request({**base, "option_ids": [key.correct_option_id]})
            wrong_id = next(iter(key.wrong_option_reasons))
            wrong = request({**base, "option_ids": [wrong_id]})
            assert right.status_code == wrong.status_code == 200
            assert right.json() == {"status": "correct", "message": key.explanation}
            assert wrong.json()["status"] == "incorrect"
            assert key.wrong_option_reasons[wrong_id] in wrong.json()["message"]


def test_merged_keys_cover_every_published_quiz_and_stay_private():
    index, _ = load_content()
    keys = load_keys()
    validate_keys(index, keys)
    # A key for every quiz question and every choice exercise (Bài 12+), no other.
    published = {
        lesson["id"]: {activity["id"] for activity in choice_activities(lesson)}
        for lesson in index["lessons"]
        if lesson["quizzes"] and not lesson["id"].startswith("sql-pilot-")
    }
    assert {lesson: set(answers) for lesson, answers in keys.lessons.items()} == published
    assert len(published) == 18 + 17 + 31 + 8 + 13  # Including the applied-pattern lessons
    for field in ("correct_option_id", "correct_option_ids", "correct_matches"):
        assert field not in json.dumps(index)


def test_bai_03_to_11_quizzes_grade_through_the_api(monkeypatch):
    monkeypatch.delenv("CHALKLINE_ENABLE_DRAFT_GRADING", raising=False)
    index, _ = load_content()
    keys = load_keys()
    checked = 0
    for lesson in index["lessons"]:
        for quiz in lesson["quizzes"]:
            if lesson["id"] not in keys.lessons or quiz["type"] not in SINGLE:
                continue
            key = keys.lessons[lesson["id"]][quiz["id"]]
            base = {"lesson_id": lesson["id"], "quiz_id": quiz["id"], "preview": False}
            right = request({**base, "option_ids": [key.correct_option_id]})
            assert right.status_code == 200
            assert right.json() == {"status": "correct", "message": key.explanation}
            for option in quiz["options"]:
                if option["id"] == key.correct_option_id:
                    continue
                wrong = request({**base, "option_ids": [option["id"]]})
                assert wrong.status_code == 200
                assert wrong.json()["status"] == "incorrect"
                assert key.explanation in wrong.json()["message"]
            checked += 1
    assert checked >= 40


def test_multiple_select_and_matching_grade_through_the_api(monkeypatch):
    """Bài 12+ quiz questions and choice exercises: right with their key, wrong otherwise,
    and a wrong answer never carries the explanation."""
    monkeypatch.delenv("CHALKLINE_ENABLE_DRAFT_GRADING", raising=False)
    index, _ = load_content()
    keys = load_keys()
    checked = 0
    for lesson in index["lessons"]:
        for activity in choice_activities(lesson):
            if activity["type"] not in {"multiple_select", "matching"}:
                continue
            key = keys.lessons[lesson["id"]][activity["id"]]
            base = {"lesson_id": lesson["id"], "quiz_id": activity["id"], "preview": False}
            if activity["type"] == "matching":
                right = {"matches": key.correct_matches}
                pairs = dict(key.correct_matches)
                first, second = list(pairs)[:2]
                pairs[first], pairs[second] = pairs[second], pairs[first]
                wrong = {"matches": pairs}
            else:
                right = {"option_ids": key.correct_option_ids}
                extra = next(
                    o["id"] for o in activity["options"] if o["id"] not in right["option_ids"]
                )
                wrong = {"option_ids": [*key.correct_option_ids, extra]}
            answer = request({**base, **right})
            assert answer.status_code == 200, activity["id"]
            assert answer.json() == {"status": "correct", "message": key.explanation}
            miss = request({**base, **wrong})
            assert miss.status_code == 200 and miss.json()["status"] == "incorrect", activity["id"]
            assert key.explanation not in miss.json()["message"]
            checked += 1
    assert checked >= 12


def test_no_matching_activity_starts_already_solved():
    # The right column is shown as authored; if that order were the key, "Nộp bài" with no
    # move would be graded correct.
    index, _ = load_content()
    keys = load_keys()
    for lesson in index["lessons"]:
        for activity in choice_activities(lesson):
            if activity["type"] != "matching":
                continue
            key = keys.lessons[lesson["id"]][activity["id"]].correct_matches
            shown = [item["id"] for item in activity["right"]]
            left = [item["id"] for item in activity["left"]]
            assert any(shown[i] != key[pair] for i, pair in enumerate(left)), activity["id"]


def test_practice_preserves_recursive_scenarios_and_never_repeats_the_quiz():
    recursive_scenarios = {
        "sql-advanced-recursive-cte-ex1",
        "sql-advanced-hierarchies-ex1",
        "sql-advanced-graph-traversal-ex1",
    }
    found = set()
    index, _ = load_content()
    for lesson in index["lessons"]:
        quiz_ids = {quiz["id"] for quiz in lesson["quizzes"]}
        for exercise in lesson["exercises"]:
            assert exercise["id"] not in quiz_ids
            if exercise["type"].startswith("sql_"):
                continue
            assert exercise["id"] in recursive_scenarios, exercise["id"]
            found.add(exercise["id"])
    assert found == recursive_scenarios
