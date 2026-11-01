# Plan 034: The purpose in natural words, written by a local model
From: spec.md (approved 2026-11-01) · Approved by: koldbreaks@gmail.com

## Design
- `llm.py`: finds Ollama (SQLSTEPPER_OLLAMA_URL, else 127.0.0.1:11434, else the WSL
  default gateway) and the model (SQLSTEPPER_OLLAMA_MODEL, default qwen2.5-coder:3b);
  asks with temperature 0; on a CUDA error asks again on the CPU (SQLSTEPPER_OLLAMA_CPU=1
  forces it); `check` keeps every number and quoted value of the facts, allows no new
  number, rejects empty, too long or SQL text; answers are kept per (query, facts).
- API: `GET /api/llm` (available, model), `POST /api/meaning/natural` {sql} → {text |
  null, model, reason}; the facts are the rules' purpose (or summary) and CTE texts.
- Frontend: a "Natural wording" switch in the Meaning panel (remembered, shown only with
  a model); after a run the rules' purpose shows, then the model's sentence with a note
  and a link to the rules' wording; a rejected sentence says why.
- Browser tests run the server with no model and fake its answers.

## Proof
- `test_llm.py` (the check, digits in names, one call per query, no model); e2e with a
  faked model; tried on the examples with the real model: 6 of 7 pass (the recursive CTE
  is rejected for leaving out a value), 2–5 s each on the CPU.
