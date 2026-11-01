"""The query's purpose said as a person would, by a model on this computer (specs 034-036).

The model gets the SQL and a few key facts the rules worked out (what one row of the
result is, which rows and groups are kept) and says in one sentence what question the
query answers: its purpose, not its clauses. The sentence is used only when it keeps
every value of the query's conditions ('paid', > 100, LIMIT 3) and adds no number that is
not in the query; one retry names what was left out; else the rules' wording stays.
Nothing leaves this computer: Ollama runs here (from WSL, the Windows host is reached
through the default gateway).
"""

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from sqlstepper.meaning import _aggregates_of, _join_words, _limit_words, code, condition

MODEL = os.environ.get("SQLSTEPPER_OLLAMA_MODEL", "qwen2.5-coder:3b")
MAX_CHARS = 320

# Per language (spec 035); the purpose, not the mechanics, with two examples for a small
# model to follow (spec 036).
PROMPTS = {
    "en": """Say in ONE short sentence (at most 25 words) what question this SQL query \
answers, the way the person who wrote it would explain its purpose.
Start with a verb such as Find, List, Count or Compare. Describe the purpose, not the \
mechanics: do not list the columns, and do not mention sorting, joins, grouping, aliases \
or SQL words. Keep every number and quoted value of its conditions exactly. The key facts \
are correct: follow them, but do not copy their wording.

Example
SQL: SELECT c.name, COUNT(*) AS n FROM customers c JOIN orders o ON o.customer_id = \
c.customer_id WHERE o.status = 'paid' GROUP BY c.name HAVING COUNT(*) >= 3 ORDER BY n DESC
Purpose: Find the customers with at least 3 'paid' orders, and how many each has.

Example
SQL: SELECT p.name FROM products p LEFT JOIN order_items i ON i.product_id = p.id WHERE \
i.id IS NULL
Purpose: List the products that have never been ordered.

Now this query.
SQL:
{sql}
Key facts:
{facts}
Purpose:""",
    "vi": """Hãy nói trong MỘT câu tiếng Việt ngắn (tối đa 30 từ) câu truy vấn SQL này trả \
lời câu hỏi gì, như người viết nó giải thích mục đích.
Bắt đầu bằng một động từ như Tìm, Liệt kê, Đếm, So sánh. Nói mục đích, không nói cách \
làm: không liệt kê cột, không nhắc sắp xếp, join, gom nhóm, bí danh hay từ khoá SQL. Giữ \
nguyên mọi con số và giá trị trong dấu nháy của các điều kiện. Các dữ kiện chính là đúng: \
hãy theo chúng nhưng đừng chép nguyên văn.

Ví dụ
SQL: SELECT c.name, COUNT(*) AS n FROM customers c JOIN orders o ON o.customer_id = \
c.customer_id WHERE o.status = 'paid' GROUP BY c.name HAVING COUNT(*) >= 3 ORDER BY n DESC
Mục đích: Tìm những khách hàng có ít nhất 3 đơn 'paid' và số đơn của mỗi người.

Ví dụ
SQL: SELECT p.name FROM products p LEFT JOIN order_items i ON i.product_id = p.id WHERE \
i.id IS NULL
Mục đích: Liệt kê những sản phẩm chưa từng được đặt mua.

Giờ đến câu truy vấn này.
SQL:
{sql}
Dữ kiện chính:
{facts}
Mục đích:""",
}
RETRY = {
    "en": "\n{previous}\nThat sentence left out {missing}. Say it again in one sentence and "
    "include it.\nPurpose:",
    "vi": "\n{previous}\nCâu đó thiếu {missing}. Hãy nói lại trong một câu và giữ nó.\nMục đích:",
}

_url: str | None = None
_cpu_only = os.environ.get("SQLSTEPPER_OLLAMA_CPU") == "1"
_cache: dict[tuple[str, str], dict[str, Any]] = {}


def _gateway() -> str | None:
    """The Windows host as seen from WSL: the default route's gateway."""
    try:
        with open("/proc/net/route") as routes:
            lines = routes.read().splitlines()[1:]
        for line in lines:
            fields = line.split()
            if fields[1] == "00000000":
                raw = bytes.fromhex(fields[2])[::-1]
                return ".".join(str(b) for b in raw)
    except (OSError, IndexError, ValueError):
        return None
    return None


def _candidates() -> list[str]:
    configured = os.environ.get("SQLSTEPPER_OLLAMA_URL")
    if configured:
        return [configured.rstrip("/")]
    hosts = ["http://127.0.0.1:11434"]
    gateway = _gateway()
    if gateway:
        hosts.append(f"http://{gateway}:11434")
    return hosts


def _get(url: str, timeout: float) -> Any:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.load(response)


def status() -> dict[str, Any]:
    """Whether the model can be reached, and where; found once, then kept."""
    global _url
    for url in [_url] if _url else _candidates():
        try:
            models = [m["name"] for m in _get(f"{url}/api/tags", 1.5).get("models", [])]
        except (OSError, ValueError, urllib.error.URLError):
            continue
        if MODEL in models:
            _url = url
            return {"available": True, "model": MODEL}
        return {"available": False, "model": MODEL, "reason": f"{MODEL} is not pulled"}
    _url = None
    return {"available": False, "model": MODEL, "reason": "no local model server found"}


