# Plan 063: Premium access and gift codes
From: spec.md (Approved 2026-11-26) · Approved by: owner, 2026-11-26 ("Duyệt")

## The one hard part
Server-side checks mean Premium content must not be in the static build. Today every lesson
body (`virtual:chalkline-content` from `frontend/scripts/content-plugin.mjs`, and the older
`frontend/src/learn/lessons/*.json`) and every modeling exercise (`frontend/src/learn/modeling/*.json`)
is bundled, so anyone can download them from Vercel. The build keeps Free bodies bundled and
leaves Premium bodies out; the API serves them to accounts with Premium.

## Files that change
- New `backend/sqlstepper/premium.py`: the access list (what is Premium), entitlements
  (`premium_until`, redeem, extend), gift codes, redemption log, attempt limits, and a CLI
  (`python -m sqlstepper.premium codes create|list|disable`, `grant`, `status`).
- `backend/sqlstepper/auth.py`: new tables in the accounts database (premium periods, codes,
  redemptions, failed attempts); `Account` gains `premium_until`; the shared account and
  `CHALKLINE_OWNER_EMAILS` always have Premium.
- New `content/access.yaml`: the owner's list. Premium course levels (sql/intermediate,
  sql/advanced, python), modeling, Python interviews, interview suggestions; the interview
  rule (Hard, or Medium in the popular patterns; source datalemur never) with per-problem
  overrides.
- New `backend/sqlstepper/premium_api.py`: `GET /api/premium` (until, offer places left),
  `POST /api/premium/redeem`; `GET /api/content/body/{lesson}` and
  `GET /api/modeling/{slug}` for the bodies left out of the build.
- Checks (402 with `{needs: "premium"}`) in `exercise_api.py`, `quiz_api.py`,
  `python_api.py` (grade, solution, Python interviews), `interview_api.py` (list strips a
  locked problem to id, title, level, topic, `locked`; run and solution refuse it).
- `frontend/scripts/content-plugin.mjs` and `lesson.ts`, `ModelingExercise.tsx`: Premium
  bodies are not emitted; they load from the API, sending the session cookie.
- Frontend: a Premium screen for locked lessons, exercises and problems; locks in the course
  map, practice and interview libraries; "Premium until" and Redeem in the account menu; a
  `/pricing` page (plans, early-supporter places, Redeem, pay buttons "coming soon"); the
  interview workspace passes no suggestions without Premium and says why once.
- `CHALKLINE_PREMIUM=off` turns every check off (rollback switch; default on).

## Order of work
1. Tests first for entitlements and codes (redeem, extend from the later date, single and N
   uses, expiry, disable, rate limit, owner and shared always Premium).
2. `premium.py` + tables + CLI; `access.yaml` and its loader (unit tests for the rule: 87 of
   192 interview problems today, none from datalemur).
3. API checks and the body endpoints, with tests that a locked item returns 402 and leaks no
   text, solution or hidden test.
4. Build split: Premium bodies out of the bundle; a check script fails the build if a Premium
   lesson's text appears in `dist/`.
5. Frontend locks, Premium screen, account menu, Redeem, `/pricing`, suggestions gate.
6. e2e: a signed-out visitor meets a lock; the shared account opens everything; a Google-like
   test account redeems a code and opens a Premium lesson; expiry locks it again.
7. `docs/project-spec.md` and spec 059's notes updated; deploy behind the switch, check, on.

## Risks and rollback
- Breaking lessons with the build change: the dist check and e2e on every lesson route;
  rollback is `CHALKLINE_PREMIUM=off` plus a rebuild that bundles everything again.
- Existing e2e tests open Intermediate lessons signed out: they sign in as the shared account.
- Search engines and the Vercel cache must not hold Premium bodies: the body endpoints send
  `Cache-Control: private, no-store`.
- Losing entitlements: they live in the accounts database, already backed up continuously.

## Proof
- Each acceptance criterion maps to a test in `backend/tests/test_premium.py`,
  `test_premium_api.py`, the dist check, and `frontend/e2e/premium.spec.ts`.
