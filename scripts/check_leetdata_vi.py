"""Check the Vietnamese strings of the LeetData modeling problems against the English
(spec 052): every key translated (plus a summary), and every `code` span, snake_case
name and Markdown heading/list line kept. Exit 1 on any problem."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from leetdata_strings import strings_of  # noqa: E402

BASE = Path(__file__).resolve().parent.parent / ".local" / "imports" / "leetdata-modeling"
CODE = re.compile(r"`[^`]+`")
IDENT = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")


def shape(text: str) -> list[str]:
    """The Markdown skeleton: heading levels and list markers, line by line."""
    out = []
    for line in text.split("\n"):
        m = re.match(r"^(#+ |\s*- |\s*\d+\. |```)", line)
        if m:
            out.append(m.group(1).strip())
    return out


def problems_of(slug: str) -> list[str]:
    en = strings_of(json.loads((BASE / "en" / f"{slug}.json").read_text(encoding="utf-8")))
    path = BASE / "vi" / f"{slug}.json"
    if not path.exists():
        return ["missing translation file"]
    vi = json.loads(path.read_text(encoding="utf-8"))
    errors = []
    if set(vi) != set(en) | {"summary"}:
        missing, extra = sorted(set(en) - set(vi)), sorted(set(vi) - set(en) - {"summary"})
        errors.append(f"keys: missing {missing}, extra {extra}")
    if not str(vi.get("summary", "")).strip():
        errors.append("empty summary")
    for key, text in en.items():
        t = vi.get(key)
        if not isinstance(t, str) or not t.strip():
            errors.append(f"{key}: empty")
            continue
        if Counter(CODE.findall(text)) != Counter(CODE.findall(t)):
            errors.append(
                f"{key}: code spans differ {sorted(set(CODE.findall(text)) ^ set(CODE.findall(t)))}"
            )
        lost = set(IDENT.findall(text)) - set(IDENT.findall(t))
        if lost:
            errors.append(f"{key}: lost names {sorted(lost)}")
        if shape(text) != shape(t):
            errors.append(f"{key}: markdown shape differs")
        if len(text) > 40 and t.strip() == text.strip():
            errors.append(f"{key}: untranslated")
    return errors


def main() -> int:
    index = json.loads((BASE / "index.json").read_text(encoding="utf-8"))
    only = set(sys.argv[1:])
    bad = 0
    for item in index:
        slug = item["slug"]
        if only and slug not in only:
            continue
        errors = problems_of(slug)
        if errors:
            bad += 1
            print(f"{slug}:")
            for e in errors:
                print(f"  - {e}")
    print(f"{bad} problem(s) with issues")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
