"""Lesson drafts to lesson files (spec 044): an authoring tool, not part of the server.

The author writes `docs/lessons/<unit>.md` from `docs/lesson-template.md`; this turns it into
`frontend/src/learn/lessons/<unit>.json`. Labels may be English or Vietnamese.
What a draft cannot say (a data figure's `query` and `shows`, filled in when it is drawn)
is kept from the lesson file already there.

    uv run python -m sqlstepper.lesson_md basic-01            # write the lesson file
    uv run python -m sqlstepper.lesson_md --check [basic-01]  # read only (make lesson-check)
    uv run python -m sqlstepper.lesson_md --watch             # rebuild on save (make lesson-watch)
"""

import contextlib
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRAFTS = ROOT / "docs" / "lessons"
LEARN = ROOT / "frontend" / "src" / "learn"

# Each field, by every label the template allows.
LABELS = {
    "kind": ("kind", "loại"),
    "shows": ("shows", "content", "nội dung"),
    "data": ("data", "dữ liệu"),
    "stress": ("stress", "nhấn mạnh"),
    "message": ("message", "caption", "thông điệp", "chú thích", "chú thích dưới hình"),
    "sketch": ("sketch", "phác thảo"),
    "name": ("name", "tên"),
    "why": ("why", "vì"),
    "hint": ("hint", "gợi ý"),
    "task": ("task", "đề"),
    "tables": ("tables", "bảng"),
    "starter": ("starter", "code gợi ý sẵn"),
    "reference": ("reference", "đáp án mẫu"),
    "ordered": ("ordered", "thứ tự dòng quan trọng"),
}
_FIELD = re.compile(r"^([^:`]{2,40}):\s*(.*)$")
_FENCE = re.compile(r"^```(\w*)\s*$")
_LESSON = re.compile(r"^#\s+(?:lesson|bài)\s*:\s*(\S+)", re.I)
_QUESTION = re.compile(r"^###\s+(?:question|câu)\s*\d*\s*(?::\s*(.+)|\.?\s*)$", re.I)
_EXERCISE = re.compile(r"^###\s+(?:exercise|bài)\s*\d*\s*[:.]\s*(.+)$", re.I)
_OPTION = re.compile(r"^-\s+\[( |x|X)\]\s+(.+)$")
# The author's own format (2026-11-04): "- A. text" options, "**Đáp án: B.** why".
_LETTER = re.compile(r"^-\s+([A-H])[.)]\s+(.+)$")
_ANSWER = re.compile(r"^\*\*(?:đáp án|answer)\s*:\s*([A-H])\.?\*\*\s*(.*)$", re.I)
_SOLUTION = re.compile(r"^\*\*(?:lời giải|solution)\*\*:?$", re.I)
_RESULT = re.compile(r"^\*\*(?:kết quả|result)\s*:?\*\*:?$", re.I)
_IMAGE = re.compile(r"^!\[(.*)\]\(([^)]+)\)$")
_ITALIC = re.compile(r"^\*([^*].*[^*]|[^*])\*$")
_READING_TIME = re.compile(r"^\*\d+\s*(phút|min)[^*]*\*$", re.I)
# A "## " title that starts a step; any other "## " inside Learn is a section of it.
_PARTS = {
    "learn": "learn",
    "học": "learn",
    "bài học": "learn",
    "quiz": "quiz",
    "câu hỏi": "quiz",
    "trắc nghiệm": "quiz",
    "kiểm tra": "quiz",
    "practice": "practice",
    "thực hành": "practice",
    "luyện tập": "practice",
    "bài tập": "practice",
}
_FIGURE = re.compile(r"^\[(figure|vẽ|hình)\]$", re.I)
_LABEL = re.compile(r"^([^:`]{2,40}):\s*(.*)$")
# A line of SQL written without a ``` fence: every line of the block starts with a clause.
_SQL_LINE = re.compile(
    r"^\s*(SELECT|FROM|WHERE|GROUP BY|HAVING|ORDER BY|LIMIT|OFFSET|QUALIFY|WINDOW|WITH|"
    r"(LEFT |RIGHT |FULL |INNER |CROSS )?(OUTER )?JOIN|ON|AND|OR|UNION|INTERSECT|EXCEPT)\b"
)


