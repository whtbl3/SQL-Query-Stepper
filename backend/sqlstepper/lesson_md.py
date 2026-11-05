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
import logging
import math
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
_QUESTION = re.compile(r"^#{3,4}\s+(?:question|câu)\s*\d*\s*(?::\s*(.+)|\.?\s*)$", re.I)
_EXERCISE = re.compile(r"^#{2,3}\s+(?:exercise|bài|phần|part)\s*\d*\s*[:.]\s*(.+)$", re.I)
# A chapter quiz's group of questions: "### B04 · SELECT…", "## Câu hỏi tổng hợp".
_GROUP = re.compile(r"^#{2,3}\s+(.+?)\s*$")
_NO_ROWS = re.compile(r"^\*\(Không có dòng nào\)\*$")
_MORE = re.compile(r"^\*…\s*(?:và|and)\s*(\d+)\s*(?:dòng|rows?)\s*(?:nữa|more)\*$", re.I)
_MINUTES = re.compile(r"^\*(\d+)\s*(?:phút|min)[^*]*\*$", re.I)
# A draft file named by its unit code: B07-…, I12-…, A41-….
_CODE = re.compile(r"^([BIA])(\d{2})(?:-|$)")
_COURSES = {"B": "basic", "I": "intermediate", "A": "advanced"}
COURSE_DATA = LEARN / "course-data.json"
# sqlglot warns of every statement it cannot read (EXPLAIN…); those are only shown here.
logging.getLogger("sqlglot").setLevel(logging.ERROR)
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
            blocks.append({"sql": "\n".join(x.rstrip() for x in paragraph).strip()})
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
        elif _FENCE.match(line) and _FENCE.match(line).group(1).lower() not in ("", "sql"):
            # A fence of something else (text, python…): shown as it is written.
            flush()
            code, i = _fence(lines, i)
            blocks.append({"plain": code})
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


def _course_tables() -> set[str]:
    if not COURSE_DATA.exists():
        return set()
    return {t["name"] for t in json.loads(COURSE_DATA.read_text())["tables"]}


_KNOWN: set[str] | None = None


def runs(sql: str) -> bool:
    """A query the Stepper can run on the course data: one SELECT (or set operation of
    SELECTs), reading only the course's tables and its own CTEs. Anything else is shown."""
    import sqlglot
    from sqlglot import exp

    global _KNOWN
    if _KNOWN is None:
        _KNOWN = _course_tables()
    try:
        trees = [t for t in sqlglot.parse(_statement(sql), dialect="duckdb") if t is not None]
    except sqlglot.errors.ParseError:
        return False
    if len(trees) != 1 or not isinstance(trees[0], (exp.Select, exp.SetOperation)):
        return False
    # A fragment ("FROM orders o JOIN …") is part of an explanation, not a query to run.
    if not re.match(r"(?is)^\s*(\(\s*)*(select|with)\b", sql):
        return False
    tree = trees[0]
    # Table functions (query('…'), read_csv…) and grouping the Stepper does not step yet.
    if any(not isinstance(t.this, exp.Identifier) for t in tree.find_all(exp.Table)):
        return False
    if any(tree.find_all(exp.Rollup, exp.Cube, exp.GroupingSets)):
        return False
    ctes = {c.alias_or_name for c in tree.find_all(exp.CTE)}
    named = {t.name for t in tree.find_all(exp.Table) if t.name}
    return named <= (_KNOWN | ctes)


# A statement that may change the data: queries after it in a unit see another database.
_CHANGES = re.compile(r"(?is)^\s*(insert|update|delete|drop|alter|truncate|merge|copy)\b")


def changes_course_data(sql: str) -> bool:
    """Whether a statement writes to one of the course's tables (a table the unit creates
    itself does not count). When unsure, it does."""
    import sqlglot
    from sqlglot import exp

    if not any(_CHANGES.match(part) for part in _statement(sql).split(";") if part.strip()):
        return False
    global _KNOWN
    if _KNOWN is None:
        _KNOWN = _course_tables()
    try:
        trees = [t for t in sqlglot.parse(sql, dialect="duckdb") if t is not None]
    except sqlglot.errors.ParseError:
        return True
    for tree in trees:
        if isinstance(tree, exp.Command):
            return True
        if isinstance(tree, (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Alter, exp.Merge)):
            target = tree.this if isinstance(tree.this, exp.Table) else tree.find(exp.Table)
            if target is None or target.name in _KNOWN:
                return True
    return False


