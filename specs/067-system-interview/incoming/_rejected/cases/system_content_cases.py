"""System Design content (spec 067): cases."""

from system_content import bilingual, vi

G = "area:cases"

def P(slug: str) -> str:
    return f"{G}/{slug}"

NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("cases"),
        "summary": bilingual("Topics for cases", "cases topics"),
        "reading": bilingual("Content for cases", "Content for cases"),
        "subgroups": [
            {"label": bilingual("Group 1", "Group 1"), "items": ["topic-1"]},
        ],
        "sources": [
            {"title": "Docs", "url": "https://docs.example.com/cases", "note": "Reference"},
        ],
    },
    {
        "id": P("topic-1"),
        "kind": "pattern",
        "group": G,
        "title": vi("Topic 1"),
        "summary": bilingual("Topic 1 summary", "Topic 1 summary"),
        "reading": bilingual("Topic 1 content", "Topic 1 content"),
        "sources": [
            {"title": "Docs", "url": "https://docs.example.com/cases/topic1", "note": "Reference"},
        ],
    },
]

QUESTIONS = []
