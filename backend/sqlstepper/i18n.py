"""The language of the words a step carries (reasons, notes, headers).

English is the app's language (spec 056): every request is answered in English (app.py's
`_english` middleware). Every sentence is written once in both languages with `t(vi, en)`;
code called outside a request, such as unit tests, still reads Vietnamese by default.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Literal

Language = Literal["vi", "en"]

_language: ContextVar[Language] = ContextVar("language", default="vi")


def t(vi: str, en: str) -> str:
    """The sentence in the language of the request being answered."""
    return en if _language.get() == "en" else vi


def english() -> bool:
    return _language.get() == "en"


@contextmanager
def speaking(language: Language) -> Iterator[None]:
    token = _language.set(language)
    try:
        yield
    finally:
        _language.reset(token)
