import copy
import json
import re
import shutil

import pytest
import yaml
from pydantic import ValidationError

from sqlstepper.content_contract import Lesson, Quiz
from sqlstepper.content_system import (
    CONTENT,
    ContentError,
    load_content,
    parse_lesson,
    parse_markdown,
    parse_yaml,
    resolve_lesson,
)


@pytest.fixture
def content(tmp_path):
    target = tmp_path / "sql"
    shutil.copytree(CONTENT, target)
    # These tests exercise the two-lesson pilot era; Bài 03-11 are covered by their own tests.
    shutil.rmtree(target / "basic/03-sql-co-ban-cot-loi")
    shutil.rmtree(target / "basic/04-bieu-thuc-va-ham")
    shutil.rmtree(target / "basic/05-hoan-thien-sql-basic")
    for chapter in (target / "intermediate").glob("0*"):
        shutil.rmtree(chapter)
    # This fixture isolates the pilot era, before the Advanced reading curriculum.
    for chapter in (target / "advanced").glob("[0-9][0-9]-*"):
        shutil.rmtree(chapter)
    shutil.rmtree(target / "basic/01-du-lieu-database/03-kieu-du-lieu-null")
    chapter = target / "basic/01-du-lieu-database/chapter.yaml"
    chapter.write_text(chapter.read_text().replace("  - 03-kieu-du-lieu-null\n", ""))
    curriculum = target / "curriculum.yaml"
    curriculum.write_text(
        curriculum.read_text()
        .replace("  - path: basic/03-sql-co-ban-cot-loi\n    order: 3\n", "")
        .replace("  - path: basic/04-bieu-thuc-va-ham\n    order: 4\n", "")
        .replace("  - path: basic/05-hoan-thien-sql-basic\n    order: 5\n", "")
    )
    curriculum.write_text(
        re.sub(
            r"(- id: intermediate\n(?:  .*\n)*?)  chapters:\n(?:  - .*\n    order: \d\n)+",
            r"\1  chapters: []\n",
            curriculum.read_text(),
        )
    )
    curriculum.write_text(
        re.sub(
            r"(- id: advanced\n(?:  .*\n)*?)  chapters:\n(?:  - .*\n    order: \d+\n)+",
            r"\1  chapters: []\n",
            curriculum.read_text(),
        )
    )
    for folder in ("01-database-la-gi", "02-bang-khoa-quan-he"):
        path = target / "basic/01-du-lieu-database" / folder / "lesson.md"
        path.write_text(path.read_text().replace("status: published", "status: draft"))
    return target


def edit_lesson(root, folder="01-select", replace=None):
    path = root / "basic/02-select-where" / folder / "lesson.md"
    source = path.read_text()
    for old, new in (replace or {}).items():
        source = source.replace(old, new)
    path.write_text(source)
    return path


