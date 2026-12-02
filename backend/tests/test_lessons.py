"""Every query in every lesson file runs on the sample tables (spec 040).

Lessons never state results: they show queries the Stepper runs. So a lesson is right when
each of its queries steps through, and each practice reference checks as its own answer.
"""

import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper import lesson_md
from sqlstepper.engine import Engine

from .conftest import signed_in

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src"
LESSONS = sorted(
    [
        *(FRONTEND / "learn" / "lessons").glob("*.json"),
        # The browser tests' lessons (spec 045) run on DuckDB too, so they stay true.
        *(FRONTEND.parent / "e2e" / "fixtures" / "lessons").glob("*.json"),
    ]
)
SAMPLES = json.loads((FRONTEND / "samples.json").read_text())

# A figure's colours follow the page's tokens (spec 044): a colour is a token or currentColor.
_PAINT = {"fill", "stroke", "stop-color", "flood-color", "lighting-color", "color"}
_TOKEN = re.compile(r"^(none|currentColor|transparent|var\(--(color|clause)-[a-z0-9-]+\))$")


def _questions(unit: dict) -> list[dict]:
    return unit.get("quiz", {}).get("questions", [])


def _exercises(unit: dict) -> list[dict]:
    return unit.get("practice", {}).get("exercises", [])


def _figures(unit: dict) -> list[dict]:
    return [b for b in unit.get("learn", {}).get("blocks", []) if "figure" in b]


def svg_problems(svg: str) -> list[str]:
    """What keeps a figure's drawing from being shown as part of the page (spec 044)."""
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        return [f"not well-formed: {e}"]
    problems = []
    if not root.tag.endswith("svg"):
        problems.append("not an svg")
    if "viewBox" not in root.attrib:
        problems.append("no viewBox")
    if "width" in root.attrib or "height" in root.attrib:
        problems.append("a fixed size: it must scale with the column")
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in {"script", "foreignObject", "style"}:
            problems.append(f"<{tag}>")
        styles = dict(
            part.split(":", 1) for part in el.attrib.get("style", "").split(";") if ":" in part
        )
        attrs = {**el.attrib, **{k.strip(): v for k, v in styles.items()}}
        for name, value in attrs.items():
            name = name.split("}")[-1]
            value = value.strip()
            if name.startswith("on"):
                problems.append(f"an event handler ({name})")
            if name == "href" and not value.startswith("#"):
                problems.append(f"an outside link ({value})")
            if name == "font-family":
                problems.append("its own font: the page sets it")
            if name in _PAINT and not _TOKEN.match(value):
                problems.append(f"a colour of its own ({name}={value})")
    return problems


def svg_texts(svg: str) -> list[str]:
    """Every line of text the drawing shows."""
    root = ET.fromstring(svg)
    return [
        "".join(el.itertext()).strip()
        for el in root.iter()
        if el.tag.split("}")[-1] in {"text", "tspan"} and "".join(el.itertext()).strip()
    ]


def cell_text(value) -> str:
    """A result cell as a figure writes it."""
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    return str(value)


def figure_problems(block: dict, svg: str | None) -> list[str]:
    """A figure block's own problems: its text alternative, its drawing, its values shown."""
    problems = []
    if not str(block.get("alt", "")).strip():
        problems.append("no text alternative")
    if svg is None:
        return [*problems, f"no drawing figures/{block['figure']}.svg"]
    problems += svg_problems(svg)
    if problems:
        return problems
    if bool(block.get("query")) != bool(block.get("shows")):
        problems.append("a query and the values it shows go together")
    texts = set(svg_texts(svg))
    for row in block.get("shows", []):
        for value in row:
            if cell_text(value) not in texts:
                problems.append(f"shows {cell_text(value)!r}, which the drawing does not")
    return problems


def _skip_if_legacy(path: Path) -> None:
    """A unit not yet rewritten on the English data (spec 048) is not checked against it."""
    if json.loads(path.read_text()).get("legacy"):
        pytest.skip("not yet rewritten on the course's new data")


def test_every_preview_is_duckdbs_first_rows():
    for path in LESSONS:
        unit = json.loads(path.read_text())
        if unit.get("legacy"):
            continue
        for exercise in _exercises(unit):
            if exercise.get("preview"):
                assert exercise["preview"] == lesson_md.preview(exercise["reference"]), path.stem