# Set while a unit is converted: whether a statement before has changed the data.
_STATE = {"changed": False}


_ERROR = re.compile(r"^\*\*(?:lỗi|error)\*\*:?$", re.I)


def _attach(blocks: list[dict]) -> list[dict]:
    """Ties a stated result to its query: a table after "**Kết quả:**" right after a SQL
    block is that query's result; "*… và N dòng nữa*" after it says how many rows were left
    out; a "**Lỗi**" and an error after a query mark a query meant to fail. A query the
    Stepper cannot run, or that runs after the unit changed the data, is shown only."""
    out: list[dict] = []
    for block in blocks:
        text = block.get("text", "")
        last = out[-1] if out else {}
        before = out[-2] if len(out) > 1 else {}
        if "table" in block and _RESULT.match(last.get("text", "")) and "sql" in before:
            block = {**block, "result": True}
        if "plain" in block and _ERROR.match(last.get("text", "")) and "sql" in before:
            before["fails"] = True
        found = _MORE.match(text.strip()) if text else None
        if found and "table" in last:
            last["more"] = int(found.group(1))
            continue
        if "sql" in block:
            if _STATE["changed"] or not runs(block["sql"]):
                block = {**block, "run": False}
            if changes_course_data(block["sql"]):
                _STATE["changed"] = True
        out.append(block)
    return out


# Words of a task that ask for an order of the rows.
_ORDER_WORDS = (
    r"(?i)(sắp|thứ tự|tăng dần|giảm dần|cao nhất|thấp nhất|nhiều nhất|ít nhất|đầu tiên|"
    r"mới nhất|gần nhất|top|xếp hạng|lần lượt|order by|lớn nhất|nhỏ nhất|đắt nhất|rẻ nhất|"
    r"đứng đầu|ngay dưới|ngay bên dưới|trang \d|offset|limit|sort|order)"
)


def _said(task: list[dict], hint: str) -> str:
    """All the words of a task and its hint, its queries included."""
    parts = [b.get("text") or b.get("sql") or b.get("note") or "" for b in task]
    return " ".join([*parts, hint])


def _output_names(sql: str) -> list[str]:
    import sqlglot

    try:
        tree = sqlglot.parse_one(_statement(sql), dialect="duckdb")
    except sqlglot.errors.ParseError:
        return []
    select = tree if hasattr(tree, "named_selects") else None
    return [n for n in (select.named_selects if select else []) if n and n != "*"]


def _named(name: str, said: str) -> bool:
    """Whether a task names a column: in backticks, or as a word of its own."""
    return (
        f"`{name}`" in said or re.search(rf"(?<![\w`]){re.escape(name)}(?![\w`])", said) is not None
    )


def _orders(sql: str) -> bool:
    """Whether a query sorts its result at the top: then its row order is part of it."""
    import sqlglot

    try:
        tree = sqlglot.parse_one(_statement(sql), dialect="duckdb")
    except sqlglot.errors.ParseError:
        return False
    return tree.args.get("order") is not None


def _blocks(lines: list[str], unit: str = "") -> list[dict]:
    """Blocks of the author's own text: paragraphs, SQL with its results, tables, notes."""
    return _attach(_learn(lines, unit))


SEED = DRAFTS / "du-lieu" / "seed.sql"
REWRITTEN = DRAFTS / "du-lieu" / "da-viet-lai.txt"
_DB: dict = {}


def _course_db():
    """The course data in a DuckDB of its own, built from the author's seed (trusted, offline:
    an authoring tool, never a learner's SQL)."""
    import duckdb

    if "con" not in _DB:
        _DB["con"] = duckdb.connect(":memory:", config={"threads": 1})
        _DB["con"].execute(SEED.read_text())
    return _DB["con"]


