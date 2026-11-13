# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx>=0.28,<1"]
# ///
"""Crawl public interview HTML, with resumable per-question checkpoints.

uv run scripts/crawl_interview_sources.py --source datalemur
backend/.venv/bin/python scripts/crawl_interview_sources.py --help

Reads the page data embedded in each HTML document, with a DOM fallback.
No guessed /_next/data API, cookies, login, premium bypass or automatic publication.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "datalemur": "https://datalemur.com/questions",
    "leetdata": "https://leetdata.ai/problems",
}
AGENT = "ChalklineResearchBot/1.0"
VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
IGNORE = {
    "script",
    "style",
    "nav",
    "header",
    "footer",
    "button",
    "form",
    "aside",
    "noscript",
}


@dataclass
class Node:
    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list[Node | str] = field(default_factory=list)

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self, *, raw=False):
        chunks = []
        for child in self.children:
            if isinstance(child, str):
                chunks.append(child)
            elif child.tag not in {"style", "script"}:
                chunks.append(child.text(raw=True))
        value = "".join(chunks)
        return value if raw else " ".join(value.split())


class HTMLTree(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Node("document")
        self.stack = [self.root]
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {key: value or "" for key, value in attrs})
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                self.stack = self.stack[:index]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def canonical_problem(href: str, index_url: str) -> str | None:
    url = urlparse(urljoin(index_url, href))
    source = urlparse(index_url)
    prefix = "/questions/" if source.hostname == "datalemur.com" else "/problems/"
    if url.hostname != source.hostname or url.scheme != "https":
        return None
    slug = url.path.removeprefix(prefix).strip("/")
    if not url.path.startswith(prefix) or not re.fullmatch(
        r"[a-z0-9][a-z0-9-]{1,159}", slug
    ):
        return None
    return f"https://{url.hostname}{prefix}{slug}"


NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.DOTALL)
BOILERPLATE = re.compile(
    r"dataset you are querying|^p\.(?:p\.)?s\.?\s|Ace the Data Science Interview|same question as",
    re.IGNORECASE,
)


def embedded_data(html: str) -> dict | None:
    """Return the page data that the server embeds in the HTML document itself.

    This is the inline __NEXT_DATA__ script of the requested page, not a separate API call.
    """
    match = NEXT_DATA.search(html)
    if not match:
        return None
    try:
        queries = json.loads(match.group(1))["props"]["pageProps"]["dehydratedState"][
            "queries"
        ]
        data = queries[0]["state"]["data"]
    except (ValueError, KeyError, IndexError, TypeError):
        return None
    return data if isinstance(data, dict) else None


def embedded_index(data: dict, index_url: str) -> list[dict]:
    rows = []
    for item in data.get("questions") or []:
        url = canonical_problem(f"/questions/{item.get('slug', '')}", index_url)
        if not url or not item.get("title"):
            continue
        rows.append(
            {
                "slug": url.rsplit("/", 1)[-1],
                "url": url,
                "title": str(item["title"]).strip(),
                "company": item.get("companyName") or None,
                "category": item.get("category") or None,
                "difficulty": item.get("difficulty") or None,
                "access": "premium" if item.get("accessGroups") else "public",
            }
        )
    return rows


def embedded_question(data: dict, include_solutions: bool = False) -> dict | None:
    """Question statement; solution, reference query and hints only on explicit request."""
    title, description = data.get("title"), data.get("description")
    if not title or not isinstance(description, str):
        return None
    blocks, tables, code = [], [], []
    for block in re.split(r"\n\s*\n", description.replace("\r\n", "\n")):
        block = block.strip("\n")
        if not block.strip() or BOILERPLATE.search(block.strip()):
            continue
        blocks.append(block)
    markdown = "\n\n".join(blocks).strip()
    code.extend(
        match.group(1).strip("\n")
        for match in re.finditer(
            r"```[a-z0-9_+-]*\n(.*?)```", markdown, re.DOTALL | re.IGNORECASE
        )
    )
    lines = re.sub(r"```.*?```", "", markdown, flags=re.DOTALL).split("\n")
    heading, index = None, 0
    while index < len(lines):
        line = lines[index].strip()
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        is_table = (
            line.startswith("|")
            and index + 1 < len(lines)
            and re.fullmatch(r"\|?[\s:|-]+\|?", lines[index + 1].strip())
            and "-" in lines[index + 1]
        )
        if not is_table:
            index += 1
            continue
        rows = []
        while index < len(lines) and lines[index].strip().startswith("|"):
            cells = re.split(r"(?<!\\)\|", lines[index].strip().strip("|"))
            rows.append([cell.strip().strip("*").strip() for cell in cells])
            index += 1
        name = re.search(r"`([^`]+)`", heading or "")
        tables.append(
            {
                "name": name.group(1) if name else None,
                "heading": heading,
                "columns": rows[0],
                "rows": rows[2:],
            }
        )
    if len(markdown) < 40:
        return None
    return {
        "status": "downloaded",
        "title": str(title).strip(),
        "question_markdown": markdown,
        "tables": tables,
        "code_blocks": code,
        "served_tables": data.get("servedTables") or [],
        "runtimes": data.get("supportedRuntimes") or [],
        "source_updated_at": data.get("updatedAt"),
        **(
            {
                "solution_markdown": data.get("solutionExplanation") or None,
                "solution_query": data.get("properQuery") or None,
                "starter_query": data.get("baseQuery") or None,
                "hints": [
                    {"text": hint["text"], "runtimes": hint.get("runtimes")}
                    for hint in sorted(
                        (item for item in data.get("hints") or [] if item.get("text")),
                        key=lambda item: item.get("order") or 0,
                    )
                ],
            }
            if include_solutions
            else {}
        ),
    }


def parse_index(html: str, index_url: str) -> tuple[list[dict], list[str]]:
    data = embedded_data(html)
    if data and (rows := embedded_index(data, index_url)):
        return rows, []
    root = HTMLTree(html).root
    found: dict[str, dict] = {}
    for row in (node for node in root.walk() if node.tag == "tr"):
        cells = [
            node
            for node in row.children
            if isinstance(node, Node) and node.tag in {"td", "th"}
        ]
        links = [node for node in row.walk() if node.tag == "a"]
        url = next(
            (
                value
                for link in links
                if (value := canonical_problem(link.attrs.get("href", ""), index_url))
            ),
            None,
        )
        if not url or len(cells) < 2:
            continue
        texts = [cell.text() for cell in cells]
        company = texts[0] or next(
            (
                node.attrs.get("alt", "")
                for node in cells[0].walk()
                if node.tag == "img"
            ),
            "",
        )
        difficulty = next(
            (value for value in texts if value in {"Easy", "Medium", "Hard"}), None
        )
        premium = bool(re.search(r"premium|🔒", " ".join(texts), re.IGNORECASE))
        found[url] = {
            "slug": url.rsplit("/", 1)[-1],
            "url": url,
            "title": re.sub(
                r"\s*(?:Premium|🔒)\s*", "", texts[1], flags=re.IGNORECASE
            ).strip(),
            "company": company or None,
            "category": texts[2] if len(texts) >= 4 else None,
            "difficulty": difficulty,
            "access": "premium" if premium else "public",
        }
    next_pages = []
    for link in (node for node in root.walk() if node.tag in {"a", "link"}):
        href = link.attrs.get("href", "")
        url = canonical_problem(href, index_url)
        if url and url not in found:
            title = link.text()
            if title:
                found[url] = {
                    "slug": url.rsplit("/", 1)[-1],
                    "url": url,
                    "title": title,
                    "company": None,
                    "category": None,
                    "difficulty": None,
                    "access": "unknown",
                }
        if "next" in link.attrs.get("rel", "").split() or link.text().lower() in {
            "next",
            "next page",
            "next →",
            "›",
        }:
            target = urldefrag(urljoin(index_url, href))[0]
            if urlparse(target).hostname == urlparse(index_url).hostname and urlparse(
                target
            ).path.rstrip("/") == urlparse(index_url).path.rstrip("/"):
                next_pages.append(target)
    return list(found.values()), list(dict.fromkeys(next_pages))


def inline(node: Node, base: str) -> str:
    result = []
    for child in node.children:
        if isinstance(child, str):
            result.append(child)
        elif child.tag == "br":
            result.append("\n")
        elif child.tag == "code":
            result.append(f"`{child.text()}`")
        elif child.tag == "a":
            href = urljoin(base, child.attrs.get("href", ""))
            result.append(
                f"[{child.text()}]({href})"
                if href.startswith(("http://", "https://"))
                else child.text()
            )
        elif child.tag in {"strong", "b"}:
            result.append(f"**{inline(child, base)}**")
        elif child.tag not in IGNORE:
            result.append(inline(child, base))
    return re.sub(r"[ \t]+", " ", "".join(result)).strip()


def parse_question(html: str, url: str, include_solutions: bool = False) -> dict:
    data = embedded_data(html)
    if data and (detail := embedded_question(data, include_solutions)):
        return detail
    root = HTMLTree(html).root
    content = next((node for node in root.walk() if node.tag == "main"), root)
    title_node = next((node for node in content.walk() if node.tag == "h1"), None)
    if title_node is None:
        raise ValueError(
            "No question heading in HTML; page may be a challenge or layout changed"
        )
    title = title_node.text()
    if re.search(
        r"just a moment|access denied|verify you are human|security verification",
        title,
        re.IGNORECASE,
    ):
        raise ValueError("Source returned an access challenge instead of a question")
    if re.search(
        r"subscribe to unlock|must subscribe to premium|sign in to view this question",
        content.text(),
        re.IGNORECASE,
    ):
        return {
            "status": "locked",
            "title": title,
            "question_markdown": None,
            "tables": [],
            "code_blocks": [],
        }
    blocks, tables, code = [], [], []
    started, stopped = False, False

    def visit(node):
        nonlocal started, stopped
        if stopped or node.tag in IGNORE:
            return
        if node is title_node:
            started = True
            return
        if not started:
            for child in node.children:
                if isinstance(child, Node):
                    visit(child)
            return
        text = node.text()
        if node.tag in {"h1", "h2", "h3", "h4"}:
            if re.match(
                r"^(?:solution|discussion|submissions|sourced from)\b",
                text,
                re.IGNORECASE,
            ):
                stopped = True
            elif text and text != title and not text.endswith("Interview Question"):
                blocks.append(f"{'#' * min(int(node.tag[1]), 4)} {text}")
            return
        if node.tag == "table":
            rows = []
            for row in (item for item in node.walk() if item.tag == "tr"):
                rows.append(
                    [
                        inline(cell, url)
                        for cell in row.children
                        if isinstance(cell, Node) and cell.tag in {"th", "td"}
                    ]
                )
            rows = [row for row in rows if row]
            if rows:
                tables.append({"columns": rows[0], "rows": rows[1:]})
                escaped = [
                    [value.replace("|", "\\|").replace("\n", " ") for value in row]
                    for row in rows
                ]
                blocks.append(
                    "\n".join(
                        [
                            "| " + " | ".join(escaped[0]) + " |",
                            "| " + " | ".join("---" for _ in escaped[0]) + " |",
                            *("| " + " | ".join(row) + " |" for row in escaped[1:]),
                        ]
                    )
                )
            return
        if node.tag == "pre":
            value = node.text(raw=True).strip("\n")
            code.append(value)
            code_node = next((item for item in node.walk() if item.tag == "code"), node)
            language = re.search(
                r"(?:language|lang)-([a-z0-9_+-]+)",
                code_node.attrs.get("class", ""),
                re.IGNORECASE,
            )
            fence = language.group(1) if language else ""
            blocks.append(f"```{fence}\n{value}\n```")
            return
        if node.tag in {"ul", "ol"}:
            items = [
                child
                for child in node.children
                if isinstance(child, Node) and child.tag == "li"
            ]
            blocks.append(
                "\n".join(
                    f"{i + 1}. {inline(item, url)}"
                    if node.tag == "ol"
                    else f"- {inline(item, url)}"
                    for i, item in enumerate(items)
                )
            )
            return
        if node.tag in {"p", "blockquote"}:
            value = inline(node, url)
            if value and not re.search(
                (
                    "same question as|Ace the Data Science Interview|Gimme a "
                    "Hint|dataset you are querying"
                ),
                value,
                re.IGNORECASE,
            ):
                blocks.append(value)
            return
        for child in node.children:
            if isinstance(child, Node):
                visit(child)

    visit(content)
    markdown = "\n\n".join(value for value in blocks if value).strip()
    if len(markdown) < 40:
        raise ValueError("Question body was not found in server-rendered HTML")
    return {
        "status": "downloaded",
        "title": title,
        "question_markdown": markdown,
        "tables": tables,
        "code_blocks": code,
    }


class Fetcher:
    def __init__(self, client, *, delay=1.5, retries=3):
        self.client, self.delay, self.retries = client, delay, retries
        self.last_request = 0.0
        self.robots: dict[str, RobotFileParser] = {}

    def _get(self, url):
        for attempt in range(self.retries + 1):
            time.sleep(max(0, self.delay - (time.monotonic() - self.last_request)))
            self.last_request = time.monotonic()
            try:
                response = self.client.get(url)
                if response.status_code not in {429, 500, 502, 503, 504}:
                    return response
                if attempt == self.retries:
                    response.raise_for_status()
                retry = response.headers.get("Retry-After", "")
                try:
                    wait = float(retry)
                except ValueError:
                    try:
                        wait = (
                            parsedate_to_datetime(retry) - dt.datetime.now(dt.UTC)
                        ).total_seconds()
                    except (ValueError, TypeError):
                        wait = 2**attempt
                time.sleep(min(60, max(0, wait)))
            except httpx.TransportError:
                if attempt == self.retries:
                    raise
                time.sleep(2**attempt)
        raise RuntimeError("Request retry loop exhausted")

    def get(self, url):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in {
            "datalemur.com",
            "leetdata.ai",
        }:
            raise ValueError(
                "Only HTTPS URLs on the requested source hosts are allowed"
            )
        origin = f"https://{parsed.hostname}"
        if origin not in self.robots:
            response = self._get(origin + "/robots.txt")
            robot = RobotFileParser()
            if response.status_code == 404:
                robot.parse(["User-agent: *", "Allow: /"])
            elif response.status_code in {401, 403}:
                robot.parse(["User-agent: *", "Disallow: /"])
            else:
                response.raise_for_status()
                robot.parse(response.text.splitlines())
            self.robots[origin] = robot
        robot = self.robots[origin]
        if not robot.can_fetch(AGENT, url):
            raise ValueError("Source robots.txt disallows this URL")
        self.delay = max(self.delay, float(robot.crawl_delay(AGENT) or 0))
        for _ in range(5):
            response = self._get(url)
            if response.is_redirect:
                url = urljoin(url, response.headers.get("location", ""))
                if (
                    urlparse(url).hostname != parsed.hostname
                    or urlparse(url).scheme != "https"
                ):
                    raise ValueError("Redirect left the source host")
                if not robot.can_fetch(AGENT, url):
                    raise ValueError("Source robots.txt disallows redirect target")
                continue
            response.raise_for_status()
            if len(response.content) > 8_000_000:
                raise ValueError("HTML response exceeds 8 MB")
            return response.text
        raise ValueError("Too many redirects")


def save(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temporary.replace(path)


def crawl(
    source,
    fetcher,
    output,
    *,
    refresh=False,
    limit=None,
    max_index_pages=100,
    include_solutions=False,
):
    index_url = SOURCES[source]
    old = (
        json.loads(output.read_text(encoding="utf-8"))
        if output.exists() and not refresh
        else {}
    )
    old_records = {row["url"]: row for row in old.get("records", [])}
    records, errors, pending, seen = {}, [], [index_url], set()
    payload = {
        "schema_version": 1,
        "source": source,
        "index_url": index_url,
        "index_complete": False,
        "complete": False,
        "records": [],
        "errors": errors,
    }

    def checkpoint():
        # Preserve successful checkpoints if discovery fails or is interrupted midway.
        # Once discovery completes, the newly discovered catalogue becomes authoritative.
        saved_records = (
            {**old_records, **records} if not payload["index_complete"] else records
        )
        payload.update(
            updated_at=dt.datetime.now(dt.UTC).isoformat(),
            records=list(saved_records.values()),
            listed_count=len(saved_records),
        )
        payload["counts"] = {
            status: sum(row["status"] == status for row in saved_records.values())
            for status in ("listed", "downloaded", "metadata_only", "locked", "error")
        }
        save(output, payload)

    try:
        while pending:
            if len(seen) >= max_index_pages:
                raise ValueError("Index page limit reached; crawl is incomplete")
            url = pending.pop(0)
            if url in seen:
                continue
            seen.add(url)
            html = fetcher.get(url)
            rows, next_pages = parse_index(html, url)
            for row in rows:
                saved = old_records.get(row["url"], {})
                records[row["url"]] = {
                    **row,
                    "status": "listed",
                    **(
                        {key: value for key, value in saved.items() if key not in row}
                        if saved.get("status") in {"downloaded", "locked"}
                        else {}
                    ),
                }
            pending.extend(value for value in next_pages if value not in seen)
            checkpoint()
        if not records:
            raise ValueError(
                "No problem links found in HTML. For a JavaScript-only source, "
                "supply the actual exported API request; do not guess an endpoint."
            )
        payload["index_complete"] = True
    except (ValueError, httpx.HTTPError) as error:
        errors.append({"url": index_url, "error": str(error)[:300]})
        checkpoint()
        return payload
    for index, row in enumerate(records.values()):
        if limit is not None and index >= limit:
            break
        if row["status"] in {"downloaded", "locked"}:
            continue
        if row["access"] == "premium":
            row.update(
                status="metadata_only",
                note="Premium catalogue entry; protected detail was not requested",
            )
            checkpoint()
            continue
        try:
            html = fetcher.get(row["url"])
            detail = parse_question(html, row["url"], include_solutions)
            # Keep the shorter catalogue title and preserve the original page heading separately.
            row.update(
                {
                    **detail,
                    "title": row["title"],
                    "page_heading": detail["title"],
                    "fetched_at": dt.datetime.now(dt.UTC).isoformat(),
                    "html_sha256": hashlib.sha256(html.encode()).hexdigest(),
                }
            )
        except (ValueError, httpx.HTTPError) as error:
            row.update(status="error", error=str(error)[:300])
            errors.append({"url": row["url"], "error": row["error"]})
        checkpoint()
    payload["complete"] = payload["index_complete"] and all(
        row["status"] in {"downloaded", "metadata_only", "locked"}
        for row in records.values()
    )
    checkpoint()
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=[*SOURCES, "both"], default="datalemur")
    parser.add_argument(
        "--output-dir", type=Path, default=ROOT / ".local/interview-sources"
    )
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument(
        "--limit",
        type=int,
        help="Development limit; deliberately leaves an incomplete manifest",
    )
    parser.add_argument(
        "--include-solutions",
        action="store_true",
        help="Personal local study only: also keep solution text, reference query and hints",
    )
    args = parser.parse_args()
    if (
        args.delay < 0
        or args.retries < 0
        or (args.limit is not None and args.limit < 1)
    ):
        parser.error("delay/retries must be nonnegative and limit must be positive")
    successful = True
    with httpx.Client(
        timeout=httpx.Timeout(30, connect=10),
        headers={"User-Agent": AGENT, "Accept": "text/html"},
        follow_redirects=False,
    ) as client:
        fetcher = Fetcher(client, delay=args.delay, retries=args.retries)
        for source in SOURCES if args.source == "both" else [args.source]:
            output = args.output_dir / f"{source}.json"
            result = crawl(
                source,
                fetcher,
                output,
                refresh=args.refresh,
                limit=args.limit,
                include_solutions=args.include_solutions,
            )
            print(
                f"{source}: {result.get('listed_count', 0)} listed; "
                f"{result.get('counts', {})}; complete={result['complete']}; {output}"
            )
            successful &= result["complete"]
    return 0 if successful else 2


if __name__ == "__main__":
    sys.exit(main())
