"""Build-time loader: filesystem access stays in Python, only allowlisted AST reaches React."""

import argparse
import json
import re
import sys
from pathlib import Path

import mistune
import yaml

from sqlstepper.content_contract import (
    Chapter,
    Curriculum,
    Exercises,
    Lesson,
    LessonTranslation,
    Quizzes,
)

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "content" / "sql"
DATASETS = ROOT / "content" / "datasets.json"
MARKER = re.compile(r'<!-- dc:(exercise|quiz) id="([a-z][a-z0-9_-]*)" -->')
SCHEMA = re.compile(r'<!-- dc:schema tables="([a-z][a-z0-9_]*(?:,[a-z][a-z0-9_]*)*)" -->')
ALLOWED_NODES = {
    "text",
    "paragraph",
    "heading",
    "blank_line",
    "softbreak",
    "linebreak",
    "thematic_break",
    "block_code",
    "codespan",
    "emphasis",
    "strong",
    "strikethrough",
    "link",
    "image",
    "block_quote",
    "list",
    "list_item",
    "block_text",
    "table",
    "table_head",
    "table_body",
    "table_row",
    "table_cell",
}
markdown = mistune.create_markdown(renderer="ast", plugins=["table", "strikethrough"])


class ContentError(ValueError):
    pass


class UniqueYamlLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ContentError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueYamlLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def parse_yaml(source):
    # No aliases or custom constructors; metadata is intentionally simple YAML.
    if any(
        isinstance(t, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken)) for t in yaml.scan(source)
    ):
        raise ContentError("YAML aliases/anchors are unsupported")
    return yaml.load(source, Loader=UniqueYamlLoader)


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContentError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_markdown(source):
    def convert(nodes, top=False):
        result = []
        for node in nodes:
            kind = node["type"]
            if kind in {"block_html", "inline_html"}:
                raw = node["raw"].strip()
                marker, schema = MARKER.fullmatch(raw), SCHEMA.fullmatch(raw)
                if not top or not (marker or schema):
                    raise ContentError(f"Unsupported HTML/block: {raw}")
                result.append(
                    {"type": marker[1], "id": marker[2]}
                    if marker
                    else {"type": "schema", "tables": schema[1].split(",")}
                )
                continue
            if kind not in ALLOWED_NODES:
                raise ContentError(f"Unsupported block type: {kind}")
            if kind == "block_code":
                info = node.get("attrs", {}).get("info", "").split()
                if len(info) > 1 and info != ["sql", "runnable"]:
                    raise ContentError(f"Unsupported code block mode: {' '.join(info)}")
            if kind in {"image", "link"}:
                url = node.get("attrs", {}).get("url", "")
                if not safe_url(url, image=kind == "image"):
                    raise ContentError(f"Unsupported {kind} URL: {url}")
            if "children" in node:
                node["children"] = convert(node["children"])
            result.append(node)
        return result

    return convert(markdown(source), top=True)


def safe_url(url, image=False):
    if re.search(r"[\x00-\x20\\]", url) or url.startswith("//"):
        return False
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url):
        return url.startswith(("https://", "http://")) or (not image and url.startswith("mailto:"))
    # Images use absolute public paths or HTTPS, never ambiguous content-relative paths.
    return not image or url.startswith("/")


def parse_lesson(source):
    match = re.match(r"\A---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)([\s\S]*)\Z", source)
    if not match:
        raise ContentError("Missing YAML frontmatter")
    metadata = Lesson.model_validate(parse_yaml(match[1])).model_dump()
    return metadata, parse_markdown(match[2])


def parse_translation(source):
    """lesson.en.md (spec 060): the English words of a lesson, frontmatter and body."""
    match = re.match(r"\A---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)([\s\S]*)\Z", source)
    if not match:
        raise ContentError("Missing YAML frontmatter")
    metadata = LessonTranslation.model_validate(parse_yaml(match[1])).model_dump()
    return metadata, parse_markdown(match[2])


# What a translation must keep as it is (spec 060): everything but the words.
_EXERCISE_SHAPE = ("id", "type", "difficulty", "dataset_id", "allowed_tables", "validation")
_QUIZ_SHAPE = ("id", "type")


def _items(activity, key):
    value = activity.get(key)
    return None if value is None else [item["id"] for item in value]