BASIC_ORDER = [
    "sql-basic-database-la-gi",
    "sql-basic-bang-khoa-quan-he",
    "sql-basic-kieu-du-lieu-null",
    "sql-pilot-select",
    "sql-pilot-where",
    "sql-basic-select-from",
    "sql-basic-where",
    "sql-basic-order-limit-offset",
    "sql-basic-distinct",
    "sql-basic-in-between-like",
    "sql-basic-ham-sql-co-ban",
    "sql-basic-ham-tong-hop",
    "sql-basic-group-by-having",
    "sql-basic-bieu-thuc-so-hoc",
    "sql-basic-ham-so",
    "sql-basic-ngay-gio",
    "sql-basic-cast-chuyen-kieu",
    "sql-basic-case-when",
    "sql-basic-cau-select-hoan-chinh",
    "sql-basic-thuc-hanh-tong-hop",
]
INTERMEDIATE_ORDER = [
    "sql-intermediate-inner-join",
    "sql-intermediate-left-join",
    "sql-intermediate-join-nhieu-bang",
    "sql-intermediate-right-full-join",
    "sql-intermediate-self-join",
    "sql-intermediate-cross-join",
    "sql-intermediate-set-operations",
    "sql-intermediate-subquery",
    "sql-intermediate-cte",
    "sql-intermediate-conditional-aggregation",
    "sql-intermediate-ranking-window",
    "sql-intermediate-aggregate-window",
    "sql-intermediate-value-offset-window",
    "sql-intermediate-distribution-window",
    "sql-intermediate-advanced-grouping",
    "sql-intermediate-index-sargable",
    "sql-intermediate-explain-plan",
]
REPLACES = {
    "sql-basic-kieu-du-lieu-null": "basic-03",
    "sql-basic-select-from": "basic-04",
    "sql-basic-where": "basic-06",
    "sql-basic-order-limit-offset": "basic-16",
    "sql-basic-distinct": "basic-20",
    "sql-basic-in-between-like": "basic-09",
    "sql-basic-ham-sql-co-ban": "basic-25",
    "sql-basic-ham-tong-hop": "basic-32",
    "sql-basic-group-by-having": "basic-41",
    "sql-basic-bieu-thuc-so-hoc": "basic-05",
    "sql-basic-ham-so": "basic-26",
    "sql-basic-ngay-gio": "basic-27",
    "sql-basic-cast-chuyen-kieu": "basic-28",
    "sql-basic-cau-select-hoan-chinh": "basic-45",
    "sql-basic-thuc-hanh-tong-hop": "basic-50",
}


def test_load_and_resolve_content():
    index, warnings = load_content()
    assert not warnings
    assert index["course_id"] == "sql"
    assert [lesson["id"] for lesson in index["lessons"] if lesson["level_id"] != "advanced"] == (
        BASIC_ORDER + INTERMEDIATE_ORDER
    )
    assert resolve_lesson(index, "basic/02-select-where/01-select")["id"] == "sql-pilot-select"
    assert resolve_lesson(index, "missing") is None
    # The Basic count includes the two superseded pilots. Advanced includes the
    # scenario exercises for recursive queries, which the lesson runner cannot execute.
    exercise_counts = {
        level: sum(
            len(lesson["exercises"]) for lesson in index["lessons"] if lesson["level_id"] == level
        )
        for level in ("basic", "intermediate", "advanced")
    }
    assert exercise_counts == {"basic": 59, "intermediate": 35, "advanced": 20}
    assert all(lesson["status"] == "published" for lesson in index["lessons"])


def test_imported_lessons_replace_legacy_ids_by_topic_without_duplicates():
    index, _ = load_content()
    lessons = {lesson["id"]: lesson for lesson in index["lessons"]}
    for lesson_id, legacy in REPLACES.items():
        assert lessons[lesson_id]["replaces_legacy_id"] == legacy
    targets = [
        lesson["replaces_legacy_id"] for lesson in lessons.values() if lesson["replaces_legacy_id"]
    ]
    assert len(targets) == len(set(targets))
    # The two pilots are superseded exactly once and are not replacements themselves.
    superseded = [p for lesson in lessons.values() for p in lesson["supersedes_pilot_ids"]]
    assert sorted(superseded) == ["sql-pilot-select", "sql-pilot-where"]
    assert lessons["sql-basic-select-from"]["supersedes_pilot_ids"] == ["sql-pilot-select"]
    assert lessons["sql-basic-where"]["supersedes_pilot_ids"] == ["sql-pilot-where"]


