"""Every query in every lesson file runs on the sample tables (spec 040).

Lessons never state results: they show queries the Stepper runs. So a lesson is right when
each of its queries steps through, and each practice reference checks as its own answer.
"""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src"
LESSONS = sorted((FRONTEND / "learn" / "lessons").glob("*.json"))
SAMPLES = json.loads((FRONTEND / "samples.json").read_text())


def _questions(lesson: dict) -> list[dict]:
    if lesson["kind"] == "quiz":
        return lesson["questions"]
    if lesson["kind"] == "lesson":
        return [b["check"] for b in lesson["blocks"] if "check" in b]
    return []


def _queries(lesson: dict) -> list[str]:
    found = [q["sql"] for q in _questions(lesson) if q.get("sql")]
    if lesson["kind"] == "lesson":
        found += [b["sql"] for b in lesson["blocks"] if "sql" in b]
    elif lesson["kind"] == "practice":
        found.append(lesson["reference"])
        if lesson.get("starter"):
            found.append(lesson["starter"])
    return found


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    test_client = TestClient(app_module.app)
    for table in SAMPLES["tables"]:
        loaded = test_client.post(
            "/api/tables", json={"markdown": table["markdown"], "default_name": table["name"]}
        )
        assert loaded.status_code == 200, loaded.json()
    return test_client


def test_there_are_lessons():
    assert LESSONS


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_lesson_file_shape(path: Path):
    lesson = json.loads(path.read_text())
    assert lesson["lesson"] == path.stem
    assert lesson["kind"] in {"lesson", "quiz", "practice"}
    for question in _questions(lesson):
        assert sum(1 for o in question["options"] if o.get("correct")) == 1
        assert all(o["why"] for o in question["options"])
    if lesson["kind"] == "practice":
        names = {t["name"] for t in SAMPLES["tables"]}
        assert set(lesson["tables"]) <= names


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_lesson_query_steps_through(client, path: Path):
    for sql in _queries(json.loads(path.read_text())):
        result = client.post("/api/steps", json={"sql": sql})
        assert result.status_code == 200, (sql, result.json())


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_reference_is_its_own_answer(client, path: Path):
    lesson = json.loads(path.read_text())
    if lesson["kind"] != "practice":
        return
    body = {"sql": lesson["reference"], "reference": lesson["reference"]}
    result = client.post("/api/check", json={**body, "ordered": lesson.get("ordered", False)})
    assert result.json()["correct"] is True
    if lesson.get("starter"):
        starter = {"sql": lesson["starter"], "reference": lesson["reference"]}
        # A starter is where the learner begins, never the answer itself.
        assert client.post("/api/check", json=starter).json()["correct"] is False
