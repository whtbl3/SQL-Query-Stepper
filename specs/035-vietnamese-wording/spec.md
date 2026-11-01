# Spec 035: The local model's wording in Vietnamese
Status: Implemented · Intent: user request 2026-11-01 ("add Vietnamese, only for the
LLM") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Acceptance criteria
- [x] With Natural wording on, an EN / VI switch (remembered) chooses the language the
      local model writes the purpose in; the rules, the steps and the rest of the
      interface stay in English.
- [x] The Vietnamese sentence passes the same check (every number and quoted value kept,
      none added); an opening like "Dựa trên dữ kiện, …" is cut.
- [x] Each query and language asks the model once.

## Found on the way
- Asking for the wording while the steps were built ran two calls on the one DuckDB
  connection ("connection is busy"); every use of the connection now takes a lock, the
  model is asked outside it.
