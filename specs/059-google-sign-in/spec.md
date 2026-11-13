# Spec 059: Sign in with Google, lasting sessions, progress per account
Status: Implemented · Intent: chat 2026-11-13 ("Duyệt": Google sign-in as proposed) · Author: Claude

## Problem
Everyone shares one account (spec 043). Sessions live in the process's memory, so every
deploy signs everyone out, and progress lives in one browser only.

## Outcome
A learner signs in with their Google account. Sessions are kept in a small SQLite file, so a
restart keeps them. A Google account's progress (steps done and skipped, the day each was
done, the interviews passed) is kept on the server too and merged into any browser it
signs in on. The shared account stays, for the owner and for tests.

## Acceptance criteria
- [x] `GET /api/auth/providers` says whether Google is set up
      (`CHALKLINE_GOOGLE_CLIENT_ID`, `CHALKLINE_GOOGLE_CLIENT_SECRET`, `CHALKLINE_PUBLIC_URL`).
- [x] `GET /api/auth/google/start?next=` sends the browser to Google with a random state and
      PKCE (S256), kept in an HTTP-only cookie for 10 minutes. `next` must be a path on this
      site; anything else becomes `/`.
- [x] `GET /api/auth/google/callback` checks the state, exchanges the code with Google, and
      checks the ID token's issuer, audience and expiry. It opens a 30-day session and returns
      to `next`. A failure returns to `/?signin=failed` and signs nothing in.
- [x] Sessions (shared and Google) are stored hashed in SQLite (`CHALKLINE_ACCOUNTS_DB`,
      default `.local/accounts.sqlite3`) and survive a restart. Signing out deletes the session.
      The shared account's cookie still ends with the browser session.
- [x] `GET /api/session` returns `{name, personal}`. Only a personal (Google) account has
      `GET/PUT /api/progress`; it keeps known keys only, at most 256 KB.
- [x] The sign-in screen shows "Continue with Google" when it is set up, above the shared
      account's form. Signing in merges the browser's progress with the account's (union of
      steps, the earliest day), and every later change is saved to the account.
- [x] `make check` passes, and so does the e2e suite.

## Decisions that change
- Spec 043: sessions no longer end on a restart; a Google account is a second way in.
- 2026-11-13 ("đăng nhập thì mới cho lưu tiến trình học"): progress is kept only for someone
  signed in. Signed out, lessons that need no sign-in still open and work, but no step is
  marked done or opened last, no interview pass is kept, and progress already in the browser
  is not shown until someone signs in.
- 2026-11-13: the sign-in screen is one box (brand, name and password, then "or continue
  with" Google). From the bar it opens as a dialog over the page (×, Escape or a click
  outside close it); in front of a locked lesson it stands on its own.