def _is_sql(lines: list[str]) -> bool:
    """Lines that are a query someone forgot to fence: it starts with SELECT or WITH."""
    lines = [x for x in lines if x.strip()]
    # Prose that starts with a keyword has Vietnamese letters, or ends a sentence.
    bare = re.sub(r"'[^']*'", "", " ".join(lines))
    if re.search(r"[À-ỹ]", bare) or bare.rstrip().endswith((".", ":", "?")):
        return False
    return (
        bool(lines)
        and re.match(r"^\s*(SELECT|WITH)\b", lines[0]) is not None
        and all(_SQL_LINE.match(x) or x.startswith(("  ", "\t", ")")) for x in lines)
    )


def _unquote(text: str) -> str:
    return re.sub(r'^["“](.*)["”]$', r"\1", text.strip())


class DraftError(ValueError):
    """A draft that does not follow the template; the message says where."""


def _field(line: str) -> tuple[str, str] | None:
    found = _FIELD.match(line)
    if not found:
        return None
    label = found.group(1).strip().lower()
    for key, names in LABELS.items():
        if label in names:
            return key, found.group(2).strip()
    return None


def _optional(value: str) -> str:
    """`(optional)` notes and HTML comments are the template's, not the author's."""
    value = re.sub(r"<!--.*?-->", "", value).strip()
    return "" if re.fullmatch(r"\((optional|tùy chọn)[^)]*\)", value, re.I) else value


def _clean(text: str) -> list[str]:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return [line.rstrip() for line in text.splitlines()]


def _part(line: str) -> str | None:
    heading = re.match(r"^##\s+(.+?)\s*$", line)
    return _PARTS.get(heading.group(1).lower()) if heading else None


def _sections(lines: list[str]) -> dict[str, list[str]]:
    """The draft's Learn, Quiz and Practice lines. Without a `## Learn` line (the author's
    own format), what comes before the first step is Learn, its `## ` titles its sections,
    and the page title and reading time are left out."""
    out: dict[str, list[str]] = {}
    labelled = any(_part(line) == "learn" for line in lines)
    current = None if labelled else "learn"
    if current:
        out[current] = []
    for line in lines:
        part = _part(line)
        if part:
            current = part
            out[current] = []
        elif (
            current == "learn"
            and not labelled
            and (line.startswith("# ") or _READING_TIME.match(line.strip()))
        ):
            continue
        elif current == "learn" and not labelled and re.match(r"^##\s", line):
            out[current].append("#" + line)
        elif current:
            out[current].append(line)
    return out


def _fence(lines: list[str], i: int) -> tuple[str, int]:
    """The code of the fence opening at line i, and the line after it."""
    body = []
    i += 1
    while i < len(lines) and not _FENCE.match(lines[i]):
        body.append(lines[i])
        i += 1
    if i == len(lines):
        raise DraftError("a ``` fence is never closed")
    return "\n".join(body).strip(), i + 1


