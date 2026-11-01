"""The purpose in natural words, written by a model on this computer (spec 034).

The rules (meaning.py, narrative.py) say what the query means; a local model (Ollama)
only rewrites those facts as one or two plain sentences. A rewrite is used only when it
keeps every number and quoted value of the facts and adds no number of its own; else the
rules' wording stays. Nothing leaves this computer: Ollama runs here (from WSL, the
Windows host is reached through the default gateway).
"""

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

MODEL = os.environ.get("SQLSTEPPER_OLLAMA_MODEL", "qwen2.5-coder:3b")
MAX_CHARS = 700

# Per language (spec 035): the same task and rules; the facts stay in English.
PROMPTS = {
    "en": """Rewrite the facts below about a SQL query as one or two plain English \
sentences saying what the query returns.
Rules: use only the facts; keep every number and quoted value; do not add anything; no \
SQL; no preamble.

SQL:
{sql}

Facts:
{facts}

Sentence:""",
    "vi": """Viết lại các dữ kiện dưới đây về một câu truy vấn SQL thành một hoặc hai câu \
tiếng Việt tự nhiên, nói câu truy vấn trả về gì.
Quy tắc: chỉ dùng các dữ kiện; giữ nguyên tên bảng, tên cột, mọi con số và giá trị trong \
dấu nháy; không thêm gì; không viết SQL; không mở đầu.

SQL:
{sql}

Dữ kiện:
{facts}

Câu tiếng Việt:""",
}
PROMPT = PROMPTS["en"]

_url: str | None = None
_cpu_only = os.environ.get("SQLSTEPPER_OLLAMA_CPU") == "1"
_cache: dict[tuple[str, str, str], dict[str, Any]] = {}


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
_NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?!\w|\.\d)")
_QUOTED = re.compile(r"'([^']*)'")


def check(text: str, facts: str, sql: str) -> str | None:
    """Why a rewrite cannot be used, or None: it must keep every number and quoted value
    of the facts and add no number that is in neither the facts nor the query."""
    if not text:
        return "the model wrote nothing"
    if len(text) > MAX_CHARS:
        return "the model's text was too long"
    if re.search(r"\b(SELECT|FROM|WHERE|GROUP BY)\b", text):
        return "the model wrote SQL"
    lower = text.lower()
    for value in _QUOTED.findall(facts):
        if value and value.lower() not in lower:
            return f"it left out '{value}'"
    written = {float(n) for n in _NUMBER.findall(text)}
    known = {float(n) for n in _NUMBER.findall(facts + " " + sql)}
    for n in _NUMBER.findall(facts.replace("`", " ")):
        if float(n) not in written and not _in_name(n, facts):
            return f"it left out {n}"
    extra = sorted(written - known)
    if extra:
        return f"it added {extra[0]:g}, which is not in the query"
    return None


def _in_name(number: str, facts: str) -> bool:
    """A digit inside a column name (`o1.amount`) is not a value to keep."""
    return any(number in name for name in re.findall(r"`([^`]*)`", facts))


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


def natural(sql: str, facts: str, language: str = "en") -> dict[str, Any]:
    """{text, model} when the rewrite passes the check; {text: None, reason} otherwise.
    `language` "en" or "vi" (spec 035): the language the model writes in."""
    key = (sql, facts, language)
    if key in _cache:
        return _cache[key]
    try:
        prompt = PROMPTS.get(language, PROMPTS["en"])
        text = _clean(_generate(prompt.format(sql=sql, facts=facts)))
    except (ConnectionError, OSError, ValueError) as e:
        return {"text": None, "model": MODEL, "reason": f"the local model did not answer ({e})"}
    problem = check(text, facts, sql)
    result = (
        {"text": text, "model": MODEL}
        if problem is None
        else {"text": None, "model": MODEL, "reason": f"not used: {problem}"}
    )
    _cache[key] = result
    return result
