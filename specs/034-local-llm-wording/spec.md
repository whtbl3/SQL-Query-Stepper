# Spec 034: The purpose in natural words, written by a local model
Status: Implemented · Intent: user request 2026-11-01 ("use a local LLM to translate SQL to
semantics as accurately as possible") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The rules (specs 028–031) are exact but read like a machine; a person would say the same
thing more simply. A model can write naturally but, alone, it gets subtle SQL wrong.

## Outcome
The rules still work out what the query means; a model running on this computer only
rewrites those facts as one or two natural sentences. A check rejects a rewrite that
drops or invents values; then the rules' wording stays.

## Acceptance criteria
- [x] Given a model is reachable on this computer, then the Meaning panel offers
      "Natural wording" (remembered); without one, nothing changes.
- [x] Given it is on, then after a run the rules' purpose shows at once and the model's
      sentence replaces it when ready, labelled as written by that model, with a way
      to see the rules' wording.
- [x] Given the model's sentence leaves out a number or quoted value of the facts, or
      adds a number that is not in them, or is empty, too long or SQL, then it is not
      used and the panel says why in one line.
- [x] The same query asks the model once (the answer is kept); nothing leaves this
      computer; the query, its steps and the rest of the panel do not change.

## Decisions (approved 2026-11-01)
1. Rules give the facts, the model only rewrites them; checked before use.
2. Ollama on this computer (Windows, reached from WSL), qwen2.5-coder:3b by default; on
   this GPU it runs on the CPU (2–5 s per sentence).