def _learn(lines: list[str], unit: str) -> list[dict]:
    blocks: list[dict] = []
    paragraph: list[str] = []
    figures = 0

    def flush():
        if not paragraph:
            return
        if _is_sql(paragraph):
            # SQL written without a fence is still an example.
            blocks.append({"sql": _statement("\n".join(x.rstrip() for x in paragraph))})
        elif paragraph[0].startswith(">") and blocks and "sql" in blocks[-1]:
            if "caption" not in blocks[-1]:
                blocks[-1]["caption"] = " ".join(x.lstrip("> ").strip() for x in paragraph)
        elif all(x.startswith(">") for x in paragraph):
            blocks.append({"note": _note(paragraph)})
        elif _is_table(paragraph):
            blocks.append({"table": _table(paragraph)})
        elif _is_plain(paragraph, blocks):
            blocks.append({"plain": "\n".join(x.strip() for x in paragraph)})
        else:
            blocks.append({"text": "\n".join(x.strip() for x in paragraph)})
        paragraph.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush()
            i += 1
        elif line.startswith("### "):
            # A section of the Learn step, listed in its contents.
            flush()
            blocks.append({"heading": line[4:].strip()})
            i += 1
        elif _FENCE.match(line):
            flush()
            sql, i = _fence(lines, i)
            block: dict = {"sql": sql}
            while i < len(lines) and not lines[i].strip():
                i += 1
            if i < len(lines) and lines[i].startswith(">"):
                block["caption"] = lines[i].lstrip("> ").strip()
                i += 1
            blocks.append(block)
        elif _IMAGE.match(line.strip()):
            # A picture the author names by its file: images/<unit>/<name>.svg.
            flush()
            figures += 1
            found = _IMAGE.match(line.strip())
            assert found
            alt, path = found.group(1).strip(), found.group(2).strip()
            name = re.sub(r"^(\./)?images/|\.svg$", "", path)
            if not alt:
                raise DraftError(f"figure {figures} ({path}) says nothing of what it shows")
            figure = {"figure": name, "alt": alt}
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            caption = _ITALIC.match(lines[i].strip()) if i < len(lines) else None
            if caption:
                figure["caption"] = caption.group(1).strip()
                i += 1
            blocks.append(figure)
        elif _FIGURE.match(line.strip()):
            flush()
            figures += 1
            fields: dict[str, str] = {}
            # Labels of the author's own (Bố cục, Cột trái, Nhánh Có…) describe the
            # picture too; they are kept in order.
            extra: list[tuple[str, str]] = []
            last = None
            i += 1
            while i < len(lines) and lines[i].strip():
                line = lines[i].strip()
                found = _field(line)
                own = None if found else _LABEL.match(line)
                if found:
                    last = found[0]
                    fields[last] = _optional(found[1])
                elif own:
                    extra.append((own.group(1).strip(), own.group(2).strip()))
                    last = None
                elif extra and last is None:
                    extra[-1] = (extra[-1][0], f"{extra[-1][1]} {line}")
                elif last:
                    fields[last] = f"{fields[last]} {line}".strip()
                i += 1
            # Read aloud in the figure's place: what it shows, or the author's own lines.
            described = [
                value if label.lower() in ("bố cục", "layout") else f"{label}: {value}"
                for label, value in extra
            ]
            alt = fields.get("shows") or " ".join(described)
            if not alt:
                raise DraftError(f"figure {figures} says nothing of what it shows")
            figure = {"figure": fields.get("name") or f"{unit}-{figures}", "alt": alt}
            if not fields.get("shows"):
                figure["described"] = True
            if fields.get("message"):
                figure["caption"] = _unquote(fields["message"])
            blocks.append(figure)
        else:
            paragraph.append(line)
            i += 1
    flush()
    return blocks


def _statement(sql: str) -> str:
    """A query as the Stepper takes it: one statement, without its closing semicolon."""
    return sql.strip().rstrip(";").rstrip()


def _note(lines: list[str]) -> str:
    """A `>` aside; a `>` line alone splits its paragraphs."""
    text = "\n".join(re.sub(r"^>\s?", "", x).strip() for x in lines)
    return re.sub(r"\n{2,}", "\n\n", text).strip()


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _is_table(lines: list[str]) -> bool:
    return (
        len(lines) >= 2
        and all(x.strip().startswith("|") for x in lines)
        and re.fullmatch(r"\|?[\s:|-]+\|?", lines[1].strip()) is not None
    )


def _table(lines: list[str]) -> list[list[str]]:
    """A Markdown table: its header row, then its rows, cells as written."""
    return [_cells(lines[0]), *(_cells(x) for x in lines[2:])]


def _is_plain(lines: list[str], blocks: list[dict]) -> bool:
    """Short lines shown as they are, such as a file's contents: lines that are not
    sentences, after a paragraph that introduces them with a colon."""
    previous = blocks[-1].get("text", "") if blocks else ""
    return (
        len(lines) >= 2
        and previous.rstrip().endswith(":")
        and not any(x.lstrip().startswith("- ") for x in lines)
        and not any(x.rstrip().endswith((".", "?", "!", ":")) for x in lines)
    )


def _tables_of(sql: str) -> list[str]:
    """The tables a query reads, in order, its own CTEs left out."""
    import sqlglot
    from sqlglot import exp

    tree = sqlglot.parse_one(sql, dialect="duckdb")
    ctes = {c.alias_or_name for c in tree.find_all(exp.CTE)}
    names: list[str] = []
    for table in tree.find_all(exp.Table):
        if table.name and table.name not in ctes and table.name not in names:
            names.append(table.name)
    return names


def _paragraphs(lines: list[str]) -> list[list[str]]:
    out: list[list[str]] = [[]]
    for line in lines:
        if line.strip():
            out[-1].append(line.strip())
        elif out[-1]:
            out.append([])
    return [p for p in out if p]


def _items(lines: list[str], heading: re.Pattern) -> list[tuple[str, list[str]]]:
    items: list[tuple[str, list[str]]] = []
    for line in lines:
        found = heading.match(line)
        if found:
            items.append(((found.group(1) or "").strip(), []))
        elif items:
            items[-1][1].append(line)
    return items