def test_advanced_content_covers_all_chapter_routes_with_targeted_practice():
    index, warnings = load_content()
    assert not warnings
    lessons = [
        lesson
        for lesson in index["lessons"]
        if lesson["level_id"] == "advanced" and lesson["replaces_legacy_id"]
    ]
    legacy_theory = {
        f"advanced-{number:02d}"
        for number in [
            1,
            2,
            3,
            4,
            7,
            8,
            9,
            10,
            11,
            12,
            13,
            17,
            18,
            19,
            22,
            23,
            24,
            27,
            28,
            29,
            32,
            33,
            36,
            37,
            38,
            41,
            42,
            43,
            44,
            45,
            46,
        ]
    }
    chapter_quizzes = {f"advanced-{number:02d}" for number in [5, 14, 20, 25, 30, 34, 39, 47]}
    all_units = {f"advanced-{number:02d}" for number in range(1, 51)}
    assert {lesson["replaces_legacy_id"] for lesson in lessons} == all_units
    for lesson in lessons:
        unit_id = lesson["replaces_legacy_id"]
        expected_questions = (
            1 if unit_id in legacy_theory else 2 if unit_id in chapter_quizzes else 0
        )
        assert len(lesson["quizzes"]) == expected_questions
        assert len(lesson["en"]["quizzes"]) == expected_questions
        if unit_id not in legacy_theory:
            assert lesson["exercises"] == []
        assert lesson["tables_used"] == []
        if unit_id not in legacy_theory | chapter_quizzes:
            # Guided labs use scratch PostgreSQL rather than the shared dataset runner.
            body = (CONTENT / lesson["slug"] / "lesson.md").read_text()
            assert "```sql\n" in body
            assert "```sql runnable" not in body


def test_bai_03_to_11_use_unit_price_never_a_price_column():
    # `price` may appear in prose explaining the mistake, never as SQL or column metadata.
    import re

    index, _ = load_content()
    for lesson in index["lessons"]:
        if lesson["level_id"] == "advanced" or lesson["id"] in {
            "sql-pilot-select",
            "sql-pilot-where",
        }:
            continue
        assert "price" not in lesson["columns_used"].get("products", []), lesson["id"]
        folder = CONTENT / lesson["slug"]
        sql = re.findall(r"```sql[^\n]*\n(.*?)```", (folder / "lesson.md").read_text(), re.S)
        sql += [e["starter_code"] for e in lesson["exercises"] if e["type"].startswith("sql_")]
        for statement in sql:
            assert not re.search(r"(?<![_\w])price(?![_\w])", statement), (lesson["id"], statement)


@pytest.mark.parametrize(
    "field,value",
    [
        ("schema_version", 2),
        ("status", "review"),
        ("estimated_minutes", -1),
        ("order", "1"),
        ("id", "bad id"),
        ("reference_sql", "SELECT 1"),
    ],
)
def test_strict_lesson_contract(field, value):
    valid, _ = parse_lesson((CONTENT / "basic/02-select-where/01-select/lesson.md").read_text())
    valid[field] = value
    with pytest.raises(ValidationError):
        Lesson.model_validate(valid)


@pytest.mark.parametrize(
    "field",
    ["description", "estimated_minutes", "dataset_id", "tables_used", "prerequisites", "status"],
)
def test_required_metadata(field):
    valid, _ = parse_lesson((CONTENT / "basic/02-select-where/01-select/lesson.md").read_text())
    del valid[field]
    with pytest.raises(ValidationError):
        Lesson.model_validate(valid)


def test_duplicate_ids(content):
    edit_lesson(content, "02-where", {"id: sql-pilot-where": "id: sql-pilot-select"})
    with pytest.raises(ContentError, match="Duplicate ID: sql-pilot-select"):
        load_content(content)


def test_duplicate_activity_ids(content):
    path = content / "basic/02-select-where/02-where/exercises.json"
    data = json.loads(path.read_text())
    data["exercises"][0]["id"] = "sql-quiz-select"
    path.write_text(json.dumps(data))
    with pytest.raises(ContentError, match="Duplicate ID"):
        load_content(content)


