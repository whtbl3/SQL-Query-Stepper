"""Authoring SQL interview problems (spec 068): who may author, what a draft must hold, and the
files a saved draft becomes. Pure functions, so the checks can be tested without the server.

A problem is two entries: its case in `datasets/interview_cases/catalog.json` and its brief in
`datasets/interview_cases/briefs.json`. The reference answer's expected output is not written
here; `manage.sh interviews-init` computes it and stores it in the PostgreSQL state.
"""

import json
import os
import re
from pathlib import Path

import yaml

from sqlstepper import auth, premium

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "datasets/interview_cases/catalog.json"
BRIEFS = ROOT / "datasets/interview_cases/briefs.json"
LANGUAGES = ("vi", "en")
DIFFICULTIES = ("Easy", "Medium", "Hard")
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
MINUTES = range(5, 61)


def is_author(account: auth.Account | None) -> bool:
    """The shared account (signed in as admin) or an owner's Google account (the emails in
    CHALKLINE_OWNER_EMAILS). The same rule as Premium's `always()`."""
    if account is None:
        return False
    if account.user_id is None:
        return True
    owners = premium._owner_emails()
    return bool(owners) and premium._email_of(account.user_id) in owners


def writes_enabled() -> bool:
    """Saving writes the repository's files: on the local machine only."""
    return os.environ.get("CHALKLINE_AUTHORING_WRITE") == "1"


def _bilingual(value, field: str, problems: list[str]) -> None:
    """A text in both languages: {"vi": "...", "en": "..."}."""
    if not isinstance(value, dict):
        problems.append(f"{field} must have both vi and en")
        return
    for language in LANGUAGES:
        text = value.get(language)
        if not (isinstance(text, str) and text.strip()):
            problems.append(f"{field}.{language} is missing")


def _lines(value, field: str, problems: list[str]) -> None:
    """A non-empty list of sentences, as a brief's goal or rules."""
    if not (
        isinstance(value, list) and value and all(isinstance(x, str) and x.strip() for x in value)
    ):
        problems.append(f"{field} must be a list of sentences")


def draft_problems(draft: dict, catalog_tables: dict, existing_ids: set[str]) -> list[str]:
    """Every reason the draft cannot be saved; an empty list means it can be checked and saved."""
    problems: list[str] = []
    if not isinstance(draft, dict):
        return ["the draft must be an object"]
    case_id = draft.get("id")
    if not isinstance(case_id, str) or not ID_PATTERN.match(case_id):
        problems.append("id: lowercase letters, digits and dashes, 3 to 64 characters")
    elif case_id in existing_ids:
        problems.append(f"id {case_id} is already used")
    _bilingual(draft.get("title"), "title", problems)
    _bilingual(draft.get("prompt"), "prompt", problems)
    brief = draft.get("brief")
    if not isinstance(brief, dict):
        problems.append("brief must have vi and en")
    else:
        for language in LANGUAGES:
            part = brief.get(language)
            if not isinstance(part, dict):
                problems.append(f"brief.{language} is missing")
                continue
            _lines(part.get("goal"), f"brief.{language}.goal", problems)
            _lines(part.get("rules"), f"brief.{language}.rules", problems)
            returns = part.get("returns")
            ok = (
                isinstance(returns, list)
                and returns
                and all(
                    isinstance(item, list)
                    and len(item) == 2
                    and all(isinstance(s, str) for s in item)
                    for item in returns
                )
            )
            if not ok:
                problems.append(f"brief.{language}.returns must list [column, description] pairs")
    if draft.get("difficulty") not in DIFFICULTIES:
        problems.append(f"difficulty must be one of {', '.join(DIFFICULTIES)}")
    if draft.get("minutes") not in MINUTES:
        problems.append("minutes must be a whole number from 5 to 60")
    if not isinstance(draft.get("topic"), str) or not draft["topic"].strip():
        problems.append("topic is missing")
    tables = draft.get("tables")
    if not isinstance(tables, list) or not tables:
        problems.append("choose at least one table")
    else:
        for name in tables:
            if name not in catalog_tables:
                problems.append(f"table {name} is not in the data sets")
    if not isinstance(draft.get("ordered"), bool):
        problems.append("ordered must be true or false (does the row order count?)")
    if not isinstance(draft.get("solution"), str) or not draft["solution"].strip():
        problems.append("solution is missing")
    hints = draft.get("hints")
    hints_ok = hints is None or (
        isinstance(hints, dict)
        and all(isinstance(hints.get(language, []), list) for language in LANGUAGES)
    )
    if not hints_ok:
        problems.append("hints must have vi and en lists")
    return problems


def case_entry(draft: dict) -> dict:
    """The catalog case the draft becomes, in the shape the other cases have."""
    entry = {
        "id": draft["id"],
        "difficulty": draft["difficulty"],
        "topic": draft["topic"].strip(),
        "tables": list(draft["tables"]),
        "minutes": draft["minutes"],
        "title": {language: draft["title"][language].strip() for language in LANGUAGES},
        "prompt": {language: draft["prompt"][language].strip() for language in LANGUAGES},
        "solution": draft["solution"].strip() + "\n",
        "ordered": draft["ordered"],
        "starter": (draft.get("starter") or "SELECT *\nFROM " + draft["tables"][0] + ";").strip()
        + "\n",
    }
    if draft.get("hints"):
        entry["hints"] = {
            language: [text.strip() for text in draft["hints"].get(language, [])]
            for language in LANGUAGES
        }
    if draft.get("explanation"):
        entry["explanation"] = {
            language: draft["explanation"][language].strip() for language in LANGUAGES
        }
    return entry