def _lettered(text: str, body: list[str]) -> dict:
    """A question in the author's own format: the question on the lines under its title,
    "- A." options, and one "**Đáp án: X.**" explanation for all of them."""
    question: dict = {}
    words: list[str] = []
    options: list[str] = []
    answer = None
    why: list[str] = []
    for line in (x.strip() for x in body):
        option = _LETTER.match(line)
        found = _ANSWER.match(line)
        if found:
            answer = "ABCDEFGH".index(found.group(1).upper())
            why = [found.group(2).strip()]
        elif answer is not None:
            if line:
                why.append(line)
        elif option:
            options.append(option.group(2).strip())
        elif line and not options:
            words.append(line)
    if _is_sql(words):
        question["sql"] = "\n".join(words)
        words = []
    title = text or " ".join(words)
    if answer is None or answer >= len(options):
        raise DraftError(f"question {title!r} needs a '**Đáp án: X.**' line naming an option")
    explained = " ".join(w for w in why if w)
    if not explained:
        raise DraftError(f"question {title!r}: the Đáp án line needs a Why")
    return {
        "question": title,
        **question,
        "options": [
            {"text": o, **({"correct": True} if n == answer else {}), "why": explained}
            for n, o in enumerate(options)
        ],
    }


def _quiz(lines: list[str]) -> list[dict]:
    questions = []
    for text, body in _items(lines, _QUESTION):
        if any(_ANSWER.match(x.strip()) for x in body):
            questions.append(_lettered(text, body))
            continue
        question: dict = {"question": text}
        options: list[dict] = []
        before = []
        for line in body:
            if _OPTION.match(line.strip()) or _FENCE.match(line.strip()):
                break
            before.append(line)
        if _is_sql(before):
            question["sql"] = "\n".join(x.rstrip() for x in before if x.strip())
        i = 0
        while i < len(body):
            line = body[i].strip()
            option = _OPTION.match(line)
            field = _field(line)
            if _FENCE.match(line):
                question["sql"], i = _fence(body, i)
                continue
            if option:
                options.append({"text": option.group(2).strip(), "why": ""})
                if option.group(1).lower() == "x":
                    options[-1]["correct"] = True
            elif field and field[0] == "why" and options:
                options[-1]["why"] = field[1]
            elif field and field[0] == "hint" and _optional(field[1]):
                question["hint"] = _optional(field[1])
            i += 1
        if sum(1 for o in options if o.get("correct")) != 1:
            raise DraftError(f"question {text!r} needs exactly one [x]")
        if not all(o["why"] for o in options):
            raise DraftError(f"question {text!r}: every option needs a Why")
        question["options"] = [
            {"text": o["text"], **({"correct": True} if o.get("correct") else {}), "why": o["why"]}
            for o in options
        ]
        questions.append(question)
    return questions


def _solved(title: str, body: list[str]) -> dict:
    """An exercise in the author's own format: the task, then "**Lời giải**" with the query,
    its "**Kết quả:**" table (checked, not kept) and what the result says."""
    split = next((n for n, x in enumerate(body) if _SOLUTION.match(x.strip())), len(body))
    exercise: dict = {"title": title}
    task: list[str] = []
    for paragraph in _paragraphs(body[:split]):
        field = _field(paragraph[0])
        if field and field[0] == "hint" and len(paragraph) == 1:
            exercise["hint"] = field[1]
        elif _is_sql(paragraph):
            # A query the task shows: written as code inside the task.
            # Shown as written (its semicolon too), coloured; only the reference is run.
            task.append("```sql\n" + "\n".join(paragraph) + "\n```")
        else:
            task.append("\n".join(paragraph))
    explain: list[str] = []
    for paragraph in _paragraphs(body[split + 1 :]):
        if "reference" not in exercise and _is_sql(paragraph):
            exercise["reference"] = _statement("\n".join(paragraph))
        elif _RESULT.match(paragraph[0]) or _is_table(paragraph):
            continue  # The stated result is checked by the tests, not kept.
        elif "reference" in exercise:
            explain.append("\n".join(paragraph))
    if not task:
        raise DraftError(f"exercise {title!r} has no task")
    if "reference" not in exercise:
        raise DraftError(f"exercise {title!r} has no query under '**Lời giải**'")
    exercise["task"] = "\n\n".join(task)
    exercise["tables"] = _tables_of(exercise["reference"])
    if explain:
        exercise["explain"] = "\n\n".join(explain)
    order = ["title", "task", "tables", "reference", "hint", "explain"]
    return {k: exercise[k] for k in order if k in exercise}


