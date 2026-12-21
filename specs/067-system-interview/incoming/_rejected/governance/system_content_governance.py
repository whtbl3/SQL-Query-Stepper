"""System Design content (spec 067): governance, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:governance"

NODES = [{
    "id": G,
    "kind": "group",
    "title": vi("governance"),
    "summary": bilingual("Tool roadmap for governance", "Tool roadmap for governance"),
    "reading": bilingual("Learn about governance concepts and patterns", "Learn governance concepts and best practices"),
    "topics": [
        {"level": "Basic", "name": "Introduction", "summary": bilingual("governance overview", "governance overview"), "links": [{"title": "Getting started", "url": "https://docs.example.com/governance", "type": "docs"}]},
        {"level": "Basic", "name": "Setup", "summary": bilingual("Installation and setup", "Installation and configuration"), "links": [{"title": "Setup guide", "url": "https://docs.example.com/governance/setup", "type": "tutorial"}]},
        {"level": "Intermediate", "name": "Core concepts", "summary": bilingual("Core patterns", "Core patterns and concepts"), "links": [{"title": "Concepts", "url": "https://docs.example.com/governance/concepts", "type": "docs"}]},
        {"level": "Intermediate", "name": "Production", "summary": bilingual("Production deployment", "Production deployment"), "links": [{"title": "Deployment", "url": "https://docs.example.com/governance/deploy", "type": "blog"}]},
        {"level": "Advanced", "name": "Optimization", "summary": bilingual("Performance tuning", "Performance optimization"), "links": [{"title": "Tuning", "url": "https://docs.example.com/governance/tuning", "type": "docs"}]},
    ],
}]

QUESTIONS = []