def brief_entry(draft: dict) -> dict:
    return {
        language: {
            "goal": [text.strip() for text in draft["brief"][language]["goal"]],
            "returns": [
                [column.strip(), description.strip()]
                for column, description in draft["brief"][language]["returns"]
            ],
            "rules": [text.strip() for text in draft["brief"][language]["rules"]],
        }
        for language in LANGUAGES
    }


TOP_KEYS = frozenset(
    {
        "id", "title", "prompt", "brief", "difficulty", "minutes", "topic", "tables",
        "ordered", "starter", "solution", "hints", "explanation",
    }
)  # fmt: skip
BRIEF_KEYS = frozenset({"goal", "returns", "rules"})


def from_document(doc) -> dict:
    """One problem file, read as the draft the checks take. A misspelt key is an error, not
    silently ignored; `returns` is a list of {column, description} mappings in the file."""
    if not isinstance(doc, dict):
        raise ValueError("the file must hold one problem: a mapping of keys")
    unknown = sorted(set(doc) - TOP_KEYS)
    if unknown:
        raise ValueError(f"unknown keys: {', '.join(unknown)}")
    draft = {key: value for key, value in doc.items() if key != "brief"}
    brief = doc.get("brief")
    if brief is not None and not isinstance(brief, dict):
        raise ValueError("brief must have vi and en")
    if isinstance(brief, dict):
        converted = {}
        for language, part in brief.items():
            if not isinstance(part, dict):
                converted[language] = part
                continue
            unknown_brief = sorted(set(part) - BRIEF_KEYS)
            if unknown_brief:
                raise ValueError(f"brief.{language}: unknown keys {', '.join(unknown_brief)}")
            returns = part.get("returns")
            if isinstance(returns, list):
                pairs = []
                for item in returns:
                    if not (isinstance(item, dict) and set(item) == {"column", "description"}):
                        raise ValueError(
                            f"brief.{language}.returns: each item needs column and description"
                        )
                    pairs.append([str(item["column"]), str(item["description"])])
                part = {**part, "returns": pairs}
            converted[language] = part
        draft["brief"] = converted
    return draft


def load_file(path: Path) -> dict:
    """Read a problem's YAML file. Raises ValueError with the reason for a file that is not one."""
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise ValueError(f"not valid YAML: {error}") from error
    return from_document(doc)


YAML_DIR = ROOT / "datasets/interview_cases/authoring/sql"


class _Dumper(yaml.SafeDumper):
    """Multi-line text as a block scalar (|), so solutions and hints read as written."""


def _literal(dumper, data):
    style = "|" if "\n" in data else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=style)


_Dumper.add_representer(str, _literal)


def to_document(draft: dict) -> dict:
    """The draft as a problem file's mapping: the inverse of from_document, in file order."""
    doc = {
        "id": draft["id"],
        "difficulty": draft["difficulty"],
        "minutes": draft["minutes"],
        "topic": draft["topic"].strip(),
        "tables": list(draft["tables"]),
        "ordered": draft["ordered"],
        "title": {language: draft["title"][language].strip() for language in LANGUAGES},
        "prompt": {language: draft["prompt"][language].strip() for language in LANGUAGES},
        "brief": {
            language: {
                "goal": [text.strip() for text in draft["brief"][language]["goal"]],
                "returns": [
                    {"column": column.strip(), "description": description.strip()}
                    for column, description in draft["brief"][language]["returns"]
                ],
                "rules": [text.strip() for text in draft["brief"][language]["rules"]],
            }
            for language in LANGUAGES
        },
        "solution": draft["solution"].strip() + "\n",
    }
    if draft.get("starter"):
        doc["starter"] = draft["starter"].strip() + "\n"
    if draft.get("hints"):
        doc["hints"] = {
            language: [text.strip() for text in draft["hints"].get(language, [])]
            for language in LANGUAGES
        }
    if draft.get("explanation"):
        doc["explanation"] = {
            language: draft["explanation"][language].strip() for language in LANGUAGES
        }
    return doc


def dump_yaml(draft: dict) -> str:
    return yaml.dump(
        to_document(draft), Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=100
    )


def _append(path: Path, key: str, item_key: str, entry_id: str, value) -> None:
    """Add one entry to a JSON file, keeping its layout (two-space indent, UTF-8)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    container = data[key]
    if isinstance(container, list):
        container.append(value)
    else:
        container[entry_id] = value
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_draft(draft: dict) -> None:
    """Append the case and the brief. The caller has checked the draft and the write switch."""
    _append(CATALOG, "cases", "id", draft["id"], case_entry(draft))
    _append(BRIEFS, "briefs", "id", draft["id"], brief_entry(draft))