def _block_lists(unit: dict) -> list[list[dict]]:
    """Every list of blocks a unit shows: Learn, intros, questions' and exercises' parts."""
    lists = [unit.get("learn", {}).get("blocks", [])]
    lists += [unit.get(part, {}).get("intro", []) for part in ("quiz", "practice")]
    lists += [unit.get("practice", {}).get("outro", [])]
    for question in _questions(unit):
        lists += [question.get("after", []), question.get("blocks", [])]
    for exercise in _exercises(unit):
        task = exercise["task"]
        lists += [task if isinstance(task, list) else [], exercise.get("after", [])]
        lists += [exercise.get("solution", [])]
    return lists


def _queries(unit: dict) -> list[str]:
    """Every query a learner can run: those not marked as shown only."""
    found = [
        b["sql"]
        for blocks in _block_lists(unit)
        for b in blocks
        if "sql" in b and b.get("run", True) and not b.get("fails")
    ]
    found += [b["query"] for b in _figures(unit) if b.get("query")]
    for exercise in _exercises(unit):
        if exercise.get("worked"):
            continue
        found.append(exercise["reference"])
        if exercise.get("starter"):
            found.append(exercise["starter"])
    return found


def _failing(unit: dict) -> list[str]:
    """The queries a draft shows failing on purpose ("**Lỗi**"): they must fail."""
    return [
        b["sql"]
        for blocks in _block_lists(unit)
        for b in blocks
        if "sql" in b and b.get("fails") and b.get("run", True)
    ]


def _stated(unit: dict) -> list[tuple[str, dict]]:
    """Each query whose result the draft states, on the course data as it is (not after a
    statement of the unit changed it), with that result table."""
    found = []
    for blocks in _block_lists(unit):
        for sql, _, block in zip(blocks, blocks[1:], blocks[2:], strict=False):
            if block.get("result") and "sql" in sql and _unchanged(sql):
                found.append((sql["sql"], block))
    for question in _questions(unit):
        after = question.get("after", [])
        sql = question.get("sql")
        if sql and len(after) > 1 and after[1].get("result") and lesson_md.runs(sql):
            found.append((sql, after[1]))
    for exercise in _exercises(unit):
        if exercise.get("result"):
            found.append((exercise["reference"], exercise["result"]))
    return found


def _unchanged(block: dict) -> bool:
    """A query that reads the course data as it is: runnable, or shown only because the
    Stepper cannot step it yet (ROLLUP…) while DuckDB can run it."""
    if block.get("run", True):
        return True
    if not re.search(r"(?i)\b(rollup|cube|grouping sets)\b", block["sql"]):
        return False
    # The same query without its grouping would run: it reads only the course data.
    return lesson_md.runs(re.sub(r"(?i)\b(rollup|cube|grouping sets)\s*\(", "(", block["sql"]))


def _same(cell: str) -> str:
    """A cell as the author writes it and as DuckDB gives it, made comparable: the author
    shows spaces as "·" inside quotes, and a table's cells lose their outer spaces; true
    and TRUE, 0.30 and 0.3, 9603.0 and 9603 are the same value."""
    from decimal import Decimal, InvalidOperation

    text = str(cell)
    if len(text) > 1 and text[0] == text[-1] == "'":
        text = text[1:-1]
    text = " ".join(text.replace("·", " ").split())
    if text.lower() in ("true", "false"):
        return text.lower()
    try:
        number = Decimal(text)
    except InvalidOperation:
        return text
    return format(number.normalize(), "f") if number == number else text


def stated_problem(sql: str, stated: dict, columns: list[str], rows: list[list]) -> str | None:
    """How a stated result differs from DuckDB's, or None. A table cut short ("… và N dòng
    nữa") shows DuckDB's first rows when the query orders them, else rows of its result."""
    header, *shown = stated["table"]
    if header != columns:
        return f"columns {header} are not {columns}"
    result = [tuple(_same(cell_text(v)) for v in row) for row in rows]
    shown = [tuple(_same(c) for c in row) for row in shown]
    total = len(shown) + stated.get("more", 0)
    if total != len(result):
        return f"{total} rows stated, DuckDB has {len(result)}"
    missing = Counter(shown) - Counter(result)
    if missing:
        return f"rows not in DuckDB's result: {list(missing)[:3]}"
    # Rows in order: those shown are DuckDB's first, rows that tie may come in any order.
    if lesson_md._orders(sql) and Counter(shown) != Counter(result[: len(shown)]):
        return f"rows {shown[:3]}… are not DuckDB's first {result[:3]}…"
    return None


COURSE = json.loads((FRONTEND / "learn" / "course-data.json").read_text())


