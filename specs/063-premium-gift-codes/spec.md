# Spec 063: Premium access and gift codes
Status: Implemented 2026-11-27 · Approved 2026-11-26 ("Duyệt") · Intent: chat 2026-11-26 ("commit và push lên trước sau đó viết spec"; "Premium
thì mở khóa cái code recommend nữa. 1 Duyệt. Giá ủng hộ sớm là 390k/năm cho 100 người đầu") ·
2026-11-26 ("bài nào phổ biến hay mức độ nâng cao thì premium", "1 tháng hoặc 3 tháng") ·
Author: Claude

## Problem
Everything on Chalkline is free and open. To earn from it later, part of the content must be
Premium, and a learner needs a way to hold Premium for a period. Payment (spec 064) is not
ready, and before taking money the owner wants to see whether people use Premium at all.

## Outcome
Content is marked Free or Premium. A signed-in learner with an active Premium period opens
everything; anyone else opens the Free part and sees, in front of Premium content, what it is
and how to get it. Premium comes from a **gift code** the owner creates: redeeming one grants
or extends Premium by the code's length. Access is checked by the server, not hidden in the
page. The pricing page shows the plans, but its buy buttons wait for spec 064.

## Users and scenarios
- A visitor reads SQL Basic lesson 12, opens the Interviews library and solves Easy problems,
  all without signing in.
- A learner opens SQL Intermediate lesson 1: a Premium screen shows what Premium holds, the
  price, "Redeem a code" and "Sign in" when signed out.
- The owner creates 30 codes of 3 months for a class; each student redeems one and has
  Premium until a date shown in their account.
- A learner with 2 months left redeems a 12-month code: Premium now ends 14 months from today.
- Premium ends: Premium lessons lock again; progress, drafts and passes are kept.

## Acceptance criteria
- [ ] Each course level, lesson, modeling exercise and interview problem is Free or Premium,
      by one list the owner edits; the default split is below.
- [ ] A Premium lesson, exercise or problem is not sent to someone without Premium: the API
      answers 402 with what is needed, and running or grading it is refused the same way.
- [ ] Library pages list Premium items with a lock for those without Premium; nothing else
      about them (content, solutions, hidden tests) leaves the server.
- [ ] Code suggestions in the interview workspace (the problem's tables and columns, and the
      pandas and PySpark API) are Premium. Without Premium the editor works the same, without
      suggestions, and says once that suggestions come with Premium. Lessons keep theirs.
- [ ] Redeeming needs a personal (Google) account. A valid code adds its length to the later
      of today and the current end date; the account shows "Premium until <date>".
- [ ] A code lasts 1 month or 3 months (the owner picks when creating it); it is single-use by
      default, may allow N uses, may expire, and can be disabled.
      A used, expired, disabled or unknown code gives one clear message; 10 failed tries in an
      hour from one account or address are refused for an hour.
- [ ] The owner creates, lists and disables codes with a command on the server, never through
      the public site; each redemption is recorded (code, account, time, new end date).
- [ ] A pricing page shows Free and Premium (prices below), the early-supporter offer with how
      many of the 100 places are left, and a "Redeem a code" form; its pay buttons say
      "coming soon" until spec 064.
- [ ] The shared test account and the owner always have Premium.
- [ ] `make check` and the e2e suite pass; tests cover a lock, a redemption, an extension, an
      expiry and a refused code.

## Default split (owner may change the list)
- Free: SQL Basic (50 lessons), Sandbox, query steps, the other interview problems.
- Premium: SQL Intermediate and Advanced, the Python course, data modeling exercises,
  Python interview problems, code suggestions in the interview workspace, and the
  interview problems that are advanced or popular: every Hard problem, and every Medium one
  in the patterns interviews ask most (window functions, top-N, cohorts and retention,
  churn, gaps and islands, sessions, funnels, RFM, LTV, medians, FIFO, intervals, recursion
  and graphs, dynamic programming). Today that is 87 of 192 Premium, 105 Free.
- Never Premium: the 54 problems copied from DataLemur (decided 2026-11-26); they are
  rewritten as original problems before spec 064 takes money.
- Prices shown (VND): 149,000 / month, 379,000 / 3 months, 990,000 / 12 months;
  students 89,000 / 229,000 / 590,000.
- Early supporters (decided 2026-11-26): 390,000 for 12 months, for the first 100 buyers; the
  count of places left is the server's, and the offer ends at 100 (paid in spec 064).

## Out of scope
- Taking money: VietQR, webhooks, cards (spec 064). Invoices and tax.
- Student verification (the student price only shows until 064).
- Teams, refunds, coupons with a percentage off.

## Decisions that change
- Project intent "free to learn": part of the content becomes Premium.
- Spec 059: an account now also holds a Premium end date and its redemptions.
- 2026-11-13 hosting: the accounts database (now backed up continuously) holds entitlements.

## Open questions
1. ~~The 54 DataLemur problems~~: decided, never Premium; rewritten before spec 064.
2. ~~Interview split~~: decided, advanced (Hard) or popular-pattern Medium problems are Premium.
3. ~~Gift-code lengths~~: decided, 1 month or 3 months.
4. ~~Early-supporter price~~: decided, 390,000 / 12 months for the first 100.