def check_translation(vi_blocks, en_blocks, vi, en):
    """English must be the Vietnamese lesson in other words: the same activities in the same
    places, the same choices with the same IDs, the same number of hints. Raises on a
    difference, naming it."""

    def places(blocks):
        return [
            (b["type"], b.get("id"), tuple(b.get("tables", ())))
            for b in blocks
            if b["type"] in {"exercise", "quiz", "schema"}
        ]

    if places(vi_blocks) != places(en_blocks):
        raise ContentError(
            "lesson.en.md: its exercise, quiz and schema markers must match lesson.md's"
        )
    for kind, shape in (("exercises", _EXERCISE_SHAPE), ("quizzes", _QUIZ_SHAPE)):
        ours, theirs = vi[kind], en[kind]
        if [a["id"] for a in ours] != [a["id"] for a in theirs]:
            raise ContentError(f"{kind}.en.json: IDs or their order differ from {kind}.json")
        for a, b in zip(ours, theirs, strict=True):
            for field in shape:
                if a.get(field) != b.get(field):
                    raise ContentError(f"{kind}.en.json: {a['id']}: {field} differs")
            for column in ("options", "left", "right"):
                if _items(a, column) != _items(b, column):
                    raise ContentError(f"{kind}.en.json: {a['id']}: {column} IDs differ")
            if len(a.get("hints", [])) != len(b.get("hints", [])):
                raise ContentError(f"{kind}.en.json: {a['id']}: hint count differs")
            if kind == "quizzes" and a["feedback"]["mode"] != b["feedback"]["mode"]:
                raise ContentError(f"{kind}.en.json: {a['id']}: feedback mode differs")