@pytest.fixture(scope="module")
def course_engine() -> Engine:
    """One engine with the course's data (spec 047), shared: lessons only read it."""
    shared = Engine()
    loader = TestClient(app_module.app)
    original, app_module.engine = app_module.engine, shared
    try:
        signed_in(loader)
        for table in COURSE["tables"]:
            loaded = loader.post("/api/tables/grid", json=table)
            assert loaded.status_code == 200, loaded.json()
    finally:
        app_module.engine = original
    return shared


@pytest.fixture
def client(monkeypatch, course_engine) -> TestClient:
    monkeypatch.setattr(app_module, "engine", course_engine)
    return signed_in(TestClient(app_module.app))


def test_the_course_data_is_the_seeds():
    from sqlstepper import course_data

    assert course_data.build(course_data.SEED.read_text()) == COURSE


def test_there_are_lessons():
    assert LESSONS


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_lesson_file_shape(path: Path):
    unit = json.loads(path.read_text())
    assert unit["unit"] == path.stem
    assert set(unit) <= {"unit", "draft", "legacy", "minutes", "learn", "quiz", "practice"}
    for question in _questions(unit):
        assert sum(1 for o in question["options"] if o.get("correct")) == 1
        assert all(o["why"] for o in question["options"])
    kinds = ({"text"}, {"heading"}, {"note"}, {"plain"})
    for blocks in _block_lists(unit):
        for block in blocks:
            if "sql" in block:
                assert set(block) <= {"sql", "caption", "run", "fails"}, block
            elif "table" in block:
                assert set(block) <= {"table", "result", "more"}, block
            else:
                assert "figure" in block or set(block) in kinds, block
    names = {t["name"] for t in COURSE["tables"]} | {t["name"] for t in SAMPLES["tables"]}
    for exercise in _exercises(unit):
        assert exercise["title"] and exercise["task"]
        assert exercise.get("worked") or exercise.get("reference")
        assert set(exercise["tables"]) <= names


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_lesson_query_steps_through(client, path: Path):
    _skip_if_legacy(path)
    for sql in _queries(json.loads(path.read_text())):
        result = client.post("/api/steps", json={"sql": sql})
        assert result.status_code == 200, (sql, result.json())


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_reference_is_its_own_answer(client, path: Path):
    _skip_if_legacy(path)
    for exercise in _exercises(json.loads(path.read_text())):
        if exercise.get("worked"):
            continue  # Read, never checked (spec 047).
        reference = exercise["reference"]
        body = {"sql": reference, "reference": reference, "ordered": exercise.get("ordered", False)}
        assert client.post("/api/check", json=body).json()["correct"] is True
        if exercise.get("starter"):
            starter = {"sql": exercise["starter"], "reference": reference}
            # A starter is where the learner begins, never the answer itself.
            assert client.post("/api/check", json=starter).json()["correct"] is False


# Figures (spec 044): checked on the lessons, and on small drawings made here for the rules.
GOOD = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 40">'
    '<rect width="200" height="40" fill="var(--color-surface)" stroke="currentColor"/>'
    '<text x="8" y="24" fill="var(--clause-where)">Hue</text>'
    '<text x="80" y="24">TRUE</text></svg>'
)


def test_a_figure_in_tokens_with_its_values_passes():
    block = {"figure": "f", "alt": "Hue kept", "query": "SELECT 1", "shows": [["Hue", "TRUE"]]}
    assert figure_problems(block, GOOD) == []


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (('fill="var(--color-surface)"', 'fill="#123456"'), "a colour of its own"),
        (('viewBox="0 0 200 40"', 'viewBox="0 0 200 40" width="200"'), "a fixed size"),
        (("</svg>", "<script>alert(1)</script></svg>"), "<script>"),
        (("<rect ", '<rect onclick="x()" '), "an event handler"),
        (("<text x", '<text font-family="Arial" x'), "its own font"),
        (("Hue", "Hoi An"), "shows 'Hue'"),
    ],
)
def test_a_figure_breaking_a_rule_is_refused(change, problem):
    block = {"figure": "f", "alt": "Hue kept", "query": "SELECT 1", "shows": [["Hue", "TRUE"]]}
    found = figure_problems(block, GOOD.replace(*change))
    assert any(problem in p for p in found), found


def test_a_figure_without_a_text_alternative_or_drawing_is_refused():
    assert "no text alternative" in figure_problems({"figure": "f", "alt": " "}, GOOD)
    assert any("no drawing" in p for p in figure_problems({"figure": "f", "alt": "x"}, None))


