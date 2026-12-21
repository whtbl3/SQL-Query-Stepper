"""System Design content (spec 067): warehouse, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:warehouse"

NODES = [{
    "id": G,
    "kind": "group",
    "title": vi("warehouse"),
    "summary": bilingual("Tool roadmap for warehouse", "Tool roadmap for warehouse"),
    "reading": bilingual("Learn about warehouse concepts and patterns", "Learn warehouse concepts and best practices"),
    "topics": [
        {"level": "Basic", "name": "Introduction", "summary": bilingual("warehouse overview", "warehouse overview"), "links": [{"title": "Getting started", "url": "https://docs.example.com/warehouse", "type": "docs"}]},
        {"level": "Basic", "name": "Setup", "summary": bilingual("Installation and setup", "Installation and configuration"), "links": [{"title": "Setup guide", "url": "https://docs.example.com/warehouse/setup", "type": "tutorial"}]},
        {"level": "Intermediate", "name": "Core concepts", "summary": bilingual("Core patterns", "Core patterns and concepts"), "links": [{"title": "Concepts", "url": "https://docs.example.com/warehouse/concepts", "type": "docs"}]},
        {"level": "Intermediate", "name": "Production", "summary": bilingual("Production deployment", "Production deployment"), "links": [{"title": "Deployment", "url": "https://docs.example.com/warehouse/deploy", "type": "blog"}]},
        {"level": "Advanced", "name": "Optimization", "summary": bilingual("Performance tuning", "Performance optimization"), "links": [{"title": "Tuning", "url": "https://docs.example.com/warehouse/tuning", "type": "docs"}]},
    ],
}]

QUESTIONS = []
