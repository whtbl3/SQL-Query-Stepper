"""Offline HTML fixtures and HTTP transport tests; never call a live source."""

import json

import httpx
import pytest
from crawl_interview_sources import (
    Fetcher,
    canonical_problem,
    crawl,
    parse_index,
    parse_question,
)

INDEX = "https://datalemur.com/questions"
URL = INDEX + "/sample-case"
HTML = """<html><nav>Ignore navigation</nav><main>
<h1>Sample case SQL Interview Question</h1><h2>Sample case</h2>
<div><button>Question Solution Discussion Submissions</button>
<p>Find each customer's <code>total</code> across completed orders, including ties.</p>
<h3>Schema:</h3><table><tr><th>column</th><th>type</th></tr>
<tr><td>amount</td><td>integer</td></tr></table>
<pre><code>SELECT amount\nFROM orders;</code></pre>
<ul><li>Keep duplicate values.</li></ul>
<h3>Solution</h3><p>THIS SOLUTION MUST NOT BE COPIED</p>
</div></main><footer>Ignore footer</footer></html>"""


def index_html(next_page=False):
    return f"""<table><tr><th>Company</th><th>Title</th><th>Category</th>
    <th>Difficulty</th></tr><tr><td><img alt="Acme"></td>
    <td><a href="/questions/sample-case?ref=list">Sample case</a></td>
    <td>SQL</td><td>Medium</td></tr>
    <tr><td>Other</td><td><a href="/questions/locked-case">Locked Premium🔒</a></td>
    <td>SQL</td><td>Hard</td></tr></table>
    <a href="{URL}">duplicate</a><a href="https://evil.test/questions/other">external</a>
    {'<a rel="next" href="?page=2">Next</a>' if next_page else ""}"""


def test_index_extracts_metadata_deduplicates_and_follows_pagination():
    rows, pages = parse_index(index_html(True), INDEX)
    assert len(rows) == 2
    assert rows[0] == {
        "slug": "sample-case",
        "url": URL,
        "title": "Sample case",
        "company": "Acme",
        "category": "SQL",
        "difficulty": "Medium",
        "access": "public",
    }
    assert rows[1]["access"] == "premium"
    assert pages == [INDEX + "?page=2"]
    assert canonical_problem("//evil.test/questions/sample-case", INDEX) is None
    assert canonical_problem("/questions/../../secrets", INDEX) is None
    assert canonical_problem("/questions/sample-case/#output", INDEX) == URL


def test_question_preserves_schema_and_code_but_excludes_solution_and_chrome():
    detail = parse_question(HTML, URL)
    assert detail["status"] == "downloaded"
    assert "`total`" in detail["question_markdown"]
    assert detail["tables"] == [
        {"columns": ["column", "type"], "rows": [["amount", "integer"]]}
    ]
    assert detail["code_blocks"] == ["SELECT amount\nFROM orders;"]
    assert "SOLUTION MUST" not in detail["question_markdown"]
    assert "Ignore" not in detail["question_markdown"]


def test_locked_and_challenge_pages_are_not_marked_downloaded():
    locked = parse_question(
        "<main><h1>Locked</h1><p>Subscribe to unlock</p></main>", URL
    )
    assert locked["status"] == "locked"
    with pytest.raises(ValueError, match="challenge"):
        parse_question(
            "<h1>Just a moment</h1><p>Check browser security settings.</p>", URL
        )
    with pytest.raises(ValueError):
        parse_question("<html><div id='app'></div></html>", URL)


def test_crawl_requests_html_and_resumes_successful_records(tmp_path):
    seen = []

    def handler(request):
        seen.append(str(request.url))
        assert "/_next/data/" not in str(request.url)
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /")
        return httpx.Response(
            200, text=index_html() if request.url.path == "/questions" else HTML
        )

    output = tmp_path / "datalemur.json"
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        first = crawl("datalemur", Fetcher(client, delay=0), output)
        assert first["complete"]
        assert first["counts"]["downloaded"] == 1
        assert first["counts"]["metadata_only"] == 1
        assert URL in seen and INDEX + "/locked-case" not in seen
        seen.clear()
        second = crawl("datalemur", Fetcher(client, delay=0), output)
        assert second["complete"] and URL not in seen
        assert json.loads(output.read_text())["records"][0]["html_sha256"]

    class Offline:
        def get(self, url):
            raise httpx.ConnectError("Discovery temporarily offline")

    resumed = crawl("datalemur", Offline(), output)
    assert not resumed["complete"] and not resumed["index_complete"]
    assert resumed["counts"]["downloaded"] == 1
    assert (
        resumed["records"][0]["question_markdown"]
        == first["records"][0]["question_markdown"]
    )


def test_partial_failure_is_saved_and_retryable(tmp_path):
    class Broken:
        def get(self, url):
            if url == INDEX:
                return index_html()
            raise httpx.ConnectError("Offline")

    output = tmp_path / "broken.json"
    result = crawl("datalemur", Broken(), output)
    assert not result["complete"]
    assert result["index_complete"]
    assert result["counts"]["error"] == 1
    assert json.loads(output.read_text())["errors"][0]["url"] == URL