def _text(value) -> str:
    if value is None:
        return "NULL"
    # NaN and the infinities have no integer to show (a 0/0 in a query, say).
    if isinstance(value, float) and math.isfinite(value) and value == int(value):
        return str(int(value)) if abs(value) < 1e15 else str(value)
    return str(value)


def _keeps_table_order(sql: str) -> bool:
    """Whether a query only reads one table's rows in place: a SELECT with no join, GROUP BY,
    DISTINCT, window, set operation, subquery or aggregate."""
    import sqlglot
    from sqlglot import exp

    try:
        tree = sqlglot.parse_one(_statement(sql), dialect="duckdb")
    except sqlglot.errors.ParseError:
        return False
    if not isinstance(tree, exp.Select) or tree.args.get("joins") or tree.args.get("group"):
        return False
    if tree.args.get("distinct") or tree.args.get("with"):
        return False
    return (
        not any(
            tree.find(kind) for kind in (exp.Window, exp.AggFunc, exp.Subquery, exp.SetOperation)
        )
        and len(list(tree.find_all(exp.Select))) == 1
    )


def preview(sql: str) -> dict:
    """An exercise's expected result as the learner is shown it: every row, to check against
    (review of spec 048: the course's tables are small, so a result is never cut)."""
    result = _course_db().execute(_statement(sql))
    columns = [d[0] for d in result.description]
    found = [[_text(v) for v in row] for row in result.fetchall()]
    # Without an ORDER BY, a plain read of one table keeps the table's order (one thread);
    # anything else (joins, groups, sets) has no fixed order: shown in a sorted one instead.
    if not _orders(sql) and not _keeps_table_order(sql):

        def natural(row: list[str]) -> list[tuple]:
            out = []
            for v in row:
                try:
                    out.append((0, float(v), ""))
                except ValueError:
                    out.append((1, 0.0, v))
            return out

        found.sort(key=natural)
    return {"columns": columns, "rows": found, "total": len(found)}


def _cell_md(value) -> str:
    """A result cell as a draft writes it: NULL; spaces that matter shown as · in quotes."""
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    text = _text(value)
    if isinstance(value, str) and (text != text.strip() or "  " in text):
        return "'" + text.replace(" ", "·") + "'"
    return text.replace("|", "\\|")


def refresh_results(draft: str) -> str:
    """The draft with every stated result of a query (a table after "**Kết quả:**" right
    after a SQL fence) recomputed by DuckDB on the course data (spec 048), whole: the data
    is small, and a cut result only puzzles (the author, 2026-11-05). An empty result is its
    header and "*(Không có dòng nào)*". Queries that do not run are left as they are."""
    lines = draft.split("\n")
    out: list[str] = []
    i = 0
    last_sql = None
    while i < len(lines):
        line = lines[i]
        if _FENCE.match(line):
            # A whole fence, whatever its language; only SQL is a query to run.
            j = i + 1
            while j < len(lines) and not _FENCE.match(lines[j]):
                j += 1
            is_sql = _FENCE.match(line).group(1).lower() in ("", "sql")
            last_sql = "\n".join(lines[i + 1 : j]) if is_sql else None
            out.extend(lines[i : j + 1])
            i = j + 1
            continue
        if _RESULT.match(line.strip()) and last_sql is not None and runs(last_sql):
            out.append(line)
            i += 1
            while i < len(lines) and not lines[i].strip():
                out.append(lines[i])
                i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                i += 1
            k = i
            while k < len(lines) and not lines[k].strip():
                k += 1
            if k < len(lines) and (
                _MORE.match(lines[k].strip()) or _NO_ROWS.match(lines[k].strip())
            ):
                i = k + 1
            result = _course_db().execute(_statement(last_sql))
            columns = [d[0] for d in result.description]
            rows = result.fetchall()
            out.append("| " + " | ".join(columns) + " |")
            out.append("|" + "---|" * len(columns))
            for row in rows:
                out.append("| " + " | ".join(_cell_md(v) for v in row) + " |")
            if not rows:
                out.extend(["", "*(Không có dòng nào)*"])
            last_sql = None
            continue
        # Words between a query and a table: that table is not the query's result.
        if line.strip() and not line.strip().startswith("|") and not _RESULT.match(line.strip()):
            last_sql = None
        out.append(line)
        i += 1
    return "\n".join(out)


