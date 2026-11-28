# 065: The learner's dashboard and chalk

_Status: live 2026-11-28. Asked by the owner: a GitHub-style activity graph, the streak and
XP, and an earned currency (not a gem: our own) that opens interview hidden tests and answers._

## What the learner sees

- **Home, signed in**: beside the course card, four tiles: day streak (and the best), XP with
  its level and the bar to the next, chalk, problems solved (SQL · Python). Below: a year of
  days (53 weeks, Monday first, five shades), then the chalk panel (how to earn, what it
  opens, the last six things earned).
- A fresh start (nothing done yet) still shows only the invitation: no empty statistics.
- **Interview workspace (SQL and Python)**: "Show answer" and, on a failed hidden test,
  "Show the hidden tests" carry their price. The first click asks once more ("Spend 3 of your
  N chalk?"). Without enough chalk it says how many are needed; signed out, it offers Google
  sign-in. Opening hidden tests re-submits, so their data shows at once in the case view.
- A first correct submit says "+chalk and XP for your first solve".

## Rules

- Earned only on the server, when the server graded a submission correct, once per item:
  interview Easy/Medium/Hard = 20/30/50 XP and 2/3/5 chalk; a lesson exercise (SQL or Python)
  = 1 chalk. A new Google account gets 5 chalk once (the first wallet read).
- Prices: a problem's hidden tests 3, its answer 5. Solving a problem opens both for free.
  The shared account and the owner's emails open everything (as with Premium).
- The balance is never stored: earned minus spent. An unlock is one `BEGIN IMMEDIATE`
  transaction; a double click spends once; never below zero (409 says the cost).
- Premium (spec 063) and chalk are separate: Premium opens a problem, chalk its answer.
- Lesson answers ("Xem đáp án" in the courses) stay free.

## Data

`accounts.sqlite3`: `reward_events (user_id, kind, item, at, xp, chalk)` keyed by
`(user_id, kind, item)`; `reward_unlocks (user_id, item, what, cost, at)` keyed by
`(user_id, item, what)`. The heatmap adds the browser's dated lesson steps
(`sqlstepper.days`) to the server's events, bucketed by the browser's local day.

## API

- `GET /api/rewards`: balance, earned, spent, prices, rates, events, unlocks, `free`.
- `POST /api/rewards/unlock {item, what: hidden|solution}`: 401 signed out, 404 unknown
  problem, 409 not enough chalk.
- `GET /api/interviews/{id}/solution`, `POST /api/python-interviews/solution`: 402
  `{needs: "chalk"}` unless opened. Submits return `earned: true|false` when correct, and the
  hidden tests' data when opened.

## Code

`backend/sqlstepper/rewards.py`, `rewards_api.py`; `frontend/src/learn/Dashboard.tsx`,
`ChalkGate.tsx`, `rewards.ts`, `dashboard.css`. Tests: `backend/tests/test_rewards.py`,
`frontend/src/learn/dashboard.test.ts`, `e2e/learn.spec.ts`.

## Later

Streak bonuses (7, 30 days), spending chalk on hints, a public profile page.
