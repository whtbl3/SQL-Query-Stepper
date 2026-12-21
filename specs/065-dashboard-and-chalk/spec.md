# 065: The learner's dashboard and chalk

_Status: live 2026-11-28. Asked by the owner: a GitHub-style activity graph, the streak and
XP, and an earned currency (not a gem: our own) that opens interview hidden tests and answers._

## What the learner sees

- **Home, signed in**: beside the course card, four tiles: day streak (and the best), XP with
  its level and the bar to the next, chalk, problems solved (SQL · Python).
- A fresh start (nothing done yet) still shows only the invitation: no empty statistics.
- **The bar (2026-11-28)**: signed in, an avatar (the initial) replaces "Sign out"; its menu
  shows the name and chalk, then Profile, My learning, Sign out.
- **Profile, `#/profile` (2026-11-28)**: name, email, "Learning since", the chalk balance;
  then **Skills**, a player's attribute chart (owner: "like in football"): six areas rated
  0–99 and an Overall (their mean); then the four tiles, the year of days, chalk, and what
  chalk opened. The year of days: 53 weeks, Monday first, five shades. Home keeps the course
  card and the tiles; the year of days moved here.
- **Interview workspace (SQL and Python)**: "Show answer" and, on a failed hidden test,
  "Show the hidden tests" carry their price. The first click asks once more ("Spend 3 of your
  N chalk?"). Without enough chalk it says how many are needed; signed out, it offers Google
  sign-in. Opening hidden tests re-submits, so their data shows at once in the case view.
- A first correct submit says "+chalk and XP for your first solve".

## Skills (0–99 each, revised 2026-11-28: by skill, not by course)

- SQL: the SQL courses (half) and SQL interview problems solved in a SQL engine (half).
- Python: the Python courses (half) and the Python interview problems (half).
- pandas, PySpark: SQL interview problems solved with that tool (the server remembers the
  tool of each correct submit as a `skill` event, `pandas:<id>`).
- Data modeling: exercises whose draft passed every check (the browser reports it to
  `POST /api/rewards/modeling`; XP 30, never chalk, as the server cannot vouch for it).
- Consistency: active days in the last 4 weeks; 20 is full marks.
- Problems weigh Easy 1 / Medium 2 / Hard 3 against the whole library, under a square root.

## Modeling answers (2026-11-28)

A modeling exercise's editorial, reference schema and alternatives cost 5 chalk too. The
browser grades a draft with `fair` (the rules the reference meets, by position), worked out
at build time by `frontend/scripts/modeling-fair.ts`; the server leaves the answer out
(`solution_locked`) until chalk opens `modeling-<slug>`. The vitest suite fails while a
file's `fair` is stale and proves a draft grades the same without the answer.

## Rules

- Kept by the owner (2026-11-28): the 5 welcome chalk, so a new account can buy one answer
  before its first solve.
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

- `GET /api/rewards`: balance, earned, spent, prices, rates, events, unlocks, `free`,
  `profile` (the viewer's own name, email, first sign-in), `interviews` (by area and
  difficulty: the library's size and what the viewer solved).
- `POST /api/rewards/unlock {item, what: hidden|solution}`: 401 signed out, 404 unknown
  problem, 409 not enough chalk.
- `GET /api/interviews/{id}/solution`, `POST /api/python-interviews/solution`: 402
  `{needs: "chalk"}` unless opened. Submits return `earned: true|false` when correct, and the
  hidden tests' data when opened.

## Code

`backend/sqlstepper/rewards.py`, `rewards_api.py`; `frontend/src/learn/Dashboard.tsx`,
`ChalkGate.tsx`, `SkillRadar.tsx`, `rewards.ts`, `dashboard.css`; the avatar menu in
`LearnBar.tsx`. Tests: `backend/tests/test_rewards.py`,
`frontend/src/learn/dashboard.test.ts`, `e2e/learn.spec.ts`.

## Later

Streak bonuses (7, 30 days), spending chalk on hints, a public profile page.