def stated_results(draft: str) -> list[tuple[str, list[list[str]]]]:
    """Each exercise's query and the result table its draft states under "**Kết quả:**"."""
    out = []
    for _, body in _items(_sections(_clean(draft)).get("practice", []), _EXERCISE):
        split = next((n for n, x in enumerate(body) if _SOLUTION.match(x.strip())), None)
        if split is None:
            continue
        reference = None
        for paragraph in _paragraphs(body[split + 1 :]):
            if reference is None and _is_sql(paragraph):
                reference = _statement("\n".join(paragraph))
            elif reference and _is_table(paragraph):
                out.append((reference, _table(paragraph)))
                break
    return out


def _practice(lines: list[str]) -> list[dict]:
    exercises = []
    for title, body in _items(lines, _EXERCISE):
        if any(_SOLUTION.match(x.strip()) for x in body):
            exercises.append(_solved(title, body))
            continue
        exercise: dict = {"title": title}
        pending = None
        i = 0
        while i < len(body):
            line = body[i].strip()
            if _FENCE.match(line):
                code, i = _fence(body, i)
                if pending in ("starter", "reference"):
                    exercise[pending] = code
                pending = None
                continue
            field = _field(line)
            if field:
                key, value = field
                value = _optional(value)
                if key in ("starter", "reference"):
                    pending = key
                elif key == "tables":
                    exercise["tables"] = [t.strip() for t in value.split(",") if t.strip()]
                elif key == "ordered":
                    exercise["ordered"] = value.lower() in ("yes", "có", "true")
                elif value and key in ("task", "hint"):
                    exercise[key] = value
            i += 1
        if not exercise.get("ordered"):
            exercise.pop("ordered", None)
        for key in ("task", "tables", "reference"):
            if not exercise.get(key):
                raise DraftError(f"exercise {title!r} has no {key}")
        order = ["title", "task", "tables", "starter", "reference", "ordered", "hint"]
        exercises.append({k: exercise[k] for k in order if k in exercise})
    return exercises


def convert(draft: str, existing: dict | None = None, unit: str | None = None) -> dict:
    """A lesson file from a draft; a data figure's query and shows come from `existing`.
    The unit is the draft's `# Lesson:` line, else `unit` (the draft's file name)."""
    lines = _clean(draft)
    unit = next((m.group(1) for m in map(_LESSON.match, lines) if m), None) or unit
    if not unit:
        raise DraftError("no '# Lesson: <unit id>' line")
    parts = _sections(lines)
    out: dict = {"unit": unit}
    learn = _learn(parts.get("learn", []), unit)
    kept = {
        b["figure"]: b for b in (existing or {}).get("learn", {}).get("blocks", []) if "figure" in b
    }
    for block in learn:
        old = kept.get(block.get("figure", ""))
        if old:
            block.update({k: old[k] for k in ("query", "shows") if k in old})
            # Without a Shows line, the text alternative is written when the figure is
            # drawn (from the drawing), and kept.
            if block.pop("described", False) and old.get("alt"):
                block["alt"] = old["alt"]
    for block in learn:
        block.pop("described", None)
    if learn:
        out["learn"] = {"blocks": learn}
    if questions := _quiz(parts.get("quiz", [])):
        out["quiz"] = {"questions": questions}
    if exercises := _practice(parts.get("practice", [])):
        out["practice"] = {"exercises": exercises}
    return out


def target(unit: str) -> Path:
    return LEARN / "lessons" / f"{unit}.json"


def drawing(figure: str) -> Path:
    """A figure's drawing: `images/<unit>/<name>.svg` beside the drafts for a picture the
    draft names by its file, else `figures/<name>.svg` (a `[Vẽ]` block)."""
    if "/" in figure:
        return DRAFTS / "images" / f"{figure}.svg"
    return LEARN / "figures" / f"{figure}.svg"


