"""PostgreSQL TO_CHAR / TO_DATE patterns that sqlglot does not translate to DuckDB's strftime.

Without these, TO_CHAR(d, 'Mon-YYYY') came out as STRFTIME(d, 'Mon-%Y'): the month name
was printed literally as "Mon" (2026-11-26). Imported once by the modules that translate
learners' PostgreSQL; importing it again changes nothing.
"""

from sqlglot.dialects.postgres import Postgres
from sqlglot.trie import new_trie

EXTRA = {
    "Mon": "%b",  # Jan
    "Month": "%B",  # January (PostgreSQL pads it to 9 characters; FMMonth does not)
    "FMMonth": "%B",
    "Dy": "%a",  # Mon
    "Day": "%A",  # Monday
    "FMDay": "%A",
    "HH": "%I",
    "AM": "%p",
    "PM": "%p",
}
Postgres.TIME_MAPPING = {**Postgres.TIME_MAPPING, **EXTRA}
Postgres.TIME_TRIE = new_trie(Postgres.TIME_MAPPING)
