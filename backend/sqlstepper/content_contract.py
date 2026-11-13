"""Content Contract v1. Strict authoring models; public data never has grading fields."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Id = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]*$")]
Text = Annotated[str, Field(min_length=1)]
Order = Annotated[int, Field(strict=True, gt=0)]
Minutes = Annotated[int, Field(strict=True, ge=0)]
LevelId = Literal["basic", "intermediate", "advanced"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    @model_validator(mode="before")
    @classmethod
    def integer_version(cls, value):
        if (
            isinstance(value, dict)
            and "schema_version" in value
            and type(value["schema_version"]) is not int
        ):
            raise ValueError("schema_version must be integer 1")
        return value


class ChapterReference(StrictModel):
    path: Text
    order: Order


class Level(StrictModel):
    id: LevelId
    title: Text
    order: Order
    chapters: list[ChapterReference]


class Curriculum(StrictModel):
    schema_version: Literal[1]
    course_id: Id
    title: Text
    levels: list[Level]


class Chapter(StrictModel):
    schema_version: Literal[1]
    id: Id
    title: Text
    description: Text
    # English (spec 060): shown when the learner reads lessons in English.
    title_en: Text | None = None
    description_en: Text | None = None
    order: Order
    lessons: Annotated[list[Text], Field(min_length=1)]
    prerequisites: list[Id] = Field(default_factory=list)


class LessonTranslation(StrictModel):
    """lesson.en.md's frontmatter (spec 060): only the words; every other field is the
    Vietnamese lesson's."""

    schema_version: Literal[1]
    title: Text
    description: Text


class TimeBreakdown(StrictModel):
    reading: Minutes
    practice: Minutes
    quiz: Minutes


class Lesson(StrictModel):
    schema_version: Literal[1]
    id: Id
    title: Text
    description: Text
    order: Order
    estimated_minutes: Order
    time_breakdown: TimeBreakdown | None = None
    dataset_id: Id
    tables_used: list[Id]
    columns_used: dict[Id, list[Id]] = Field(default_factory=dict)
    replaces_legacy_id: Id | None = None
    supersedes_pilot_ids: list[Id] = Field(default_factory=list)
    prerequisites: list[Id]
    status: Literal["draft", "published"]

    @model_validator(mode="after")
    def learning_time_matches(self):
        if (
            self.time_breakdown is not None
            and sum(
                (
                    self.time_breakdown.reading,
                    self.time_breakdown.practice,
                    self.time_breakdown.quiz,
                )
            )
            != self.estimated_minutes
        ):
            raise ValueError("time_breakdown must sum to estimated_minutes")
        return self


class Validation(StrictModel):
    mode: Literal["result", "structure", "workspace"]


class Exercise(StrictModel):
    id: Id
    type: Literal["sql_read_only", "sql_workspace"]
    title: Text
    instructions: Text
    difficulty: Literal["easy", "medium", "hard"]
    dataset_id: Id
    allowed_tables: list[Id]
    starter_code: str
    hints: list[Text]
    validation: Validation

    @model_validator(mode="after")
    def workspace_mode(self):
        if (self.type == "sql_workspace") != (self.validation.mode == "workspace"):
            raise ValueError("sql_workspace requires workspace validation; read-only cannot use it")
        return self


class Option(StrictModel):
    id: Id
    text: Text


class Feedback(StrictModel):
    mode: Literal["server"]
    pending_message: Text


ChoiceType = Literal["multiple_choice", "multiple_select", "matching"]
QuizType = Literal[
    "multiple_choice",
    "multiple_select",
    "true_false",
    "predict_sql_output",
    "find_sql_error",
    "matching",
]


def check_choices(kind: str, options: list, left: list | None, right: list | None, sql) -> None:
    """The shape every choice activity shares, a quiz question or a practice exercise:
    options for the choice types; two columns to pair for matching. Never an answer."""
    if kind == "matching":
        if options:
            raise ValueError("matching uses left and right, not options")
        if not left or not right or len(left) < 2 or len(right) < len(left):
            raise ValueError("matching needs at least 2 left items and as many right items")
        ids = [item.id for item in left + right]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate item IDs in matching")
        return
    if left is not None or right is not None:
        raise ValueError("left and right are for matching only")
    ids = [option.id for option in options]
    if len(ids) < 2:
        raise ValueError("At least 2 options are required")
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate option IDs")
    if kind == "true_false" and set(ids) != {"true", "false"}:
        raise ValueError("true_false requires true and false options")
    if kind in {"predict_sql_output", "find_sql_error"} and not sql:
        raise ValueError("SQL required for this quiz type")


class Quiz(StrictModel):
    id: Id
    type: QuizType
    prompt: Text
    sql: Text | None = None
    options: list[Option] = []
    # matching: the items to pair, the left column in order and the right column as shown.
    left: list[Option] | None = None
    right: list[Option] | None = None
    # Revealed one at a time on request; never the answer itself.
    hints: list[Text] = []
    feedback: Feedback

    @model_validator(mode="after")
    def options_for_type(self):
        check_choices(self.type, self.options, self.left, self.right, self.sql)
        return self


class ChoiceExercise(StrictModel):
    """A practice exercise answered by choosing or pairing, graded on the server like a quiz
    question (its key sits with the lesson's quiz keys)."""

    id: Id
    type: ChoiceType
    title: Text
    prompt: Text
    difficulty: Literal["easy", "medium", "hard"]
    sql: Text | None = None
    options: list[Option] = []
    left: list[Option] | None = None
    right: list[Option] | None = None
    hints: list[Text]

    @model_validator(mode="after")
    def options_for_type(self):
        check_choices(self.type, self.options, self.left, self.right, self.sql)
        return self


class Exercises(StrictModel):
    schema_version: Literal[1]
    # SQL coding and choice exercises, in the order they are practised.
    exercises: list[Annotated[Exercise | ChoiceExercise, Field(discriminator="type")]]


class Quizzes(StrictModel):
    schema_version: Literal[1]
    quizzes: list[Quiz]
