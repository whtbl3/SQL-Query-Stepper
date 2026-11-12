"""The query's purpose said as a person would, by a hosted model (specs 034-038).

The model gets the SQL and a few key facts the rules worked out (what one row of the
result is, which rows and groups are kept) and says in one sentence what question the
query answers: its purpose, not its clauses. The sentence is used only when it keeps
every value of the query's conditions ('paid', > 100, LIMIT 3) and adds no number that is
not in the query; one retry names what was left out; else the rules' wording stays.

Any OpenAI-compatible chat completions API works; by default Google's Gemini API (free
tier). Configured from the environment, never from files in the repository:
SQLSTEPPER_LLM_KEY (or GEMINI_API_KEY), SQLSTEPPER_LLM_URL, SQLSTEPPER_LLM_MODEL. Only the
SQL and its key facts are sent, never the tables' rows.
"""

import json
import os
import re
import threading
import urllib.error
import urllib.request
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from sqlstepper.i18n import speaking, t
from sqlstepper.meaning import _aggregates_of, _join_words, _limit_words, code, condition

URL = os.environ.get(
    "SQLSTEPPER_LLM_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
).rstrip("/")
# Tried in order: when one is overloaded (503) or out of its free quota (429), the next.
MODELS = [
    m.strip()
    for m in os.environ.get("SQLSTEPPER_LLM_MODEL", "gemini-3.8-flash,gemini-3.5-flash-lite").split(
        ","
    )
    if m.strip()
]
MODEL = MODELS[0]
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

_cache: dict[tuple[str, str], dict[str, Any]] = {}


class QuotaError(ConnectionError):
    """The free tier's limit is reached for now."""


def _key() -> str:
    return os.environ.get("SQLSTEPPER_LLM_KEY") or os.environ.get("GEMINI_API_KEY") or ""


def status() -> dict[str, Any]:
    """Whether a model can be asked: an API key is set (it is never sent to the page)."""
    if not _key():
        return {"available": False, "model": MODEL, "reason": "no API key set"}
    return {"available": True, "model": MODEL}


_answered_by = threading.local()


def _service_message(error: urllib.error.HTTPError) -> str:
    """The service's own short reason ("The model is overloaded."), never the request."""
    try:
        body = json.loads(error.read() or b"{}")
    except (ValueError, OSError):
        return ""
    detail = body[0] if isinstance(body, list) and body else body
    message = (detail.get("error") or {}).get("message", "") if isinstance(detail, dict) else ""
    return str(message).strip()[:160]


def _ask(model: str, prompt: str, key: str) -> str:
    body = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "reasoning_effort": "low",
        }
    ).encode()
    request = urllib.request.Request(
        f"{URL}/chat/completions",
        data=body,
        headers={"content-type": "application/json", "authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        answer = json.load(response)
    choices = answer.get("choices") or []
    return str((choices[0].get("message") or {}).get("content") or "") if choices else ""


def _generate(prompt: str) -> str:
    """One chat completion, with little thinking since the answer is one sentence; the
    next model is tried when one is busy or out of quota."""
    key = _key()
    if not key:
        raise ConnectionError("no API key set")
    problems: list[str] = []
    quota_only = True
    for model in MODELS:
        try:
            text = _ask(model, prompt, key)
            _answered_by.model = model
            return text
        except urllib.error.HTTPError as e:
            message = _service_message(e)
            if e.code in (401, 403):
                raise ConnectionError("the API key was refused") from e
            if e.code in (429, 503):
                quota_only = quota_only and e.code == 429
                problems.append(f"{model}: {message or e.code}")
                continue
            raise ConnectionError(f"{model} answered {e.code}: {message}") from e
    if quota_only:
        raise QuotaError("the free quota is used up for now; try again later")
    raise ConnectionError("busy, try again later (" + "; ".join(problems) + ")")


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
            keys = _join_words([code(k) for k in group.expressions])
            facts.append(t(f"{who}: một dòng cho mỗi {keys}", f"{who}: one row per {keys}"))
        elif _aggregates_of(select):
            facts.append(t(f"{who}: một dòng tổng duy nhất", f"{who}: one total row"))
        rows, groups = t("dòng", "rows"), t("nhóm", "groups")
        for arg, words in (("where", rows), ("having", groups), ("qualify", rows)):
            clause = select.args.get(arg)
            if clause is not None:
                test = condition(clause.this)
                facts.append(
                    t(
                        f"{who}: chỉ những {words} mà {test}",
                        f"{who}: only the {words} where {test}",
                    )
                )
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
        return t("không viết gì", "it wrote nothing")
    if len(text) > MAX_CHARS:
        return t("quá dài", "it is too long")
    if _SQL_WORDS.search(text):
        return t("có viết SQL", "it contains SQL")
    missing = missing_values(text, sql)
    if missing:
        return t(f"bỏ sót {missing[0]}", f"it leaves out {missing[0]}")
    known = {float(n) for n in _NUMBER.findall(sql)}
    extra = sorted({float(n) for n in _NUMBER.findall(text)} - known)
    if extra:
        return t(
            f"thêm {extra[0]:g}, số không có trong câu lệnh",
            f"it adds {extra[0]:g}, a number not in the query",
        )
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
    _answered_by.model = MODEL
    key = (sql, language)
    if key in _cache:
        return _cache[key]
    # The facts are in the prompt's own language.
    with speaking("vi" if language == "vi" else "en"):
        facts = key_facts(sql)
    prompt = PROMPTS.get(language, PROMPTS["en"]).format(sql=sql, facts=facts)
    try:
        text = _clean(_generate(prompt))
        missing = missing_values(text, sql) if text else []
        if missing:
            retry = RETRY.get(language, RETRY["en"])
            text = _clean(_generate(prompt + retry.format(previous=text, missing=missing[0])))
    except (ConnectionError, OSError, ValueError) as e:
        # Not kept: the next run may succeed (quota back, network back).
        return {
            "text": None,
            "model": MODEL,
            "reason": t(f"không trả lời được: {e}", f"gave no answer: {e}"),
        }
    problem = check(text, sql)
    model = getattr(_answered_by, "model", MODEL)
    result = (
        {"text": text, "model": model}
        if problem is None
        else {
            "text": None,
            "model": model,
            "reason": t(f"không được dùng vì {problem}", f"was not used because {problem}"),
        }
    )
    _cache[key] = result
    return result