def rewritten() -> set[str]:
    """The units already rewritten on the course's English data (spec 048); the others say
    they are being rewritten, until their turn comes."""
    if not REWRITTEN.exists():
        return set()
    return {
        line.split("#")[0].strip()
        for line in REWRITTEN.read_text().splitlines()
        if line.split("#")[0].strip()
    }


def unit_of(path: Path) -> str | None:
    """The unit a draft is for, by its file name (B07-… is basic-07), or None."""
    found = _CODE.match(path.stem)
    if not found:
        return None
    return f"{_COURSES[found.group(1)]}-{found.group(2)}"


def drafts() -> dict[str, Path]:
    """Every draft by its unit: the course folders' B/I/A files, and any `<unit>.md`."""
    out: dict[str, Path] = {}
    for path in sorted(DRAFTS.glob("[123]-*/**/*.md")):
        unit = unit_of(path)
        if unit:
            out[unit] = path
    for path in sorted(DRAFTS.glob("*.md")):
        out.setdefault(path.stem, path)
    return out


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
    """A question in the author's own format: the question (and any query) under its title,
    "- A." options, then "**Đáp án: X.**" with the why for all of them; what follows the
    why (a result, a note) is shown once the answer is given."""
    first = next((n for n, x in enumerate(body) if _LETTER.match(x.strip())), len(body))
    answer_at = next(n for n, x in enumerate(body) if _ANSWER.match(x.strip()))
    question: dict = {}
    words: list[str] = []
    for block in _blocks(body[:first]):
        if "sql" in block and "sql" not in question:
            question["sql"] = block["sql"]
        elif "text" in block:
            words.append(block["text"].replace("\n", " "))
        elif "table" in block or "plain" in block or "note" in block:
            question.setdefault("blocks", []).append(block)
    options = [
        _LETTER.match(x.strip()).group(2).strip()
        for x in body[first:answer_at]
        if _LETTER.match(x.strip())
    ]
    found = _ANSWER.match(body[answer_at].strip())
    answer = "ABCDEFGH".index(found.group(1).upper())
    rest = body[answer_at + 1 :]
    cut = next((n for n, x in enumerate(rest) if not x.strip()), len(rest))
    why = " ".join([found.group(2).strip(), *(x.strip() for x in rest[:cut])]).strip()
    title = text or " ".join(words)
    if text and words:
        question["text"] = " ".join(words)
    if answer >= len(options):
        raise DraftError(f"question {title!r} needs a '**Đáp án: X.**' line naming an option")
    if not why:
        raise DraftError(f"question {title!r}: the Đáp án line needs a Why")
    after = _blocks(rest[cut:])
    out = {
        "question": title,
        **question,
        "options": [
            {"text": o, **({"correct": True} if n == answer else {}), "why": why}
            for n, o in enumerate(options)
        ],
    }
    if after:
        out["after"] = after
    return out


