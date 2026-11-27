# Prompt: collecting problem ideas (2026-11-27)

Give this to a crawling agent. It gathers IDEAS only; Chalkline writes every problem itself
(own wording, tables, data, hidden tests, answers). Send the JSONL back to Claude to build.

Library at the time of writing: SQL 192 (Easy 36; thin: Sessions 1, Data quality 2,
Funnel 2, Product analytics 2, Recursive CTE 2, Pivot 3, Date & time 9). Python 35 (no Hard;
no heap, linked list, tree, graph, greedy, bit, prefix sum, design). Data modeling 43
(Easy 10; thin: Relationships 4, Schema Evolution 4, Data Vault 4).

````text
You are collecting PROBLEM IDEAS (not problem text) for an original interview-practice site.
Work only from public, freely visible pages. Skip anything behind a login, paywall or
"premium" lock, and follow each site's robots.txt and terms. Do not copy statements,
tables, sample data, schemas or solutions. Describe each problem IN YOUR OWN WORDS, briefly.

Sources (any of): LeetCode (Database + Algorithms lists), HackerRank (SQL, Python, Problem
Solving), DataLemur (free questions), StrataScratch (free), Codewars, InterviewQuery,
public data-modeling interview guides and blog posts (Kimball-style design questions,
"design the schema for X" interview write-ups), public "common SQL / Python interview
questions" lists.

TARGETS
A) SQL problems: 60 ideas.
   - Easy level: at least 20
   - Topics we lack: sessionization, funnel conversion, product analytics (DAU/WAU/MAU,
     stickiness, activation), data quality (duplicates, orphans, invalid values), recursive
     CTE (hierarchies, paths), pivot/unpivot, date & time (calendar gaps, business days,
     month-over-month, time zones), A/B test metrics, attribution, inventory/balances
   - Each idea must be answerable with plain SQL over 1–3 small tables.
B) Python problems (function-shaped, like LeetCode): 50 ideas.
   - Hard level: at least 10
   - Topics we lack: heap / top-k, linked list (as Python lists or simple classes), binary
     tree (given as a list in level order), graph BFS/DFS, topological sort, union-find,
     greedy, intervals, prefix sums, bit manipulation, matrix, string parsing, simple
     design (LRU cache, rate limiter as a function over a list of events)
   - Inputs and the return value must be plain JSON-like values (int, str, list, dict).
C) Data modeling problems ("design the schema for this business"): 30 ideas.
   - Easy level: at least 8
   - Categories: dimensional (star/snowflake, facts and dimensions, grain), normalization
     (1NF–3NF/BCNF), denormalization (read-optimized tables, OBT, dashboards), relationships
     (many-to-many, self-references, polymorphic links), event modeling (clickstream, logs,
     IoT), temporal / SCD (type 1/2/6, bitemporal, effective dating), schema evolution
     (adding fields, splitting tables, backward compatibility), data vault (hubs, links,
     satellites). Favour the thin ones: relationships, schema evolution, data vault.
   - Varied business domains: e-commerce, banking, healthcare, logistics, SaaS billing,
     ride-sharing, education, streaming, gaming, HR, real estate, airlines, marketplaces.

OUTPUT: one JSON object per line (JSONL), nothing else. Common fields:
{
  "kind": "sql" | "python" | "modeling",
  "source_url": "page where you saw the idea",
  "source_title": "title on that site",
  "difficulty": "Easy" | "Medium" | "Hard",
  "topic": "e.g. Window functions / Sessions / Heap / Data Vault",
  "pattern": "the technique in a few words",
  "idea": "1–3 sentences in your own words: what is asked, without the site's wording",
  "edge_cases": ["ties", "empty input", "NULLs", "..."],
  "why_interviewers_ask": "one sentence"
}
Extra fields by kind:
- sql:      "tables": "names and columns with types, invented generically,
                       e.g. events(user_id int, event_time timestamp, event_type text)"
- python:   "signature": "e.g. def top_k_frequent(nums: list[int], k: int) -> list[int]"
- modeling: "domain": "e.g. ride-sharing",
            "business_questions": ["3–5 questions the model must answer, own words"],
            "constraints": ["volume, latency, history or privacy needs, own words"],
            "key_entities": ["the main things to model, e.g. rider, driver, trip, payment"],
            "key_relationships": ["e.g. trip many-to-one driver", "..."],
            "grain_or_history": "the grain of the fact table, or how history is kept",
            "traps": ["common mistakes, e.g. storing price on the order line only once"]

Quality rules:
- No two ideas with the same pattern + topic (vary them); vary the business domains.
- No problem that needs a vendor-only function or a huge dataset.
- If unsure about difficulty, use the source's label.
- Stop at the targets; do not pad with near-duplicates.
````