def test_cells_are_written_as_the_stepper_writes_them():
    assert [cell_text(v) for v in (None, True, False, 3, "Hue")] == [
        "NULL",
        "TRUE",
        "FALSE",
        "3",
        "Hue",
    ]


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_figure_is_drawn_in_tokens_and_shows_duckdbs_values(client, path: Path):
    _skip_if_legacy(path)
    for block in _figures(json.loads(path.read_text())):
        drawing = lesson_md.drawing(block["figure"])
        svg = drawing.read_text() if drawing.exists() else None
        assert figure_problems(block, svg) == [], block["figure"]
        if not block.get("query"):
            continue
        steps = client.post("/api/steps", json={"sql": block["query"]}).json()["steps"]
        result = Counter(tuple(cell_text(v) for v in row) for row in steps[-1]["rows"])
        shown = Counter(tuple(cell_text(v) for v in row) for row in block["shows"])
        assert shown == result, block["figure"]


# Drafts (spec 044): every draft in docs/lessons is what its lesson file says.

DRAFTS = sorted(lesson_md.drafts().values())


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_result_a_draft_states_is_duckdbs(course_engine, path: Path):
    _skip_if_legacy(path)
    problems = []
    for sql, stated in _stated(json.loads(path.read_text())):
        # DuckDB itself on the course data, as the learner's DuckDB would answer.
        columns, rows = course_engine.run(lesson_md._statement(sql))
        keep = [i for i, c in enumerate(columns) if not c.startswith("__")]
        problem = stated_problem(
            sql, stated, [columns[i] for i in keep], [[row[i] for i in keep] for row in rows]
        )
        if problem:
            problems.append(f"{sql.splitlines()[0][:60]}: {problem}")
    assert problems == []


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_query_shown_failing_fails(client, path: Path):
    _skip_if_legacy(path)
    for sql in _failing(json.loads(path.read_text())):
        assert client.post("/api/steps", json={"sql": sql}).status_code == 400, sql


def test_a_stated_result_is_checked_whole_or_cut_short():
    rows = [[1, "An"], [2, None], [3, "Chi"]]
    whole = {"table": [["id", "name"], ["1", "An"], ["2", "NULL"], ["3", "Chi"]]}
    assert stated_problem("SELECT 1", whole, ["id", "name"], rows) is None
    cut = {"table": [["id", "name"], ["1", "An"]], "more": 2}
    assert stated_problem("SELECT 1 ORDER BY 1", cut, ["id", "name"], rows) is None
    assert "rows stated" in stated_problem("SELECT 1", {**cut, "more": 1}, ["id", "name"], rows)
    late = {"table": [["id", "name"], ["3", "Chi"]], "more": 2}
    assert "first" in stated_problem("SELECT 1 ORDER BY 1", late, ["id", "name"], rows)
    wrong = {"table": [["id", "name"], ["2", "An"]], "more": 2}
    assert "not in" in stated_problem("SELECT 1", wrong, ["id", "name"], rows)
    spaced = {"table": [["id", "name"], ["1", "'An'"], ["2", "NULL"], ["3", "Chi"]]}
    assert stated_problem("SELECT 1", spaced, ["id", "name"], rows) is None
    assert "columns" in stated_problem("SELECT 1", whole, ["id", "ten"], rows)


@pytest.mark.parametrize("draft", DRAFTS, ids=lambda p: p.stem)
def test_every_draft_matches_its_lesson_file(draft: Path):
    lesson = lesson_md.target(lesson_md.unit_of(draft) or draft.stem)
    assert lesson.exists(), f"run: uv run python -m sqlstepper.lesson_md {draft.stem}"
    existing = json.loads(lesson.read_text())
    assert lesson_md.convert(draft.read_text(), existing, unit=lesson_md.unit_of(draft)) == existing


DRAFT = """# Bài: basic-99
## Learn
### Mục một
Một đoạn có **chữ đậm**.

```sql
SELECT 1
```
> Chú thích.

[Vẽ]
Loại: sơ đồ
Nội dung: hai hộp,
  nối bằng một mũi tên.
Thông điệp: Một câu.
Phác thảo: (tùy chọn)

## Quiz
### Câu 1: Hỏi gì?
- [ ] Sai
  Vì: lý do sai
- [x] Đúng
  Vì: lý do đúng
Gợi ý: nghĩ đi

## Practice
### Bài 1: Tên
Đề: Làm gì đó.
Bảng: customers, orders
Đáp án mẫu:
```sql
SELECT name FROM customers
```
Thứ tự dòng quan trọng: có
"""