def _quiz(lines: list[str]) -> list[dict]:
    questions = []
    # A chapter quiz groups its questions under a heading per lesson ("### B04 · …").
    group = None
    items: list[tuple[str | None, str, list[str]]] = []
    for line in lines:
        found = _QUESTION.match(line)
        heading = None if found else _GROUP.match(line)
        if found:
            items.append((group, (found.group(1) or "").strip(), []))
        elif heading:
            title = heading.group(1)
            group = None if re.match(r"(?i)ôn lại", title) else title
        elif items:
            items[-1][2].append(line)
    for source, text, body in items:
        if any(_ANSWER.match(x.strip()) for x in body):
            question = _lettered(text, body)
            if source:
                question = {"from": source, **question}
            questions.append(question)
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
    its "**Kết quả:**" table, and what the result says.

    When the solution starts with a query the Stepper runs, the exercise is checked against
    it, and what follows it is shown once solved (`after`); its stated result is kept for the
    tests (`result`), not shown. Otherwise (CREATE, INSERT, a table made in the exercise) it
    is a worked example, read and never checked."""
    split = next((n for n, x in enumerate(body) if _SOLUTION.match(x.strip())), len(body))
    exercise: dict = {"title": title}
    task: list[dict] = []
    for block in _blocks(body[:split]):
        field = _field(block.get("text", "")) if "\n" not in block.get("text", "x\n") else None
        if field and field[0] == "hint":
            exercise["hint"] = field[1]
        else:
            task.append(block)
    if not task:
        raise DraftError(f"exercise {title!r} has no task")
    solution = _blocks(body[split + 1 :])
    if not solution:
        raise DraftError(f"exercise {title!r} has nothing under '**Lời giải**'")
    first = next((n for n, b in enumerate(solution) if "sql" in b), None)
    lead = solution[first] if first is not None else {"run": False}
    exercise["task"] = task
    if first is not None and lead.get("run", True):
        exercise["reference"] = _statement(lead["sql"])
        exercise["tables"] = _tables_of(exercise["reference"])
        said = _said(task, exercise.get("hint", ""))
        # The row order counts only when the task asks for one (2026-11-05).
        if _orders(exercise["reference"]) and re.search(_ORDER_WORDS, said):
            exercise["ordered"] = True
        # What the learner's result should look like: its columns and first rows (spec 048).
        exercise["preview"] = preview(exercise["reference"])
        # Names count only for the columns the task names; any other may be called anything.
        exercise["names"] = [n for n in _output_names(exercise["reference"]) if _named(n, said)]
        rest = solution[first + 1 :]
        if len(rest) > 1 and rest[1].get("result"):
            stated = rest[1]
            rest = rest[2:]
            exercise["result"] = {k: stated[k] for k in ("table", "more") if k in stated}
        # Words before the query, and all after its result, are shown once it is solved.
        if solution[:first] + rest:
            exercise["after"] = solution[:first] + rest
    else:
        exercise["worked"] = True
        exercise["tables"] = []
        exercise["solution"] = solution
    order = [
        "title",
        "task",
        "tables",
        "reference",
        "ordered",
        "names",
        "hint",
        "worked",
        "solution",
        "result",
        "preview",
        "after",
    ]
    return {k: exercise[k] for k in order if k in exercise}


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


def _kind(lines: list[str]) -> str:
    """The kind of unit a draft in the author's own format is, by its title (spec 045)."""
    title = next((x[2:].strip() for x in lines if x.startswith("# ")), "")
    if re.match(r"(?i)^quiz\b", title):
        return "quiz"
    if re.match(r"(?i)^(thực hành\s*:|bài tổng hợp|dự án cuối)", title):
        return "practice"
    return "lesson"


def _whole(lines: list[str], kind: str) -> dict:
    """A chapter quiz or practice draft: its opening, then its questions or exercises."""
    body = [x for x in lines if not x.startswith("# ") and not _READING_TIME.match(x.strip())]
    pattern = _QUESTION if kind == "quiz" else _EXERCISE
    start = next(
        (n for n, x in enumerate(body) if pattern.match(x) or (kind == "quiz" and _GROUP.match(x))),
        len(body),
    )
    intro = _blocks(body[:start])
    part: dict = {}
    if intro:
        part["intro"] = intro
    rest = body[start:]
    # After the exercises, a "## " part of its own ("Học gì tiếp?") closes the unit.
    end = next(
        (
            n
            for n, x in enumerate(rest)
            if kind == "practice" and re.match(r"^##\s", x) and not _EXERCISE.match(x)
        ),
        len(rest),
    )
    if kind == "quiz":
        part["questions"] = _quiz(rest)
        return part
    lines = rest[:end]
    # "## Phần 1. …" with "### Bài 1. …" under it: the parts group the exercises.
    if any(re.match(r"^###\s", x) and _EXERCISE.match(x) for x in lines):
        exercises = []
        group = None
        chunk: list[str] = []
        for line in [*lines, "## \x00"]:
            if re.match(r"^##\s", line):
                for exercise in _practice(chunk):
                    exercises.append({"part": group, **exercise} if group else exercise)
                group, chunk = line[3:].strip(), []
            else:
                chunk.append(line)
        part["exercises"] = exercises
    else:
        part["exercises"] = _practice(lines)
    if outro := _blocks(rest[end:]):
        part["outro"] = outro
    return part


