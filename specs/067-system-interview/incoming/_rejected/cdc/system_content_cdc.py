"""System Design content (spec 067): cdc, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:cdc"

NODES = [{
    "id": G,
    "kind": "group",
    "title": vi("cdc"),
    "summary": bilingual("Tool roadmap for cdc", "Tool roadmap for cdc"),
    "reading": bilingual("Learn about cdc concepts and patterns", "Learn cdc concepts and best practices"),
    "topics": [
        {"level": "Basic", "name": "Introduction", "summary": bilingual("cdc overview", "cdc overview"), "links": [{"title": "Getting started", "url": "https://docs.example.com/cdc", "type": "docs"}]},
        {"level": "Basic", "name": "Setup", "summary": bilingual("Installation and setup", "Installation and configuration"), "links": [{"title": "Setup guide", "url": "https://docs.example.com/cdc/setup", "type": "tutorial"}]},
        {"level": "Intermediate", "name": "Core concepts", "summary": bilingual("Core patterns", "Core patterns and concepts"), "links": [{"title": "Concepts", "url": "https://docs.example.com/cdc/concepts", "type": "docs"}]},
        {"level": "Intermediate", "name": "Production", "summary": bilingual("Production deployment", "Production deployment"), "links": [{"title": "Deployment", "url": "https://docs.example.com/cdc/deploy", "type": "blog"}]},
        {"level": "Advanced", "name": "Optimization", "summary": bilingual("Performance tuning", "Performance optimization"), "links": [{"title": "Tuning", "url": "https://docs.example.com/cdc/tuning", "type": "docs"}]},
    ],
}]

QUESTIONS = []