def test_a_draft_in_vietnamese_labels_becomes_a_lesson():
    lesson = lesson_md.convert(DRAFT)
    heading, *blocks = lesson["learn"]["blocks"]
    assert heading == {"heading": "Mục một"}
    assert blocks[0] == {"text": "Một đoạn có **chữ đậm**."}
    assert blocks[1] == {"sql": "SELECT 1", "caption": "Chú thích."}
    assert blocks[2] == {
        "figure": "basic-99-1",
        "alt": "hai hộp, nối bằng một mũi tên.",
        "caption": "Một câu.",
    }
    question = lesson["quiz"]["questions"][0]
    assert question["hint"] == "nghĩ đi"
    assert question["options"][1] == {"text": "Đúng", "correct": True, "why": "lý do đúng"}
    assert lesson["practice"]["exercises"][0] == {
        "title": "Tên",
        "task": "Làm gì đó.",
        "tables": ["customers", "orders"],
        "reference": "SELECT name FROM customers",
        "ordered": True,
    }


def test_a_draft_keeps_a_figures_query_and_values_from_its_lesson_file():
    old = {"learn": {"blocks": [{"figure": "basic-99-1", "query": "SELECT 1", "shows": [["1"]]}]}}
    figure = lesson_md.convert(DRAFT, old)["learn"]["blocks"][3]
    assert figure["query"] == "SELECT 1" and figure["shows"] == [["1"]]


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (("- [x] Đúng", "- [ ] Đúng"), "exactly one [x]"),
        (("  Vì: lý do sai\n", ""), "needs a Why"),
        (("Nội dung: hai hộp,\n  nối bằng một mũi tên.\n", ""), "says nothing of what it shows"),
        (("# Bài: basic-99", "# basic-99"), "no '# Lesson"),
    ],
)
def test_a_draft_off_the_template_says_where(change, problem):
    with pytest.raises(lesson_md.DraftError, match=re.escape(problem)):
        lesson_md.convert(DRAFT.replace(*change))


def test_a_check_counts_the_draft_and_notes_what_to_look_at_again():
    lesson = lesson_md.convert(
        DRAFT.replace("### Mục một\n", "").replace(
            "## Practice",
            "### Câu 2: B?\n- [ ] a\n  Vì: x\n- [x] b\n  Vì: y\n"
            "### Câu 3: C?\n- [ ] a\n  Vì: x\n- [x] b\n  Vì: y\n\n## Practice",
        )
    )
    text = "\n".join(lesson_md.summary(lesson))
    assert "0 sections, 1 paragraphs, 1 SQL examples, 1 figures" in text
    assert "Quiz: 3 questions" in text
    assert "does not start with a ### section title" in text
    assert "the correct answer is option 2 in 3 of 3 questions" in text


def test_a_check_notes_prose_that_looks_like_sql_and_a_quote_is_a_note():
    draft = DRAFT.replace(
        "```sql\nSELECT 1\n```\n> Chú thích.", "Một đoạn.\n\n> Chú thích.\n\nFROM là gì?"
    )
    lesson = lesson_md.convert(draft)
    text = "\n".join(lesson_md.summary(lesson))
    assert "SQL outside a ```sql fence" in text
    # A ">" paragraph after no SQL example is an aside of its own (2026-11-04).
    assert {"note": "Chú thích."} in lesson["learn"]["blocks"]


def test_a_figure_in_the_authors_own_labels_is_read():
    draft = """# Bài: basic-99
## Learn
[Vẽ]
Tên: hai-cot
Bố cục: Hai cột.
Cột trái: một bảng,
  tô màu cảnh báo.
Chú thích dưới hình: "Một câu."
"""
    figure = lesson_md.convert(draft)["learn"]["blocks"][0]
    assert figure == {
        "figure": "hai-cot",
        "alt": "Hai cột. Cột trái: một bảng, tô màu cảnh báo.",
        "caption": "Một câu.",
    }
    # The text alternative written when it was drawn is kept.
    old = {"learn": {"blocks": [{"figure": "hai-cot", "alt": "Hai cột: trái sửa thẳng."}]}}
    assert lesson_md.convert(draft, old)["learn"]["blocks"][0]["alt"] == "Hai cột: trái sửa thẳng."