@pytest.mark.parametrize(
    "old,new,diagnostic",
    [
        (
            'dc:exercise id="sql-ex-select"',
            'dc:exercise id="missing"',
            "Invalid exercise reference",
        ),
        ('dc:quiz id="sql-quiz-select"', 'dc:quiz id="missing"', "Invalid quiz reference"),
        ("dataset_id: sales_orders_v1", "dataset_id: missing", "Invalid dataset reference"),
        ("prerequisites: []", "prerequisites: [missing]", "Missing/invalid prerequisite"),
        (
            'dc:schema tables="customers,orders"',
            'dc:schema tables="missing"',
            "Invalid table reference",
        ),
        ('dc:schema tables="customers,orders"', 'dc:widget id="x"', "Unsupported HTML/block"),
    ],
)
def test_broken_references_fail_published(content, old, new, diagnostic):
    edit_lesson(content, replace={old: new})
    with pytest.raises(ContentError, match=diagnostic):
        load_content(content)


def test_missing_lesson_manifest_entry(content):
    path = content / "basic/02-select-where/chapter.yaml"
    path.write_text(path.read_text().replace("  - 02-where\n", ""))
    with pytest.raises(ContentError, match="Missing lesson reference"):
        load_content(content)


def test_missing_lesson_file(content):
    (content / "basic/02-select-where/01-select/lesson.md").unlink()
    with pytest.raises(ContentError, match="lesson.md"):
        load_content(content)


def test_duplicate_ordering(content):
    edit_lesson(content, "02-where", {"order: 2": "order: 1"})
    with pytest.raises(ContentError, match="Duplicate ordering"):
        load_content(content)


def test_deterministic_order(content):
    path = content / "basic/02-select-where/chapter.yaml"
    path.write_text(
        path.read_text().replace("  - 01-select\n  - 02-where", "  - 02-where\n  - 01-select")
    )
    index, _ = load_content(content)
    assert [lesson["order"] for lesson in index["lessons"]] == [1, 2]
    assert [level["order"] for level in index["levels"]] == [1, 2, 3]


def test_drafts_filtered_and_reference_warnings(content):
    edit_lesson(
        content,
        "02-where",
        {
            "status: published": "status: draft",
            "prerequisites: [sql-pilot-select]": "prerequisites: [missing]",
        },
    )
    index, warnings = load_content(content)
    assert len(index["lessons"]) == 1
    assert "Missing/invalid prerequisite" in warnings[0]
    preview, _ = load_content(content, include_drafts=True)
    assert len(preview["lessons"]) == 4
    assert [lesson["id"] for lesson in preview["lessons"][:2]] == [
        "sql-basic-database-la-gi",
        "sql-basic-bang-khoa-quan-he",
    ]


def test_published_cannot_depend_on_draft(content):
    edit_lesson(content, replace={"status: published": "status: draft"})
    with pytest.raises(ContentError, match="depends on draft"):
        load_content(content)


def test_draft_bad_format_still_fails(content):
    edit_lesson(
        content,
        "02-where",
        {"status: published": "status: draft", "schema_version: 1": "schema_version: 9"},
    )
    with pytest.raises(ContentError, match="schema_version"):
        load_content(content)


def test_markdown_ast_and_inline_positions():
    blocks = parse_markdown(
        '## Start\n\n**Text**\n\n<!-- dc:exercise id="abc" -->\n'
        '\nAfter\n\n<!-- dc:quiz id="def" -->\n'
    )
    nonblank = [block for block in blocks if block["type"] != "blank_line"]
    assert [b["type"] for b in nonblank] == [
        "heading",
        "paragraph",
        "exercise",
        "paragraph",
        "quiz",
    ]
    assert nonblank[2]["id"] == "abc"
    assert nonblank[1]["children"][0]["type"] == "strong"


def test_markers_inside_fences_are_literal():
    blocks = parse_markdown('```sql\n<!-- dc:quiz id="literal" -->\n```')
    assert blocks[0]["type"] == "block_code"
    assert "dc:quiz" in blocks[0]["raw"]
    assert parse_markdown("```sql runnable\nSELECT 1;\n```")[0]["attrs"]["info"] == "sql runnable"


