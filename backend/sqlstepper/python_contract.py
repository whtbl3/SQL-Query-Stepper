"""Python Content v1 (spec 061): the authoring contract of content/python and its private
grading keys. Separate from the SQL contract, which it never changes; quiz questions share
the SQL contract's choice models (and its server grading)."""

from typing import Annotated, Literal

from pydantic import Field, model_validator

from sqlstepper.content_contract import Id, Order, Quiz, StrictModel, Text, TimeBreakdown
from sqlstepper.quiz_grading import PrivateAnswer

LevelId = Literal["basic", "intermediate", "advanced"]


class ChapterReference(StrictModel):
    path: Text
    order: Order


class Level(StrictModel):
    id: LevelId
    title: Text
    title_en: Text
    order: Order
    chapters: list[ChapterReference]


class Curriculum(StrictModel):
    schema_version: Literal[1]
    course_id: Literal["python"]
    title: Text
    title_en: Text
    description: Text
    description_en: Text
    levels: list[Level]


class Chapter(StrictModel):
    schema_version: Literal[1]
    id: Id
    title: Text
    title_en: Text
    description: Text
    description_en: Text
    order: Order
    prerequisites: list[Id] = Field(default_factory=list)
    lessons: Annotated[list[Text], Field(min_length=1)]


class Lesson(StrictModel):
    schema_version: Literal[1]
    id: Id
    title: Text
    description: Text
    order: Order
    status: Literal["draft", "published"]
    estimated_minutes: Order
    time_breakdown: TimeBreakdown
    prerequisites: list[Id]
    runtime_target: Literal["CPython 3.12"]

    @model_validator(mode="after")
    def learning_time_matches(self):
        t = self.time_breakdown
        if t.reading + t.practice + t.quiz != self.estimated_minutes:
            raise ValueError("time_breakdown must sum to estimated_minutes")
        return self


class LessonTranslation(StrictModel):
    schema_version: Literal[1]
    title: Text
    description: Text


class Example(StrictModel):
    stdin: str
    stdout: str


class Validation(StrictModel):
    mode: Literal["stdout"]


class Exercise(StrictModel):
    """A program the learner writes: read stdin, print to stdout. Graded on the server
    against private cases; the public example is the first of them."""

    id: Id
    type: Literal["python_code"]
    title: Text
    instructions: Text
    difficulty: Literal["easy", "medium", "hard"]
    starter_code: str
    hints: list[Text]
    validation: Validation
    stdin: str
    public_examples: Annotated[list[Example], Field(min_length=1)]


class Exercises(StrictModel):
    """Empty only for a reading-only lesson (the course orientation)."""

    schema_version: Literal[1]
    exercises: list[Exercise]


class Quizzes(StrictModel):
    schema_version: Literal[1]
    quizzes: list[Quiz]


class Case(StrictModel):
    stdin: str
    expected_stdout: str


class Comparison(StrictModel):
    normalize_crlf: bool
    ignore_final_newline: bool
    trim_spaces: bool


class Summary(StrictModel):
    summary: Text


class ExerciseKey(StrictModel):
    mode: Literal["stdout"]
    reference_file: Annotated[str, Field(pattern=r"^[a-z_]+\.py$")]
    cases: Annotated[list[Case], Field(min_length=1, max_length=20)]
    comparison: Comparison
    explanation: Summary
    explanation_en: Summary


class GradingFile(StrictModel):
    """private/grading/python/<lesson id>/grading.json: never public."""

    schema_version: Literal[1]
    lesson_id: Id
    exercises: dict[str, ExerciseKey]
    quizzes: dict[str, PrivateAnswer]
