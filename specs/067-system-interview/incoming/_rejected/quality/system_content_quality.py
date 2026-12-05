"""System Design content (spec 067): quality, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:quality"

NODES = [{
    "id": G,
    "kind": "group",
    "title": vi("quality"),
    "summary": bilingual("Tool roadmap for quality", "Tool roadmap for quality"),
    "reading": bilingual("Learn about quality concepts and patterns", "Learn quality concepts and best practices"),
    "topics": [
        {"level": "Basic", "name": "Introduction", "summary": bilingual("quality overview", "quality overview"), "links": [{"title": "Getting started", "url": "https://docs.example.com/quality", "type": "docs"}]},
        {"level": "Basic", "name": "Setup", "summary": bilingual("Installation and setup", "Installation and configuration"), "links": [{"title": "Setup guide", "url": "https://docs.example.com/quality/setup", "type": "tutorial"}]},
        {"level": "Intermediate", "name": "Core concepts", "summary": bilingual("Core patterns", "Core patterns and concepts"), "links": [{"title": "Concepts", "url": "https://docs.example.com/quality/concepts", "type": "docs"}]},
        {"level": "Intermediate", "name": "Production", "summary": bilingual("Production deployment", "Production deployment"), "links": [{"title": "Deployment", "url": "https://docs.example.com/quality/deploy", "type": "blog"}]},
        {"level": "Advanced", "name": "Optimization", "summary": bilingual("Performance tuning", "Performance optimization"), "links": [{"title": "Tuning", "url": "https://docs.example.com/quality/tuning", "type": "docs"}]},
    ],
}]

QUESTIONS = []