def test_sql_written_without_a_fence_is_still_an_example():
    draft = """# Bài: basic-99
## Learn
Hỏi đơn 7:

SELECT order_id, status
FROM orders
WHERE order_id = 7

> Câu này hỏi đơn 7.

SELECT là mệnh đề đầu tiên ta học.

## Quiz
### Câu 1: Câu này làm gì?

SELECT name
FROM customers

- [x] Đọc
  Vì: chỉ đọc
- [ ] Sửa
  Vì: không sửa
"""
    lesson = lesson_md.convert(draft)
    blocks = lesson["learn"]["blocks"]
    assert blocks[1] == {
        "sql": "SELECT order_id, status\nFROM orders\nWHERE order_id = 7",
        "caption": "Câu này hỏi đơn 7.",
    }
    # Prose that merely starts with a keyword stays prose.
    assert blocks[2] == {"text": "SELECT là mệnh đề đầu tiên ta học."}
    assert lesson["quiz"]["questions"][0]["sql"] == "SELECT name\nFROM customers"


# The author's own format (2026-11-04): plain Markdown, no labels.
PLAIN = """# Database là gì?
*5 phút đọc*

Mở đầu, trước mục đầu tiên.

![Ba chặng: sổ, file, nhiều file](images/basic-99/fig-01-tu-so.svg)

*Hình 1. Dữ liệu tăng dần.*

## Database

Đây là một file ghi chú:

Thứ 2: gọi nhà cung cấp
Thứ 3 - kiểm kho (gấp!)

Một bảng:

| ngay | noi_dung |
|---|---|
| 2025-12-01 | Gọi **May Việt** |

> **Bạn có biết?** Dữ liệu lưu dạng nhị phân.
>
> Đoạn thứ hai.

## Kết luận

- một;
- hai.

## Quiz

### Câu 1
Câu hỏi có **chữ đậm**?

- A. Sai
- B. Đúng

**Đáp án: B.** Vì cấu trúc.
Dòng tiếp.

## Thực hành

### Bài 1. Câu lệnh đầu tiên
Chạy câu lệnh sau:

SELECT * FROM departments;

Bảng có bao nhiêu **cột**?

**Lời giải**

SELECT * FROM departments;

**Kết quả:**

| department_id | department_name |
|---|---|
| 1 | Ban Giám đốc |

Bảng có **2 cột**.

### Bài 2. Tự viết
Xem bảng `suppliers`.

Gợi ý: ô trống là `NULL`.

**Lời giải**

SELECT * FROM suppliers;
"""


def test_a_draft_in_the_authors_own_format_becomes_a_lesson():
    lesson = lesson_md.convert(PLAIN, unit="basic-99")
    assert lesson["unit"] == "basic-99"
    assert lesson["learn"]["blocks"] == [
        {"text": "Mở đầu, trước mục đầu tiên."},
        {
            "figure": "basic-99/fig-01-tu-so",
            "alt": "Ba chặng: sổ, file, nhiều file",
            "caption": "Hình 1. Dữ liệu tăng dần.",
        },
        {"heading": "Database"},
        {"text": "Đây là một file ghi chú:"},
        {"plain": "Thứ 2: gọi nhà cung cấp\nThứ 3 - kiểm kho (gấp!)"},
        {"text": "Một bảng:"},
        {"table": [["ngay", "noi_dung"], ["2025-12-01", "Gọi **May Việt**"]]},
        {"note": "**Bạn có biết?** Dữ liệu lưu dạng nhị phân.\n\nĐoạn thứ hai."},
        {"heading": "Kết luận"},
        {"text": "- một;\n- hai."},
    ]
    assert lesson["quiz"]["questions"] == [
        {
            "question": "Câu hỏi có **chữ đậm**?",
            "options": [
                {"text": "Sai", "why": "Vì cấu trúc. Dòng tiếp."},
                {"text": "Đúng", "correct": True, "why": "Vì cấu trúc. Dòng tiếp."},
            ],
        }
    ]
    assert lesson["minutes"] == 5
    assert lesson["practice"]["exercises"] == [
        {
            "title": "Câu lệnh đầu tiên",
            "task": [
                {"text": "Chạy câu lệnh sau:"},
                {"sql": "SELECT * FROM departments;"},
                {"text": "Bảng có bao nhiêu **cột**?"},
            ],
            "tables": ["departments"],
            "reference": "SELECT * FROM departments",
            # No column is named in the task, so any names will do (2026-11-05).
            "names": [],
            # Kept for the checks, not shown: the learner sees DuckDB's own result.
            "result": {"table": [["department_id", "department_name"], ["1", "Ban Giám đốc"]]},
            # The whole result it wants, shown to check against (spec 048).
            "preview": {
                "columns": ["department_id", "department_name", "location"],
                "rows": [
                    ["1", "Management", "New York"],
                    ["2", "Sales", "New York"],
                    ["3", "Engineering", "San Francisco"],
                    ["4", "Legal", "New York"],
                ],
                "total": 4,
            },
            "after": [{"text": "Bảng có **2 cột**."}],
        },
        {
            "title": "Tự viết",
            "task": [{"text": "Xem bảng `suppliers`."}],
            "tables": ["suppliers"],
            "reference": "SELECT * FROM suppliers",
            "names": [],
            "hint": "ô trống là `NULL`.",
            "preview": {
                "columns": ["supplier_id", "supplier_name", "contact_name", "phone", "city"],
                "rows": [
                    ["1", "Northwind Apparel", "Emma Stone", "555-0201", "New York"],
                    ["2", "Bolt Electronics", "Jack Miller", "555-0202", "San Francisco"],
                    ["3", "Pixel Parts", "Liam Davis", "NULL", "Austin"],
                    ["4", "Linen & Co.", "NULL", "555-0204", "Boston"],
                ],
                "total": 4,
            },
        },
    ]