@pytest.mark.parametrize(
    "source",
    [
        "<script>alert(1)</script>",
        "<img src=x onerror=alert(1)>",
        '<!-- dc:unknown id="x" -->',
        'text <!-- dc:quiz id="abc" -->',
        "```sql arbitrary\nSELECT 1;\n```",
        "[bad](javascript:alert%281%29)",
        "![bad](data:image/svg+xml,xx)",
        '<!-- dc:schema tables="orders" onclick="x" -->',
    ],
)
def test_html_and_unsupported_blocks_rejected(source):
    with pytest.raises(ContentError):
        parse_markdown(source)


def test_standard_markdown_features():
    source = "# Heading\n\n> Note\n\n1. First\n2. Second\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n![Schema](/images/schema.png)\n\n[Link](https://example.com)"
    nodes = parse_markdown(source)
    types = {node["type"] for node in nodes}
    assert {"heading", "block_quote", "list", "table", "paragraph"} <= types


def test_invalid_yaml_and_json(content):
    with pytest.raises(ContentError, match="Duplicate YAML key"):
        parse_yaml("id: first\nid: second")
    path = content / "basic/02-select-where/01-select/exercises.json"
    path.write_text('{"schema_version":1,')
    with pytest.raises(ContentError, match="exercises.json"):
        load_content(content)


def test_prerequisite_cycle(content):
    edit_lesson(content, replace={"prerequisites: []": "prerequisites: [sql-pilot-where]"})
    with pytest.raises(ContentError, match="Prerequisite cycle"):
        load_content(content)


def test_add_lesson_requires_only_files_and_manifest(content):
    chapter = content / "basic/02-select-where"
    shutil.copytree(chapter / "02-where", chapter / "03-new")
    edit_lesson(
        content,
        "03-new",
        {
            "id: sql-pilot-where": "id: sql-pilot-new",
            "order: 2": "order: 3",
            'id="sql-ex-where"': 'id="sql-ex-new"',
            'id="sql-quiz-where"': 'id="sql-quiz-new"',
        },
    )
    for filename, old, new in [
        ("exercises.json", "sql-ex-where", "sql-ex-new"),
        ("quizzes.json", "sql-quiz-where", "sql-quiz-new"),
    ]:
        path = chapter / "03-new" / filename
        path.write_text(path.read_text().replace(old, new))
    path = chapter / "chapter.yaml"
    value = yaml.safe_load(path.read_text())
    value["lessons"].append("03-new")
    path.write_text(yaml.safe_dump(value, allow_unicode=True))
    index, _ = load_content(content)
    assert index["lessons"][-1]["id"] == "sql-pilot-new"


def test_private_answers_never_in_public_index(content):
    index, _ = load_content(content)
    serialized = json.dumps(index)
    for forbidden in ["correct_option_ids", "reference_sql", "private_canary", "CHALKLINE_PRIVATE"]:
        assert forbidden not in serialized
    path = content / "basic/02-select-where/01-select/quizzes.json"
    value = json.loads(path.read_text())
    value["quizzes"][0]["options"][0]["correct"] = True
    path.write_text(json.dumps(value))
    with pytest.raises(ContentError, match="Extra inputs are not permitted"):
        load_content(content)


@pytest.mark.parametrize(
    "quiz_type",
    ["multiple_choice", "multiple_select", "true_false", "predict_sql_output", "find_sql_error"],
)
def test_quiz_types(quiz_type):
    quiz = copy.deepcopy(resolve_lesson(load_content()[0], "sql-pilot-where")["quizzes"][0])
    quiz["type"] = quiz_type
    quiz["sql"] = "SELECT 1"
    assert Quiz.model_validate(quiz).type == quiz_type


def test_path_traversal_rejected(content):
    path = content / "curriculum.yaml"
    path.write_text(path.read_text().replace("basic/02-select-where", "../../private"))
    with pytest.raises(ContentError, match="Invalid chapter path"):
        load_content(content)


