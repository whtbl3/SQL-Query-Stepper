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


def _queries(unit: dict) -> list[str]:
    found = [b["sql"] for b in unit.get("learn", {}).get("blocks", []) if "sql" in b]
    found += [b["query"] for b in _figures(unit) if b.get("query")]
    found += [q["sql"] for q in _questions(unit) if q.get("sql")]
    for exercise in _exercises(unit):
        found.append(exercise["reference"])
        if exercise.get("starter"):
            found.append(exercise["starter"])
    return found


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    test_client = signed_in(TestClient(app_module.app))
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
    unit = json.loads(path.read_text())
    assert unit["unit"] == path.stem
    assert set(unit) <= {"unit", "draft", "learn", "quiz", "practice"}
    for question in _questions(unit):
        assert sum(1 for o in question["options"] if o.get("correct")) == 1
        assert all(o["why"] for o in question["options"])
    kinds = ({"text"}, {"sql"}, {"sql", "caption"}, {"heading"}, {"note"}, {"table"}, {"plain"})
    for block in unit.get("learn", {}).get("blocks", []):
        assert "figure" in block or set(block) in kinds, block
    names = {t["name"] for t in SAMPLES["tables"]}
    for exercise in _exercises(unit):
        assert exercise["title"] and exercise["task"]
        assert set(exercise["tables"]) <= names


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_lesson_query_steps_through(client, path: Path):
    for sql in _queries(json.loads(path.read_text())):
        result = client.post("/api/steps", json={"sql": sql})
        assert result.status_code == 200, (sql, result.json())


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_reference_is_its_own_answer(client, path: Path):
    for exercise in _exercises(json.loads(path.read_text())):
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
from sqlstepper import lesson_md  # noqa: E402

DRAFTS = sorted(lesson_md.DRAFTS.glob("*.md"))


@pytest.mark.parametrize("draft", DRAFTS, ids=lambda p: p.stem)
def test_every_result_a_draft_states_is_duckdbs(client, draft: Path):
    for sql, (header, *rows) in lesson_md.stated_results(draft.read_text()):
        last = client.post("/api/steps", json={"sql": sql}).json()["steps"][-1]
        assert [c["name"] if isinstance(c, dict) else c for c in last["columns"]] == header, sql
        result = Counter(tuple(cell_text(v) for v in row) for row in last["rows"])
        assert Counter(tuple(row) for row in rows) == result, sql


@pytest.mark.parametrize("draft", DRAFTS, ids=lambda p: p.stem)
def test_every_draft_matches_its_lesson_file(draft: Path):
    lesson = lesson_md.target(draft.stem)
    assert lesson.exists(), f"run: uv run python -m sqlstepper.lesson_md {draft.stem}"
    existing = json.loads(lesson.read_text())
    assert lesson_md.convert(draft.read_text(), existing, unit=draft.stem) == existing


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
    assert lesson["practice"]["exercises"] == [
        {
            "title": "Câu lệnh đầu tiên",
            "task": (
                "Chạy câu lệnh sau:\n\n```sql\nSELECT * FROM departments;\n```\n\n"
                "Bảng có bao nhiêu **cột**?"
            ),
            "tables": ["departments"],
            "reference": "SELECT * FROM departments",
            "explain": "Bảng có **2 cột**.",
        },
        {
            "title": "Tự viết",
            "task": "Xem bảng `suppliers`.",
            "tables": ["suppliers"],
            "reference": "SELECT * FROM suppliers",
            "hint": "ô trống là `NULL`.",
        },
    ]


def test_a_draft_names_its_unit_by_its_file_when_it_has_no_lesson_line():
    with pytest.raises(lesson_md.DraftError, match="no '# Lesson"):
        lesson_md.convert(PLAIN)
    assert lesson_md.convert(DRAFT, unit="basic-01")["unit"] == "basic-99"


def test_the_results_a_draft_states_are_read_with_their_query():
    assert lesson_md.stated_results(PLAIN) == [
        ("SELECT * FROM departments", [["department_id", "department_name"], ["1", "Ban Giám đốc"]])
    ]


def test_a_check_notes_a_skipped_reading_time_and_a_figure_not_drawn():
    text = "\n".join(lesson_md.summary(lesson_md.convert(PLAIN, unit="basic-99")))
    assert "figure basic-99/fig-01-tu-so is not drawn yet" in text
