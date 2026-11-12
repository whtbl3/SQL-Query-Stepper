"""List Vietnamese the interface still shows (spec 056).

python3 scripts/scan_vietnamese_ui.py [--all]

Scans the frontend source (not tests) for string literals and JSX text with Vietnamese
letters that are not the Vietnamese half of `t(vi, en)`. Comments are skipped. Course
content (lessons, exercises, quizzes, curriculum titles) is out of scope and listed in
EXCLUDED with its reason. Exits 1 when anything is left.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "frontend" / "src"
VI = re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùýĂÂĐÊÔƠƯ]")
EXCLUDED = {
    # Course content: chapter and lesson titles, a content project of its own (spec 056).
    "learn/curriculum.ts": "course titles (content)",
    # A regex literal with backticks (/`([^`]*)`/) misleads this scanner; every Vietnamese
    # sentence in the file is the first half of t(vi, en), checked by hand (2026-11-12).
    "Meaning.tsx": "scanner false positive (regex literal), checked by hand",
}
STRING = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\]|\\.)*`', re.S)


def strip_comments(text: str) -> str:
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            out.append("\n" * text.count("\n", i, n if j < 0 else j))
            i = n if j < 0 else j + 2
        elif text[i] in "\"'`":
            m = STRING.match(text, i)
            if not m:
                out.append(text[i])
                i += 1
                continue
            out.append(m.group(0))
            i = m.end()
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def first_argument_end(text: str, start: int) -> int:
    """Where the first argument of a call that starts at `start` ends: the comma at depth 0."""
    depth, i, n = 0, start, len(text)
    while i < n:
        ch = text[i]
        if ch in "\"'`":
            m = STRING.match(text, i)
            i = m.end() if m else i + 1
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            if depth == 0:
                return i
            depth -= 1
        elif ch == "," and depth == 0:
            return i
        i += 1
    return n


def vietnamese_halves(text: str) -> list[tuple[int, int]]:
    """Spans of the Vietnamese (first) argument of every bilingual call: t(vi, en) and
    say(vi, en)."""
    return [
        (m.end(), first_argument_end(text, m.end()))
        for m in re.finditer(r"\b(?:t|say)\(\s*", text)
    ]


def literal_text(literal: str) -> str:
    """A literal's own text: a template's ${…} parts (often a nested t(vi, en)) removed."""
    if not literal.startswith("`"):
        return literal
    out, i, depth = [], 0, 0
    while i < len(literal):
        if depth == 0 and literal.startswith("${", i):
            depth, i = 1, i + 2
            continue
        if depth:
            depth += {"{": 1, "}": -1}.get(literal[i], 0)
        else:
            out.append(literal[i])
        i += 1
    return "".join(out)


# Vietnamese letters the interface uses but never shows as words.
NOT_WORDS = {'"đ"', "'đ'"}


def scan(path: Path) -> list[tuple[int, str]]:
    text = strip_comments(path.read_text(encoding="utf-8"))
    halves = vietnamese_halves(text)
    found = []
    for m in STRING.finditer(text):
        if not VI.search(literal_text(m.group(0))) or m.group(0) in NOT_WORDS:
            continue
        if any(a <= m.start() < b for a, b in halves):
            continue
        found.append((text.count("\n", 0, m.start()) + 1, m.group(0)[:90]))
    # JSX text between tags (>…<), with string literals blanked so `a > b` in code is not read.
    blank = STRING.sub(lambda m: " " * len(m.group(0)), text)
    # Text may sit beside {expressions}: blank those, then read what is left between tags.
    for m in re.finditer(r">([^<>]*)<", blank):
        text = re.sub(r"\{[^{}]*\}", " ", m.group(1))
        if "=>" in text or ";" in text:
            continue
        if VI.search(text) and text.strip():
            found.append((text.count("\n", 0, m.start()) + 1, m.group(1).strip()[:90]))
    return sorted(set(found))


def main() -> int:
    left = 0
    for path in sorted(ROOT.rglob("*.ts*")):
        rel = path.relative_to(ROOT).as_posix()
        if ".test." in rel or rel in EXCLUDED:
            continue
        for line, text in scan(path):
            left += 1
            print(f"{rel}:{line}: {text}")
    print(f"{left} Vietnamese strings left", file=sys.stderr)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
