# Spec 058: Remove the Meaning panel and the model's wording
Status: Implemented · Intent: chat 2026-11-12 ("gỡ luôn": the explanation panel is no longer used) · Author: Claude

## Problem
The Meaning panel (specs 028–038) showed only beside the old-style lessons. The lessons are
now file lessons, which do not use it, so the panel, its step sentences, its purpose and the
model that worded it are code nobody sees. Keeping them makes the app larger, keeps an API
key in the setup, and keeps an endpoint that calls an outside service.

## Outcome
The panel and everything only it used are gone. The query's summary (`query_meaning`) stays,
because the answer's explanation in a lesson ("Show solution", `solution_text.py`) opens
with it.

## Acceptance criteria
- [x] The frontend has no Meaning panel and no natural wording: `Meaning.tsx`, its CSS, the
      `llmStatus` and `naturalMeaning` calls, and the natural-wording settings are removed.
      Under the Sandbox editor only a query's error is shown, as before.
- [x] The backend has no `GET /api/llm` and no `POST /api/meaning/natural`. `llm.py` and
      `narrative.py` are deleted, and so is the gate that let only signed-in users call the
      model.
- [x] `/api/steps` no longer returns `meaning`, and a step no longer has a `meaning`
      sentence.
- [x] `meaning.py` keeps only the summary and the CTE texts.
- [x] `.env.example`, the README and the Playwright server no longer name a model key.
- [x] `make check` passes, and so does the e2e suite.

## Decisions that change
- Specs 028 (step sentences and the panel), 030, 031, 034–036 and 038 are removed; the split
  of spec 037 stays, for the error under the editor. Spec 029 (a
  column named with its table) still applies to the summary.