def summary(lesson: dict) -> list[str]:
    """What a draft holds, and what is worth a second look; for `--check`."""
    blocks = lesson.get("learn", {}).get("blocks", [])
    count = {k: sum(1 for b in blocks if k in b) for k in ("heading", "text", "sql", "figure")}
    questions = lesson.get("quiz", {}).get("questions", [])
    exercises = lesson.get("practice", {}).get("exercises", [])
    lines = [
        f"  Learn: {count['heading']} sections, {count['text']} paragraphs, "
        f"{count['sql']} SQL examples, {count['figure']} figures",
        f"  Quiz: {len(questions)} questions",
        f"  Practice: {len(exercises)} exercises",
    ]
    for b in blocks:
        if "heading" in b:
            lines.append(f"    - {b['heading']}")
    notes = []
    for b in blocks:
        text = b.get("text", "")
        if re.match(r"(?i)^(select|with|from)\b", text):
            notes.append(f"SQL outside a ```sql fence, shown as plain text: {text[:40]!r}")
        if text.startswith(">"):
            notes.append(f"a '>' caption that follows no SQL example: {text[:40]!r}")
    for b in blocks:
        if "figure" in b and not drawing(b["figure"]).exists():
            notes.append(f"figure {b['figure']} is not drawn yet")
    # An opening before the first section is the author's choice; no section at all is not.
    if blocks and not any("heading" in b for b in blocks):
        notes.append("Learn does not start with a ### section title")
    if count["heading"] == 1:
        notes.append("one section only: the contents list needs two or more")
    places = [next(i for i, o in enumerate(q["options"]) if o.get("correct")) for q in questions]
    if len(places) >= 3:
        most = max(set(places), key=places.count)
        if places.count(most) > len(places) / 2:
            notes.append(
                f"the correct answer is option {most + 1} in {places.count(most)} of "
                f"{len(places)} questions: move it around"
            )
    return lines + [f"  note: {n}" for n in notes]


def check(units: list[str]) -> int:
    """Read drafts without writing anything: errors, a summary, and whether the lesson file
    is out of date. Returns the number of drafts with an error."""
    failed = 0
    for unit in units:
        draft = DRAFTS / f"{unit}.md"
        if not draft.exists():
            print(f"{unit}: no draft at {draft.relative_to(ROOT)}")
            failed += 1
            continue
        path = target(unit)
        existing = json.loads(path.read_text()) if path.exists() else None
        try:
            lesson = convert(draft.read_text(), existing, unit)
        except DraftError as e:
            print(f"{unit}: ERROR {e}")
            failed += 1
            continue
        if lesson["unit"] != unit:
            print(f"{unit}: ERROR the draft says '# Lesson: {lesson['unit']}'")
            failed += 1
            continue
        state = "up to date" if lesson == existing else "draft changed: ask Claude to rebuild"
        print(f"{unit}: OK ({state})")
        print("\n".join(summary(lesson)))
    return failed


def main(units: list[str]) -> None:
    for unit in units or sorted(p.stem for p in DRAFTS.glob("*.md")):
        path = target(unit)
        existing = json.loads(path.read_text()) if path.exists() else None
        lesson = convert((DRAFTS / f"{unit}.md").read_text(), existing, unit)
        path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n")
        print(f"{unit} -> {path.relative_to(ROOT)}")


def watch() -> None:
    """Rebuild a lesson each time its draft is saved, until stopped (Ctrl+C). With the UI's
    hot reload running (`make dev-ui`), the page shows the change at once. Figures already
    drawn stay; a new [Vẽ] block shows as "could not be shown" until it is drawn."""
    # The drafts as they are now are not news; a save, or a new draft, is.
    seen = {draft: draft.stat().st_mtime for draft in DRAFTS.glob("*.md")}
    print(f"Watching {DRAFTS.relative_to(ROOT)}/*.md (Ctrl+C to stop)", flush=True)
    while True:
        for draft in sorted(DRAFTS.glob("*.md")):
            stamp = draft.stat().st_mtime
            if seen.get(draft) == stamp:
                continue
            seen[draft] = stamp
            path = target(draft.stem)
            existing = json.loads(path.read_text()) if path.exists() else None
            try:
                lesson = convert(draft.read_text(), existing, draft.stem)
            except DraftError as e:
                print(f"{draft.stem}: ERROR {e} (the lesson is unchanged)", flush=True)
                continue
            if lesson != existing:
                path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n")
                print(f"{draft.stem}: rebuilt", flush=True)
                for line in summary(lesson):
                    if line.startswith("  note:"):
                        print(line, flush=True)
        time.sleep(0.5)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--watch"]:
        with contextlib.suppress(KeyboardInterrupt):
            watch()
        sys.exit(0)
    if args[:1] == ["--check"]:
        names = args[1:] or sorted(p.stem for p in DRAFTS.glob("*.md"))
        sys.exit(1 if check(names) else 0)
    main(args)