def convert(draft: str, existing: dict | None = None, unit: str | None = None) -> dict:
    """A lesson file from a draft; a data figure's query and shows come from `existing`.
    The unit is the draft's `# Lesson:` line, else `unit` (the draft's file name)."""
    lines = _clean(draft)
    unit = next((m.group(1) for m in map(_LESSON.match, lines) if m), None) or unit
    if not unit:
        raise DraftError("no '# Lesson: <unit id>' line")
    out: dict = {"unit": unit}
    if unit in drafts() and unit not in rewritten():
        out["legacy"] = True
    _STATE["changed"] = False
    minutes = next((int(m.group(1)) for m in map(_MINUTES.match, lines[:6]) if m), None)
    if minutes:
        out["minutes"] = minutes
    labelled = any(_LESSON.match(x) for x in lines) or any(_part(x) == "learn" for x in lines)
    kind = "lesson" if labelled else _kind(lines)
    if kind == "quiz":
        out["quiz"] = _whole(lines, kind)
        return out
    if kind == "practice":
        out["practice"] = _whole(lines, kind)
        return _no_worked(out)
    parts = _sections(lines)
    learn = (
        _learn(parts.get("learn", []), unit) if labelled else _blocks(parts.get("learn", []), unit)
    )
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
    return _no_worked(out)


def _no_worked(out: dict) -> dict:
    """A rewritten unit has no exercise to only read (the author, 2026-11-05: "Đánh dấu đã
    đọc" teaches nothing): every exercise is a query DuckDB checks."""
    if out.get("legacy"):
        return out
    worked = [e["title"] for e in out.get("practice", {}).get("exercises", []) if e.get("worked")]
    if worked:
        raise DraftError(f"exercise {worked[0]!r} has no SELECT to check: make it one, or drop it")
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
    found = drafts()
    for unit in units:
        draft = found.get(unit, DRAFTS / f"{unit}.md")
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
    found = drafts()
    failed = []
    for unit in units or sorted(found):
        path = target(unit)
        existing = json.loads(path.read_text()) if path.exists() else None
        try:
            lesson = convert(found[unit].read_text(), existing, unit)
        except DraftError as e:
            print(f"{unit}: ERROR {e}")
            failed.append(unit)
            continue
        path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n")
        print(f"{unit} -> {path.relative_to(ROOT)}")
    if failed:
        print(f"{len(failed)} drafts not converted: {', '.join(failed)}")
        sys.exit(1)


def watch() -> None:
    """Rebuild a lesson each time its draft is saved, until stopped (Ctrl+C). With the UI's
    hot reload running (`make dev-ui`), the page shows the change at once. Figures already
    drawn stay; a new [Vẽ] block shows as "could not be shown" until it is drawn."""
    # The drafts as they are now are not news; a save, or a new draft, is.
    seen = {draft: draft.stat().st_mtime for draft in drafts().values()}
    print(f"Watching the drafts in {DRAFTS.relative_to(ROOT)} (Ctrl+C to stop)", flush=True)
    while True:
        for unit, draft in drafts().items():
            stamp = draft.stat().st_mtime
            if seen.get(draft) == stamp:
                continue
            seen[draft] = stamp
            path = target(unit)
            existing = json.loads(path.read_text()) if path.exists() else None
            try:
                lesson = convert(draft.read_text(), existing, unit)
            except DraftError as e:
                print(f"{unit}: ERROR {e} (the lesson is unchanged)", flush=True)
                continue
            if lesson != existing:
                path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n")
                print(f"{unit}: rebuilt", flush=True)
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
    if args[:1] == ["--refresh-results"]:
        found = drafts()
        for unit in args[1:]:
            path = found[unit]
            path.write_text(refresh_results(path.read_text()))
            print(f"{unit}: results recomputed in {path.relative_to(ROOT)}")
        sys.exit(0)
    if args[:1] == ["--check"]:
        names = args[1:] or sorted(drafts())
        sys.exit(1 if check(names) else 0)
    main(args)
