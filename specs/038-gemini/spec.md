# Spec 038: The purpose from a hosted model (Gemini free tier)
Status: Implemented · Intent: user request 2026-11-03 (Ollama removed as too heavy; call
an outside API, free, Gemini) · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Acceptance criteria
- [x] With an API key set on the server, the Natural wording of specs 034-037 is written
      by Gemini (gemini-3.8-flash, free tier, little thinking); without a key the app is
      unchanged and the switch is hidden.
- [x] Any OpenAI-compatible chat completions API works by changing the URL, model and key
      in the environment; the key is never in the repository nor sent to the page.
- [x] A used-up free quota (429) says so ("try again later") and is asked again next run;
      a refused key says so.
- [x] Only the SQL and its key facts are sent, never the tables' rows; the panel's switch
      says so.
- [x] `make dev` reads a git-ignored .env if there is one; .env.example shows the keys.
- [x] Models are tried in order (default gemini-3.8-flash, then gemini-3.5-flash-lite):
      a busy (503) or out-of-quota (429) model hands over to the next; the note names the
      model that wrote the sentence; the service's own short reason is shown otherwise.

## Tried with the real service (2026-11-03)
- gemini-3.8-flash answered 503 / 429 at the time; gemini-3.5-flash-lite wrote all 16
  example purposes (8 English, 8 Vietnamese), each passing the check, 1-3 s each.
