# Tasks 063: Premium access and gift codes

- [x] T1 Tests: entitlements and gift codes (`backend/tests/test_premium.py`), failing first.
- [x] T2 Accounts database: premium periods, gift codes, redemptions, failed attempts.
- [x] T3 `premium.py`: premium_until, redeem (extend from the later of today and the end),
      codes of 1 or 3 months, N uses, expiry, disable, 10 failures an hour, log.
- [x] T4 CLI: codes create / list / disable, grant, status; owner emails and the shared account.
- [x] T5 `content/access.yaml` + loader; unit test of the interview rule (87 of 192 today,
      no datalemur problem Premium).
- [x] T6 API: `GET /api/premium`, `POST /api/premium/redeem`, body endpoints with
      `Cache-Control: private, no-store`.
- [x] T7 402 checks in exercise, quiz, Python, Python interviews and interview APIs; locked
      interview problems listed without their text, solution or tests.
- [x] T8 Build split: Premium lesson and modeling bodies out of the bundle, loaded from the
      API; dist check script fails on any Premium text in `dist/`.
- [x] T9 Frontend: Premium screen, library and course-map locks, account "Premium until",
      Redeem form.
- [x] T10 `/pricing` page: plans, student prices, early-supporter places left, Redeem,
      pay buttons "coming soon".
- [x] T11 Interview workspace: suggestions only with Premium, one note why.
- [x] T12 e2e `premium.spec.ts`; existing e2e adjusted to sign in where they open Premium.
- [x] T13 `CHALKLINE_PREMIUM=off` switch; docs/project-spec.md; deployed off → checked → on (2026-11-27).