def _generate(prompt: str) -> str:
    """Ask the model; on a GPU error (an unsupported card), ask again on the CPU."""
    global _cpu_only
    if _url is None and not status()["available"]:
        raise ConnectionError("no local model")
    options: dict[str, Any] = {"temperature": 0, "seed": 1, "num_predict": 200}
    for attempt in range(2):
        if _cpu_only:
            options["num_gpu"] = 0
        body = json.dumps(
            {"model": MODEL, "prompt": prompt, "stream": False, "options": options}
        ).encode()
        request = urllib.request.Request(
            f"{_url}/api/generate", data=body, headers={"content-type": "application/json"}
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return str(json.load(response).get("response", ""))
        except urllib.error.HTTPError as e:
            message = e.read().decode(errors="replace")
            if attempt == 0 and not _cpu_only and "CUDA" in message:
                _cpu_only = True
                continue
            raise ConnectionError(message[:200]) from e
    raise ConnectionError("no answer")


# A number on its own (a full stop after it may end the sentence): not part of a name.
# A number on its own (a full stop after it may end the sentence): not part of a name.
_NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?!\w|\.\d)")
_SQL_WORDS = re.compile(r"\b(SELECT|FROM|WHERE|GROUP BY|HAVING|JOIN)\b")


def _parse(sql: str) -> exp.Expression | None:
    try:
        return sqlglot.parse_one(sql, read="duckdb")
    except SqlglotError:
        return None


def required_values(sql: str) -> list[str]:
    """The values a purpose must keep: literals of every condition (WHERE, HAVING,
    QUALIFY, ON) and LIMIT, anywhere in the query; not those of CASE or SELECT."""
    tree = _parse(sql)
    if tree is None:
        return []
    holders: list[exp.Expression] = list(tree.find_all(exp.Where, exp.Having, exp.Qualify))
    holders += list(tree.find_all(exp.Limit))
    holders += [j.args["on"] for j in tree.find_all(exp.Join) if j.args.get("on")]
    found: list[str] = []
    for holder in holders:
        for literal in holder.find_all(exp.Literal):
            if literal.this not in found:
                found.append(str(literal.this))
    return found


def key_facts(sql: str) -> str:
    """Short facts for the model to be right (not words to copy): what one row of the
    result (and of each CTE) is, which rows and groups are kept, the limit."""
    tree = _parse(sql)
    if tree is None:
        return "- (none)"
    facts: list[str] = []

    def of(select: exp.Expression, who: str) -> None:
        if not isinstance(select, exp.Select):
            return
        group = select.args.get("group")
        if group is not None and group.expressions:
            facts.append(f"{who}: one row per {_join_words([code(k) for k in group.expressions])}")
        elif _aggregates_of(select):
            facts.append(f"{who}: a single row of totals")
        for arg, words in (("where", "rows"), ("having", "groups"), ("qualify", "rows")):
            clause = select.args.get(arg)
            if clause is not None:
                facts.append(f"{who}: only {words} where {condition(clause.this)}")
        limit = _limit_words(select)
        if limit:
            facts.append(f"{who}: {limit}")

    with_ = tree.args.get("with_")
    if with_ is not None:
        for cte in with_.expressions:
            of(cte.this, cte.alias)
    of(tree, "result")
    return "\n".join(f"- {f}" for f in facts) or "- (none)"


def missing_values(text: str, sql: str) -> list[str]:
    lower = text.lower()
    written = {float(n) for n in _NUMBER.findall(text)}
    missing = []
    for value in required_values(sql):
        try:
            kept = float(value) in written
        except ValueError:
            kept = value.lower() in lower
        if not kept:
            missing.append(value)
    return missing


def check(text: str, sql: str) -> str | None:
    """Why a purpose cannot be used, or None: it keeps every value of the conditions,
    adds no number that is not in the query, and is one short sentence without SQL."""
    if not text:
        return "the model wrote nothing"
    if len(text) > MAX_CHARS:
        return "the model's text was too long"
    if _SQL_WORDS.search(text):
        return "the model wrote SQL"
    missing = missing_values(text, sql)
    if missing:
        return f"it left out {missing[0]}"
    known = {float(n) for n in _NUMBER.findall(sql)}
    extra = sorted({float(n) for n in _NUMBER.findall(text)} - known)
    if extra:
        return f"it added {extra[0]:g}, which is not in the query"
    return None


# Openings the model adds although told not to ("Based on the facts, …").
_PREAMBLE = re.compile(
    r"^(based on the (given |above )?facts,?\s*"
    r"|dựa (trên|vào) (các )?dữ kiện( đã cho| trên)?,?\s*)",
    re.IGNORECASE,
)


def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text.strip().strip('"').strip())
    text = _PREAMBLE.sub("", text)
    return text[:1].upper() + text[1:]


def natural(sql: str, language: str = "en") -> dict[str, Any]:
    """{text, model} when the purpose passes the check; {text: None, reason} otherwise.
    `language` "en" or "vi" (spec 035). One retry names a value that was left out."""
    key = (sql, language)
    if key in _cache:
        return _cache[key]
    prompt = PROMPTS.get(language, PROMPTS["en"]).format(sql=sql, facts=key_facts(sql))
    try:
        text = _clean(_generate(prompt))
        missing = missing_values(text, sql) if text else []
        if missing:
            retry = RETRY.get(language, RETRY["en"])
            text = _clean(_generate(prompt + retry.format(previous=text, missing=missing[0])))
    except (ConnectionError, OSError, ValueError) as e:
        return {"text": None, "model": MODEL, "reason": f"the local model did not answer ({e})"}
    problem = check(text, sql)
    result = (
        {"text": text, "model": MODEL}
        if problem is None
        else {"text": None, "model": MODEL, "reason": f"not used: {problem}"}
    )
    _cache[key] = result
    return result
