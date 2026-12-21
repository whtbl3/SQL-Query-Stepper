"""System Design content (spec 067): serving."""

from system_content import bilingual, vi

G = "area:serving"

def P(slug: str) -> str:
    return f"{G}/{slug}"

NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("serving"),
        "summary": bilingual("Topics for serving", "serving topics"),
        "reading": bilingual("Content for serving", "Content for serving"),
        "subgroups": [
            {"label": bilingual("Group 1", "Group 1"), "items": ["topic-1"]},
        ],
        "sources": [
            {"title": "Docs", "url": "https://docs.example.com/serving", "note": "Reference"},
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
            {"title": "Docs", "url": "https://docs.example.com/serving/topic1", "note": "Reference"},
        ],
    },
]

QUESTIONS = []
