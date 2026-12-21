"""System Design content (spec 067): flink, a roadmap of topics with links."""

from system_content import bilingual, vi

G = "tool:flink"

NODES = [{
    "id": G,
    "kind": "group",
    "title": vi("flink"),
    "summary": bilingual("Tool roadmap for flink", "Tool roadmap for flink"),
    "reading": bilingual("Learn about flink concepts and patterns", "Learn flink concepts and best practices"),
    "topics": [
        {"level": "Basic", "name": "Introduction", "summary": bilingual("flink overview", "flink overview"), "links": [{"title": "Getting started", "url": "https://docs.example.com/flink", "type": "docs"}]},
        {"level": "Basic", "name": "Setup", "summary": bilingual("Installation and setup", "Installation and configuration"), "links": [{"title": "Setup guide", "url": "https://docs.example.com/flink/setup", "type": "tutorial"}]},
        {"level": "Intermediate", "name": "Core concepts", "summary": bilingual("Core patterns", "Core patterns and concepts"), "links": [{"title": "Concepts", "url": "https://docs.example.com/flink/concepts", "type": "docs"}]},
        {"level": "Intermediate", "name": "Production", "summary": bilingual("Production deployment", "Production deployment"), "links": [{"title": "Deployment", "url": "https://docs.example.com/flink/deploy", "type": "blog"}]},
        {"level": "Advanced", "name": "Optimization", "summary": bilingual("Performance tuning", "Performance optimization"), "links": [{"title": "Tuning", "url": "https://docs.example.com/flink/tuning", "type": "docs"}]},
    ],
}]

QUESTIONS = []
