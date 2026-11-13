# Spec 057: The query's meaning and purpose in English
Status: Implemented · Intent: chat 2026-11-12 ("làm dần luôn đi", after spec 056) · Author: Claude

> Spec 058 later removed `narrative.py` and `llm.py`; the summary and the solution text remain.

## Problem
The Stepper's summary, CTE texts and purpose (backend `meaning.py`, `narrative.py`,
`solution_text.py`, and the rule check of `llm.py`) are built from Vietnamese phrases only.
The rest of the app now speaks English (spec 056), so these sentences are the last
Vietnamese the interface shows besides course content.

## Outcome
Every phrase those modules build has an English half, written with `t(vi, en)` as the step
reasons are, so a request (English, spec 056) gets English sentences and the Vietnamese
ones stay for code that asks for them.

## Acceptance criteria
- [x] With English spoken, `query_meaning`, `narrate`, the solution text and the model's
      rule check produce no Vietnamese for the queries the backend tests use.
- [x] The existing tests of these modules, which read the Vietnamese half, still pass.
- [x] English tests cover the summary, the purpose and the solution text of a JOIN with
      GROUP BY, a WHERE with IN and LIKE, a window function and a CTE.

## Out of scope
- Rewording the sentences' meaning; only their language changes.
- The local model's own wording (spec 034), which already takes a language.
