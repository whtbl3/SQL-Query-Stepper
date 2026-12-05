"""System Design content (spec 067): platform."""

from system_content import bilingual, vi

G = "area:platform"

def P(slug: str) -> str:
    return f"{G}/{slug}"

NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("platform"),
        "summary": bilingual("Topics for platform", "platform topics"),
        "reading": bilingual("Content for platform", "Content for platform"),
        "subgroups": [
            {"label": bilingual("Group 1", "Group 1"), "items": ["topic-1"]},
        ],
        "sources": [
            {"title": "Docs", "url": "https://docs.example.com/platform", "note": "Reference"},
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
            {"title": "Docs", "url": "https://docs.example.com/platform/topic1", "note": "Reference"},
        ],
    },
]

QUESTIONS = []