def load_content(root=CONTENT, include_drafts=False, datasets_path=DATASETS):
    root = Path(root).resolve()
    warnings, ids, chapters, lessons = [], set(), [], []
    datasets = json.loads(Path(datasets_path).read_text())

    def safe(path):
        target = (root / path).resolve()
        if not target.is_relative_to(root) or target == root:
            raise ContentError(f"Path outside content root: {path}")
        return target

    def read(path):
        try:
            return safe(path).read_text(encoding="utf-8")
        except OSError as error:
            raise ContentError(f"{path}: {error}") from error

    def structured(path, model, is_json=False):
        try:
            source = read(path)
            value = (
                json.loads(source, object_pairs_hook=unique_json) if is_json else parse_yaml(source)
            )
            return model.model_validate(value).model_dump()
        except (ValueError, yaml.YAMLError) as error:
            raise ContentError(f"{path}: {error}") from error

    def claim(identifier):
        if re.fullmatch(
            r"(?:basic|intermediate|advanced)-(?:0[1-9]|[1-4][0-9]|50|s[1-8])", identifier
        ):
            raise ContentError(f"ID reserved by legacy curriculum: {identifier}")
        if identifier in ids:
            raise ContentError(f"Duplicate ID: {identifier}")
        ids.add(identifier)

    def ordering(items, context):
        if len({item["order"] for item in items}) != len(items):
            raise ContentError(f"{context}: Duplicate ordering")
        return sorted(items, key=lambda item: item["order"])

    curriculum = structured("curriculum.yaml", Curriculum)
    claim(curriculum["course_id"])
    curriculum["levels"] = ordering(curriculum["levels"], "levels")
    listed, chapter_paths = set(), set()
    for level in curriculum["levels"]:
        claim(level["id"])
        level["chapters"] = ordering(level["chapters"], level["id"])
        for reference in level["chapters"]:
            path = reference["path"]
            if not re.fullmatch(rf"{level['id']}/[a-z0-9][a-z0-9-]*", path):
                raise ContentError(f"Invalid chapter path: {path}")
            chapter_paths.add(safe(f"{path}/chapter.yaml"))
            chapter = structured(f"{path}/chapter.yaml", Chapter)
            claim(chapter["id"])
            if chapter["order"] != reference["order"]:
                raise ContentError(f"{path}: Chapter ordering disagrees with curriculum")
            chapter["level_id"] = level["id"]
            chapter_lessons = []
            for folder in chapter["lessons"]:
                if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", folder):
                    raise ContentError(f"Invalid lesson directory: {folder}")
                lesson_path = f"{path}/{folder}"
                file = safe(f"{lesson_path}/lesson.md")
                if file in listed:
                    raise ContentError(f"Duplicate lesson reference: {lesson_path}")
                listed.add(file)
                try:
                    metadata, blocks = parse_lesson(read(f"{lesson_path}/lesson.md"))
                    exercises = structured(f"{lesson_path}/exercises.json", Exercises, True)
                    quizzes = structured(f"{lesson_path}/quizzes.json", Quizzes, True)
                except (ValueError, yaml.YAMLError) as error:
                    raise ContentError(f"{lesson_path}: {error}") from error
                claim(metadata["id"])
                for activity in exercises["exercises"] + quizzes["quizzes"]:
                    claim(activity["id"])
                english = None
                # English (spec 060): lesson.en.md with its exercises and quizzes, or none.
                if safe(f"{lesson_path}/lesson.en.md").exists():
                    try:
                        words, en_blocks = parse_translation(read(f"{lesson_path}/lesson.en.md"))
                        en_exercises = structured(
                            f"{lesson_path}/exercises.en.json", Exercises, True
                        )
                        en_quizzes = structured(f"{lesson_path}/quizzes.en.json", Quizzes, True)
                        check_translation(
                            blocks,
                            en_blocks,
                            {**exercises, **quizzes},
                            {**en_exercises, **en_quizzes},
                        )
                    except (ValueError, yaml.YAMLError) as error:
                        raise ContentError(f"{lesson_path}: {error}") from error
                    english = {
                        "title": words["title"],
                        "description": words["description"],
                        "blocks": en_blocks,
                        "exercises": en_exercises["exercises"],
                        "quizzes": en_quizzes["quizzes"],
                    }
                elif any(
                    safe(f"{lesson_path}/{name}").exists()
                    for name in ("exercises.en.json", "quizzes.en.json")
                ):
                    raise ContentError(f"{lesson_path}: English activities without lesson.en.md")
                chapter_lessons.append(
                    {
                        **metadata,
                        "blocks": blocks,
                        "slug": lesson_path,
                        "chapter_id": chapter["id"],
                        "level_id": level["id"],
                        "exercises": exercises["exercises"],
                        "quizzes": quizzes["quizzes"],
                        **({"en": english} if english else {}),
                    }
                )
            lessons.extend(ordering(chapter_lessons, chapter["id"]))
            chapters.append(chapter)
    for path in root.rglob("lesson.md"):
        if path.resolve() not in listed:
            raise ContentError(f"Missing lesson reference in chapter manifest: {path}")
    for path in root.rglob("chapter.yaml"):
        if path.resolve() not in chapter_paths:
            raise ContentError(f"Missing chapter reference in curriculum: {path}")
    by_id = {lesson["id"]: lesson for lesson in lessons}
    replacement_targets, superseded_pilots = set(), set()
    for lesson in lessons:
        target = lesson["replaces_legacy_id"]
        pilot_ids = lesson["supersedes_pilot_ids"]
        if not target and pilot_ids:
            raise ContentError(
                f"{lesson['slug']}: supersedes_pilot_ids requires replaces_legacy_id"
            )
        if not target:
            continue
        if not re.fullmatch(r"(?:basic|intermediate|advanced)-(?:0[1-9]|[1-4][0-9]|50)", target):
            raise ContentError(f"{lesson['slug']}: Invalid legacy replacement target: {target}")
        if not target.startswith(f"{lesson['level_id']}-"):
            raise ContentError(f"{lesson['slug']}: Legacy replacement must stay in its level")
        if target in replacement_targets:
            raise ContentError(f"Duplicate legacy replacement target: {target}")
        replacement_targets.add(target)
        if len(pilot_ids) != len(set(pilot_ids)):
            raise ContentError(f"{lesson['slug']}: Duplicate superseded pilot ID")
        for pilot_id in pilot_ids:
            pilot = by_id.get(pilot_id)
            if (
                not pilot
                or pilot["id"] == lesson["id"]
                or pilot["status"] != "published"
                or pilot["replaces_legacy_id"]
                or pilot["level_id"] != lesson["level_id"]
            ):
                raise ContentError(f"{lesson['slug']}: Invalid superseded pilot: {pilot_id}")
            if pilot_id in superseded_pilots:
                raise ContentError(f"Pilot superseded more than once: {pilot_id}")
            superseded_pilots.add(pilot_id)
    chapter_ids = {chapter["id"] for chapter in chapters}
    for chapter in chapters:
        for prerequisite in chapter["prerequisites"]:
            if prerequisite not in by_id and prerequisite not in chapter_ids:
                raise ContentError(f"{chapter['id']}: Missing prerequisite {prerequisite}")
            if prerequisite in by_id and by_id[prerequisite]["status"] != "published":
                raise ContentError(f"{chapter['id']}: Prerequisite is draft: {prerequisite}")
    for lesson in lessons:

        def issue(message, lesson=lesson):
            diagnostic = f"{lesson['slug']} ({lesson['id']}): {message}"
            if lesson["status"] == "published":
                raise ContentError(diagnostic)
            warnings.append(diagnostic)

        def tables(dataset, names, issue=issue):
            if dataset not in datasets:
                issue(f"Invalid dataset reference: {dataset}")
            available = {table["name"] for table in datasets.get(dataset, {}).get("tables", [])}
            for name in names:
                if name not in available:
                    issue(f"Invalid table reference: {dataset}.{name}")

        tables(lesson["dataset_id"], lesson["tables_used"])
        if lesson["dataset_id"] == "sales_orders_v1":
            dataset = datasets.get(lesson["dataset_id"], {})
            table_index = {table["name"]: table for table in dataset.get("tables", [])}
            if lesson["columns_used"] and set(lesson["columns_used"]) - set(lesson["tables_used"]):
                issue("Column references must belong to tables_used")
            for table_name, columns in lesson["columns_used"].items():
                available_columns = {
                    column["name"] for column in table_index.get(table_name, {}).get("columns", [])
                }
                for column in columns:
                    if column not in available_columns:
                        issue(
                            "Invalid column reference: "
                            f"{lesson['dataset_id']}.{table_name}.{column}"
                        )
        for exercise in lesson["exercises"]:
            # A choice exercise reads no table; an SQL one only the dataset's own.
            if exercise["type"].startswith("sql_"):
                tables(exercise["dataset_id"], exercise["allowed_tables"])
        for prerequisite in lesson["prerequisites"]:
            if prerequisite not in by_id or prerequisite == lesson["id"]:
                issue(f"Missing/invalid prerequisite: {prerequisite}")
            elif lesson["status"] == "published" and by_id[prerequisite]["status"] != "published":
                issue(f"Published lesson depends on draft: {prerequisite}")
        for block in lesson["blocks"]:
            if block["type"] in {"exercise", "quiz"}:
                collection = (
                    lesson["exercises"] if block["type"] == "exercise" else lesson["quizzes"]
                )
                if not any(activity["id"] == block["id"] for activity in collection):
                    issue(f"Invalid {block['type']} reference: {block['id']}")
            if block["type"] == "schema":
                tables(lesson["dataset_id"], block["tables"])
                if set(block["tables"]) - set(lesson["tables_used"]):
                    issue("Schema table outside lesson context")
        seen_quiz = False
        for block in lesson["blocks"]:
            if block["type"] == "quiz":
                seen_quiz = True
            elif seen_quiz and block["type"] != "blank_line":
                issue("Quiz must follow all lesson theory and other content")
                break
    # Reject cycles, including drafts, rather than shipping impossible prerequisites.
    graph = {item["id"]: item["prerequisites"] for item in chapters + lessons}
    visiting, visited = set(), set()

    def visit(identifier):
        if identifier in visiting:
            raise ContentError(f"Prerequisite cycle: {identifier}")
        if identifier in visited:
            return
        visiting.add(identifier)
        for dependency in graph.get(identifier, []):
            visit(dependency)
        visiting.remove(identifier)
        visited.add(identifier)

    for identifier in graph:
        visit(identifier)
    public = [lesson for lesson in lessons if include_drafts or lesson["status"] == "published"]
    return {**curriculum, "chapters": chapters, "lessons": public}, warnings


def resolve_lesson(index, identifier):
    return next(
        (lesson for lesson in index["lessons"] if identifier in {lesson["id"], lesson["slug"]}),
        None,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--include-drafts", action="store_true")
    parser.add_argument("--schemas", type=Path)
    args = parser.parse_args()
    try:
        index, warnings = load_content(include_drafts=args.include_drafts)
        for warning in warnings:
            print(f"WARNING: {warning}", file=sys.stderr)
        if args.schemas:
            args.schemas.mkdir(parents=True, exist_ok=True)
            for model in (Curriculum, Chapter, Lesson, Exercises, Quizzes):
                (args.schemas / f"{model.__name__.lower()}.schema.json").write_text(
                    json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n"
                )
        print(
            json.dumps(index, ensure_ascii=False)
            if args.json
            else f"Content v1: {len(index['chapters'])} chapters, "
            f"{len(index['lessons'])} published lessons validated."
        )
    except (ValueError, OSError, yaml.YAMLError) as error:
        parser.exit(1, f"Content validation failed: {error}\n")


if __name__ == "__main__":
    main()
