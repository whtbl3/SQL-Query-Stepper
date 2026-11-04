# Plan 043: Sign-in and My Activity
From: spec.md (Approved 2026-11-04) · Approved by: the author, 2026-11-04

## Files that change
- Backend: new `sqlstepper/auth.py` (credentials from `STEPWISE_USER` / `STEPWISE_PASSWORD`,
  admin / admin by default; in-memory sessions); `sqlstepper/app.py` (`POST/GET/DELETE
  /api/session`, an HTTP-only same-site session cookie for the browser session, a middleware
  that refuses other `/api/*` without a session); new `tests/test_session.py`; a `signed_in`
  helper in `tests/conftest.py` used by the five TestClient fixtures; `.env.example`.
- Frontend: `api.ts` (sign in / out / session; a `stepwise:signed-out` event on 401); new
  `learn/session.ts` (useSession), `learn/SignIn.tsx`; `Shell.tsx` (the gate, sandbox
  included); `learn/LearnBar.tsx` (Sign out); new `learn/activity.ts` (+ test: XP rule,
  streak, the days of finished steps in `sqlstepper.days`); `learn/progress.ts` (records the
  day a step is newly done); `learn/Home.tsx` + `learn.css` (ActivityCard beside the course
  card).
- e2e: `global-setup.ts` signs in once (storageState); `auth.spec.ts`; an activity case.
- Docs: `docs/intent.md`, `docs/project-spec.md`, `docs/roadmap.md`.

## Departure from the first plan
A readable `stepwise_user` cookie (the name only, no proof) is set beside the HTTP-only
session, so the page opens signed in at once instead of waiting for the server; the server
is still asked, and the API trusts only the session cookie. Without it a screen waited on a
round trip, and a lesson opened and left at once was never recorded.

## Order of work
1. Backend auth, session tests, conftest helper. 2. Frontend session, sign-in screen, gate,
sign out, e2e setup and auth spec. 3. Activity: rule and streak with tests, day recording,
the card, e2e case. 4. Docs; `make check`, `make e2e`; merge.

## Risks and rollback
Every API and browser test needs a session (conftest helper, Playwright storageState; a miss
fails loudly with 401). Sessions are in memory: a server restart signs out (fine for one
local user). Rollback: revert the merge commit; the stored progress shape is unchanged.

## Proof
| Criterion | Test |
|---|---|
| no session → sign-in screen | `auth.spec` (`/`, `/sandbox`); `test_session` (API 401) |
| admin / admin → Home | `auth.spec`; `test_session` |
| wrong name or password → error | `auth.spec`; `test_session` |
| sign out → refused until signed in | `auth.spec`; `test_session` |
| streak 3 days; 0 after a gap | `activity.test.ts` |
| XP by the rule, rises | `activity.test.ts`; e2e activity case |
| old progress: XP counts, streak 0 | `activity.test.ts` |
| fresh start: no activity card | e2e Home fresh start |
