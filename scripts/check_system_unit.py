"""Check one new System Design content file without building anything (spec 067).

    python3 scripts/check_system_unit.py path/to/system_content_<id>.py [--offline]

Runs the checks of `build_system.py --check` on the published content plus this file, and the
unit rules of the authoring prompt (area or tool), and writes nothing. It opens every https
link: a 404 or a dead host is an error, 401/403/429 only a note (some sites refuse scripts).
--offline skips the links. A figure named in a reading needs a spec in <id>-figures.md.
For specs/067-system-interview/area-authoring-prompt.md.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


LEVELS = ("Basic", "Intermediate", "Advanced")
TYPES = ("docs", "tutorial", "blog", "talk", "book", "course")


def tool_problems(nodes, questions) -> list[str]:
    """A tool unit is a roadmap of topics with links (prompt §9): one group, no questions."""
    tools = [n for n in nodes if str(n.get("id", "")).startswith("tool:")]
    if not tools:
        return []
    out = [f"{n['id']}: a tool unit has only its group node" for n in nodes if n not in tools]
    if questions:
        out.append("a tool unit has no questions")
    for n in tools:
        topics = n.get("topics", [])
        if not 8 <= len(topics) <= 15:
            out.append(f"{n['id']}: {len(topics)} topics, expected 8 to 15")
        levels = [t.get("level") for t in topics]
        if levels != sorted(levels, key=lambda v: LEVELS.index(v) if v in LEVELS else 9):
            out.append(f"{n['id']}: topics go Basic, then Intermediate, then Advanced")
        urls = []
        for t in topics:
            where = f"{n['id']}: {t.get('name', '?')}"
            if t.get("level") not in LEVELS:
                out.append(f"{where}: level must be one of {LEVELS}")
            if not str(t.get("name", "")).strip():
                out.append(f"{where}: needs a name")
            summary = t.get("summary") or {}
            if not (str(summary.get("vi", "")).strip() and str(summary.get("en", "")).strip()):
                out.append(f"{where}: needs summary vi and en")
            links = t.get("links", [])
            if not 1 <= len(links) <= 3:
                out.append(f"{where}: {len(links)} links, expected 1 to 3")
            for link in links:
                urls.append(link.get("url"))
                if not (link.get("title") and str(link.get("url", "")).startswith("https://")):
                    out.append(f"{where}: a link needs a title and an https url")
                if link.get("type") not in TYPES:
                    out.append(f"{where}: link type must be one of {TYPES}")
        out += [f"{n['id']}: duplicate link {u}" for u in {u for u in urls if urls.count(u) > 1}]
    return out


PLACEHOLDER = re.compile(
    r"https?://[\w.-]*example\.(?:com|org)|lorem ipsum"
    r"|Topic \d+ (?:content|summary)|Content for \w+",
    re.IGNORECASE,
)


def area_problems(nodes, questions, text: str) -> list[str]:
    """An area unit is written in full (prompt §3–8): 5–7 topics, 3–4 questions each, a multi
    and a case, and no placeholder text or links."""
    found = sorted({m.group(0) for m in PLACEHOLDER.finditer(text)})
    out = [f"placeholder text or link: {m}" for m in found]
    groups = [n for n in nodes if n.get("kind") == "group"]
    if not any(str(n.get("id", "")).startswith("area:") for n in groups):
        return out
    topics = [n for n in nodes if n.get("kind") == "pattern"]
    cases_only = any(n["id"] == "area:cases" for n in groups)
    if not 4 <= len(topics) <= 8:
        out.append(f"{len(topics)} topics, expected 5 to 7")
    for t in topics:
        mine = [q for q in questions if q.get("node") == t["id"]]
        levels = {q.get("level") for q in mine}
        if cases_only:
            if not any(q.get("kind") == "case" for q in mine):
                out.append(f"{t['id']}: each topic of area:cases is a case")
            continue
        if not 3 <= len(mine) <= 4:
            out.append(f"{t['id']}: {len(mine)} questions, expected 3 to 4")
        if not {"Junior", "Middle", "Senior"} <= levels:
            out.append(f"{t['id']}: needs a Junior, a Middle and a Senior question")
        words = len(str((t.get("reading") or {}).get("vi", "")).split())
        if words < 400:
            out.append(f"{t['id']}: reading has {words} words, expected 500 to 900")
        if not t.get("sources"):
            out.append(f"{t['id']}: needs sources")
    if not cases_only:
        if not any(q.get("kind") == "multi" for q in questions):
            out.append("the unit needs one multi question")
        if not any(q.get("kind") == "case" for q in questions):
            out.append("the unit needs one case")
    return out


def dead_links(text: str) -> tuple[list[str], list[str]]:
    """(errors, notes) from opening every https link once."""
    import urllib.error
    import urllib.parse
    import urllib.request

    errors, notes = [], []
    for url in sorted(set(re.findall(r"https://[^\s\"'<>)\]]+", text))):
        target = url
        try:
            for _ in range(6):  # follow redirects by hand: older urllib stops at 308
                req = urllib.request.Request(target, headers={"User-Agent": "Mozilla/5.0"})
                try:
                    with urllib.request.urlopen(req, timeout=15):
                        break
                except urllib.error.HTTPError as e:
                    if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                        target = urllib.parse.urljoin(target, e.headers["Location"])
                        continue
                    raise
        except urllib.error.HTTPError as e:
            (notes if e.code in (401, 403, 429) else errors).append(f"link {e.code}: {url}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            errors.append(f"link unreachable ({getattr(e, 'reason', e)}): {url}")
    return errors, notes


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--offline"]
    if len(args) != 1:
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    path = Path(args[0]).resolve()
    sys.path.insert(0, str(ROOT / "scripts"))
    build = _module("build_system", ROOT / "scripts/build_system.py")
    nodes, questions = build.load()
    new = _module(path.stem + "_new", path)
    new_nodes, new_questions = list(new.NODES), list(new.QUESTIONS)

    found = build.problems(nodes + new_nodes, questions + new_questions)
    taken = {n["id"] for n in nodes} | {q["id"] for q in questions}
    found += [f"{x['id']}: id already used" for x in new_nodes + new_questions if x["id"] in taken]
    found += tool_problems(new_nodes, new_questions)
    found += area_problems(new_nodes, new_questions, path.read_text(encoding="utf-8"))
    figures = [f for f in found if " unknown figure " in f]
    errors = [f for f in found if f not in figures]

    single = [q for q in new_questions if q.get("kind") == "single"]
    spread = [0, 0, 0, 0, 0, 0]
    for q in single:
        spread[q["correct"][0]] += 1
    print(f"{len(new_nodes)} nodes, {len(new_questions)} questions")
    if single:
        print("single answers at A/B/C/D:", "/".join(str(n) for n in spread[:4]))
        if max(spread) > 0.4 * len(single):
            found.append("right answers bunch at one letter: spread them over A/B/C/D")
            errors.append(found[-1])
    unit = path.stem.removeprefix("system_content_")
    spec = path.with_name(f"{unit}-figures.md")
    for f in figures:
        name = re.sub(r"^.*unknown figure ", "", f)
        if spec.exists() and name in spec.read_text(encoding="utf-8"):
            print("note (figure to build, spec found):", name)
        else:
            errors.append(f"figure {name} has no spec in {spec.name}")
    if "--offline" not in sys.argv:
        # Scan the built data, not the file: links built with f-strings only exist there.
        bad, refused = dead_links(json.dumps([new_nodes, new_questions], ensure_ascii=False))
        errors += bad
        for n in refused:
            print("note (site refused the script, open it yourself):", n)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
