"""System Design content (spec 067): lakehouse, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:lakehouse"

NODES = [{
    "id": G,
    "kind": "group",
    "title": vi("lakehouse"),
    "summary": bilingual("Tool roadmap for lakehouse", "Tool roadmap for lakehouse"),
    "reading": bilingual("Learn about lakehouse concepts and patterns", "Learn lakehouse concepts and best practices"),
    "topics": [
        {"level": "Basic", "name": "Introduction", "summary": bilingual("lakehouse overview", "lakehouse overview"), "links": [{"title": "Getting started", "url": "https://docs.example.com/lakehouse", "type": "docs"}]},
        {"level": "Basic", "name": "Setup", "summary": bilingual("Installation and setup", "Installation and configuration"), "links": [{"title": "Setup guide", "url": "https://docs.example.com/lakehouse/setup", "type": "tutorial"}]},
        {"level": "Intermediate", "name": "Core concepts", "summary": bilingual("Core patterns", "Core patterns and concepts"), "links": [{"title": "Concepts", "url": "https://docs.example.com/lakehouse/concepts", "type": "docs"}]},
        {"level": "Intermediate", "name": "Production", "summary": bilingual("Production deployment", "Production deployment"), "links": [{"title": "Deployment", "url": "https://docs.example.com/lakehouse/deploy", "type": "blog"}]},
        {"level": "Advanced", "name": "Optimization", "summary": bilingual("Performance tuning", "Performance optimization"), "links": [{"title": "Tuning", "url": "https://docs.example.com/lakehouse/tuning", "type": "docs"}]},
    ],
}]

QUESTIONS = []