def test_chapters_sort_by_manifest_order_not_directory_or_array(content):
    first = content / "basic/01-other"
    shutil.copytree(content / "basic/02-select-where", first)
    for path in first.rglob("*"):
        if path.is_file():
            source = path.read_text()
            for old, new in [
                ("sql-select-where-pilot", "sql-other-pilot"),
                ("sql-pilot-", "sql-other-"),
                ("sql-ex-", "sql-other-ex-"),
                ("sql-quiz-", "sql-other-quiz-"),
            ]:
                source = source.replace(old, new)
            if path.name == "chapter.yaml":
                source = source.replace("order: 2", "order: 3")
            path.write_text(source)
    path = content / "curriculum.yaml"
    curriculum = yaml.safe_load(path.read_text())
    curriculum["levels"][0]["chapters"].insert(0, {"path": "basic/01-other", "order": 3})
    path.write_text(yaml.safe_dump(curriculum, allow_unicode=True))
    index, _ = load_content(content)
    assert [chapter["id"] for chapter in index["chapters"]] == [
        "sql-du-lieu-database",
        "sql-select-where-pilot",
        "sql-other-pilot",
    ]
    assert [lesson["id"] for lesson in index["lessons"]] == [
        "sql-pilot-select",
        "sql-pilot-where",
        "sql-other-select",
        "sql-other-where",
    ]


def test_time_breakdown_must_sum_to_estimated_minutes():
    valid, _ = parse_lesson((CONTENT / "basic/02-select-where/01-select/lesson.md").read_text())
    valid["time_breakdown"] = {"reading": 2, "practice": 2, "quiz": 1}
    Lesson.model_validate(valid)
    valid["time_breakdown"]["quiz"] = 0
    with pytest.raises(ValidationError, match="time_breakdown"):
        Lesson.model_validate(valid)
    valid["time_breakdown"].pop("quiz")
    with pytest.raises(ValidationError, match="quiz"):
        Lesson.model_validate(valid)


def test_invalid_lesson_column_reference(content):
    path = edit_lesson(content, "01-select")
    source = path.read_text().replace(
        "tables_used: [customers, orders]",
        "tables_used: [customers, orders]\ncolumns_used:\n  customers: [missing_column]",
    )
    path.write_text(source)
    with pytest.raises(ContentError, match="Invalid column reference"):
        load_content(content)


def test_columns_must_belong_to_declared_tables(content):
    path = edit_lesson(content, "01-select")
    source = path.read_text().replace(
        "tables_used: [customers, orders]",
        "tables_used: [customers, orders]\ncolumns_used:\n  products: [product_id]",
    )
    path.write_text(source)
    with pytest.raises(ContentError, match="must belong to tables_used"):
        load_content(content)


def test_replacement_metadata_keeps_pilot_unmodified(content):
    path = edit_lesson(content, "01-select")
    path.write_text(
        path.read_text().replace(
            "status: published",
            "replaces_legacy_id: basic-04\n"
            "supersedes_pilot_ids: [sql-pilot-where]\nstatus: published",
        )
    )
    index, warnings = load_content(content)
    assert not warnings
    replacement = resolve_lesson(index, "sql-pilot-select")
    assert replacement["replaces_legacy_id"] == "basic-04"
    assert replacement["supersedes_pilot_ids"] == ["sql-pilot-where"]


def test_replacement_target_must_stay_in_level(content):
    path = edit_lesson(content, "01-select")
    path.write_text(
        path.read_text().replace(
            "status: published", "replaces_legacy_id: advanced-04\nstatus: published"
        )
    )
    with pytest.raises(ContentError, match="must stay in its level"):
        load_content(content)


def test_published_lesson_rejects_theory_after_quiz(content):
    path = content / "basic/02-select-where/01-select/lesson.md"
    path.write_text(path.read_text() + "\nĐoạn giảng không được nằm sau Quiz.\n")
    with pytest.raises(ContentError, match="Quiz must follow all lesson theory"):
        load_content(content)