def test_robots_and_cross_host_redirect_are_enforced():
    seen = []

    def denied(request):
        seen.append(request.url.path)
        return httpx.Response(200, text="User-agent: *\nDisallow: /questions/")

    with (
        httpx.Client(transport=httpx.MockTransport(denied)) as client,
        pytest.raises(ValueError, match="robots"),
    ):
        Fetcher(client, delay=0).get(URL)
    assert seen == ["/robots.txt"]

    def redirected(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(
            302, headers={"Location": "https://evil.test/questions/sample-case"}
        )

    with (
        httpx.Client(transport=httpx.MockTransport(redirected)) as client,
        pytest.raises(ValueError, match="left the source"),
    ):
        Fetcher(client, delay=0).get(URL)


def test_rate_limit_is_retried(monkeypatch):
    monkeypatch.setattr("crawl_interview_sources.time.sleep", lambda _: None)
    attempts = []

    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        attempts.append(1)
        if len(attempts) == 1:
            return httpx.Response(429, headers={"Retry-After": "0"})
        return httpx.Response(200, text=HTML)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert Fetcher(client, delay=0).get(URL) == HTML
    assert len(attempts) == 2


def next_data(data):
    state = {
        "props": {
            "pageProps": {"dehydratedState": {"queries": [{"state": {"data": data}}]}}
        }
    }
    return (
        "<html><style>.css-x{color:red}</style><main><h1>Chrome</h1></main>"
        f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(state)}</script></html>'
    )


def test_embedded_page_data_is_preferred_and_solutions_are_never_copied():
    listing = next_data(
        {
            "questions": [
                {
                    "slug": "sample-case",
                    "title": "Sample case",
                    "category": "SQL",
                    "difficulty": "Easy",
                    "companyName": "Acme",
                    "accessGroups": None,
                },
                {"slug": "../evil", "title": "Bad"},
            ]
        }
    )
    rows, pages = parse_index(listing, INDEX)
    assert pages == []
    assert rows == [
        {
            "slug": "sample-case",
            "url": URL,
            "title": "Sample case",
            "company": "Acme",
            "category": "SQL",
            "difficulty": "Easy",
            "access": "public",
        }
    ]
    description = (
        "Count rows in the `orders` table for each customer.\n\n"
        "### `orders` Example Input:\n|**id**|**amount**|\n|:----|:----|\n|1|10|\n|2|20|\n\n"
        "```sql\nSELECT 1;\n```\n\n"
        "The dataset you are querying against may have different input & output!\n\n"
        "p.s. try the hints below"
    )
    detail = parse_question(
        next_data(
            {
                "title": "Sample case",
                "description": description,
                "solutionExplanation": "SECRET SOLUTION",
                "properQuery": "SECRET QUERY",
                "hints": [{"text": "SECRET HINT"}],
                "servedTables": ["orders"],
                "supportedRuntimes": ["postgres"],
            }
        ),
        URL,
    )
    assert detail["status"] == "downloaded"
    assert "`orders` table" in detail["question_markdown"]
    assert detail["tables"] == [
        {
            "name": "orders",
            "heading": "`orders` Example Input:",
            "columns": ["id", "amount"],
            "rows": [["1", "10"], ["2", "20"]],
        }
    ]
    assert detail["code_blocks"] == ["SELECT 1;"]
    assert detail["served_tables"] == ["orders"]
    serialized = json.dumps(detail)
    assert "SECRET" not in serialized
    assert "dataset you are querying" not in serialized and "p.s." not in serialized


def test_text_ignores_inline_style_and_script_content():
    rows, _ = parse_index(
        "<table><tr><td>Acme</td><td><style>.a{color:red}</style>"
        '<a href="/questions/sample-case">Sample case</a></td>'
        "<td>SQL</td><td>Easy</td></tr></table>",
        INDEX,
    )
    assert rows[0]["title"] == "Sample case"


def test_solutions_and_hints_are_kept_only_on_explicit_request():
    page = next_data(
        {
            "title": "Sample case",
            "description": "Count the rows of the `orders` table for every customer in it.",
            "solutionExplanation": "Group by customer.",
            "properQuery": "SELECT 1;",
            "baseQuery": "SELECT * FROM orders;",
            "hints": [
                {"text": "second", "order": 2, "runtimes": ["postgres"]},
                {"text": "first", "order": 1, "runtimes": None},
            ],
        }
    )
    assert "solution_query" not in parse_question(page, URL)
    detail = parse_question(page, URL, include_solutions=True)
    assert detail["solution_markdown"] == "Group by customer."
    assert detail["solution_query"] == "SELECT 1;"
    assert [hint["text"] for hint in detail["hints"]] == ["first", "second"]