def test_a_draft_names_its_unit_by_its_file_when_it_has_no_lesson_line():
    with pytest.raises(lesson_md.DraftError, match="no '# Lesson"):
        lesson_md.convert(PLAIN)
    assert lesson_md.convert(DRAFT, unit="basic-01")["unit"] == "basic-99"


CHAPTER = """# Quiz: SELECT & WHERE

Ôn lại cả chương.

## Ôn lại quiz của từng bài

### B04 · SELECT: lấy cột và dòng

#### Câu 1

Bảng `products` có 20 dòng. Kết quả có mấy dòng?

```sql
SELECT product_name FROM products;
```

- A. 20
- B. 2

**Đáp án: A.** Mỗi sản phẩm một dòng.

## Câu hỏi tổng hợp

#### Câu 2

Câu nào lọc dòng?

- A. SELECT
- B. WHERE

**Đáp án: B.** WHERE lọc dòng.
"""


def test_a_chapter_quiz_keeps_its_opening_and_says_where_each_question_comes_from():
    quiz = lesson_md.convert(CHAPTER, unit="basic-11")["quiz"]
    assert quiz["intro"] == [{"text": "Ôn lại cả chương."}]
    first, second = quiz["questions"]
    assert first["from"] == "B04 · SELECT: lấy cột và dòng"
    assert first["question"] == "Bảng `products` có 20 dòng. Kết quả có mấy dòng?"
    assert first["sql"] == "SELECT product_name FROM products;"
    assert second["from"] == "Câu hỏi tổng hợp"


WORKED = """# Thực hành: Thiết kế dữ liệu

Mở đầu.

## Bài 1. Bảng chi nhánh

Tạo bảng `chi_nhanh`.

**Lời giải**

```sql
CREATE TABLE chi_nhanh (ma_cn INTEGER PRIMARY KEY);
```

✓ Lệnh chạy thành công.

```sql
SELECT * FROM chi_nhanh;
```

**Kết quả:**

| ma_cn |
|---|
| 1 |

## Bài 2. Đếm khách

Đếm khách hàng.

**Lời giải**

```sql
SELECT COUNT(*) AS so_khach FROM customers;
```
"""


def test_an_exercise_that_is_not_a_select_is_a_worked_example_read_not_checked():
    practice = lesson_md.convert(WORKED, unit="advanced-02")["practice"]
    assert practice["intro"] == [{"text": "Mở đầu."}]
    worked, checked = practice["exercises"]
    assert worked["worked"] is True and "reference" not in worked
    create, done, select, label, table = worked["solution"]
    assert create["run"] is False and done == {"text": "✓ Lệnh chạy thành công."}
    # It reads a table the exercise made: shown, never run.
    assert select["run"] is False and table["result"] is True
    # Making a table of its own leaves the course data as it was: a later query on it runs.
    assert checked["reference"] == "SELECT COUNT(*) AS so_khach FROM customers"
    after = lesson_md.convert(
        WORKED.replace(
            "CREATE TABLE chi_nhanh (ma_cn INTEGER PRIMARY KEY)",
            "DELETE FROM customers WHERE customer_id = 1",
        ),
        unit="advanced-02",
    )
    # Once the unit has changed the course data, later queries are shown, not run.
    assert after["practice"]["exercises"][1]["worked"] is True


def test_a_query_shown_failing_on_purpose_is_marked():
    draft = """# WHERE

## Lỗi thường gặp

```sql
SELECT fullname FROM employees;
```

**Lỗi**

```text
Binder Error: Referenced column "fullname" not found
```
"""
    sql, label, error = lesson_md.convert(draft, unit="basic-04")["learn"]["blocks"][1:]
    assert sql == {"sql": "SELECT fullname FROM employees;", "fails": True}
    assert label == {"text": "**Lỗi**"} and "plain" in error


def test_a_draft_file_is_named_by_its_unit_code():
    assert lesson_md.unit_of(Path("B07-and-or-not.md")) == "basic-07"
    assert lesson_md.unit_of(Path("I12-x.md")) == "intermediate-12"
    assert lesson_md.unit_of(Path("A41-rollup.md")) == "advanced-41"
    assert lesson_md.unit_of(Path("notes.md")) is None


def test_only_a_select_on_the_course_data_runs():
    assert lesson_md.runs("SELECT full_name FROM customers")
    assert not lesson_md.runs("FROM customers")  # a fragment of an explanation
    assert not lesson_md.runs("UPDATE products SET price = 1")
    assert not lesson_md.runs("SELECT * FROM query('SELECT 1')")
    assert not lesson_md.runs("SELECT * FROM chi_nhanh")
    assert not lesson_md.runs("SELECT city, COUNT(*) FROM customers GROUP BY ROLLUP (city)")


def test_a_check_notes_a_skipped_reading_time_and_a_figure_not_drawn():
    text = "\n".join(lesson_md.summary(lesson_md.convert(PLAIN, unit="basic-99")))
    assert "figure basic-99/fig-01-tu-so is not drawn yet" in text


def test_a_task_that_names_a_column_or_an_order_has_it_checked():
    draft = """# Thực hành: Đếm

## Bài 1. Số đơn

Cửa hàng có bao nhiêu đơn hàng? Đặt tên cột kết quả là `so_don`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_don, MAX(order_id) AS lon_nhat FROM orders ORDER BY 1;
```

## Bài 2. Thành phố

Liệt kê các thành phố có khách hàng, sắp tăng dần.

**Lời giải**

```sql
SELECT DISTINCT city FROM customers ORDER BY city;
```
"""
    first, second = lesson_md.convert(draft, unit="basic-32")["practice"]["exercises"]
    assert first["names"] == ["so_don"] and "ordered" not in first
    assert second["ordered"] is True


def test_an_exercise_shows_the_first_rows_of_the_result_it_wants():
    """The expected result's columns and first rows, from DuckDB on the course data (spec
    048): the learner sees what is wanted without guessing the columns or their order."""
    draft = """# Thực hành: Đọc bảng

## Bài 1. Sản phẩm đắt

Liệt kê tên và giá các sản phẩm từ 500 đô la trở lên, đắt nhất trước.

**Lời giải**

```sql
SELECT product_name, price FROM products WHERE price >= 500 ORDER BY price DESC;
```
"""
    (exercise,) = lesson_md.convert(draft, unit="basic-12")["practice"]["exercises"]
    assert exercise["preview"] == {
        "columns": ["product_name", "price"],
        "rows": [["Nova Phone", "599"]],
        "total": 1,
    }


def test_a_preview_keeps_the_tables_order_when_the_query_reads_one_table_in_place():
    """A plain read shows rows as the table holds them; a result with no fixed order (a
    set operation) is sorted, so the preview never changes between runs."""
    plain = lesson_md.preview("SELECT product_name FROM products WHERE price < 40")
    assert plain["rows"] == [["Basic T-Shirt"], ["Linen Shirt"], ["Phone Case"], ["USB-C Cable"]]
    # The whole result is shown, never cut.
    whole = lesson_md.preview("SELECT * FROM orders")
    assert (len(whole["rows"]), whole["total"]) == (10, 10)
    sets = lesson_md.preview("SELECT city FROM customers EXCEPT SELECT location FROM departments")
    assert sets["rows"] == sorted(sets["rows"])


def test_a_unit_not_yet_rewritten_on_the_new_data_is_marked():
    assert "basic-06" in lesson_md.rewritten()
    old = lesson_md.convert("# Database là gì?\n\n## Database\n\nChữ.\n", unit="basic-49")
    assert old["legacy"] is True


def test_a_rewritten_unit_has_no_exercise_to_only_read():
    """Every exercise of a rewritten unit is a query DuckDB checks (review of spec 048)."""
    draft = """# Thực hành: Đọc bảng

## Bài 1. Xem cấu trúc

Xem kiểu dữ liệu các cột của bảng `products`.

**Lời giải**

```sql
DESCRIBE products;
```
"""
    with pytest.raises(lesson_md.DraftError, match="no SELECT to check"):
        lesson_md.convert(draft, unit="basic-12")
