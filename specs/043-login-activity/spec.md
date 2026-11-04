# Spec 043: Sign-in and My Activity
Status: Implemented · Intent: the author's request of 2026-11-04 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. -->

## Problem
Stepwise has no notion of who is learning: Home shows the course to continue and then empty
space beside it, and nothing says how regularly the learner studies. The author wants a
sign-in (one account, admin / admin by default) and, once signed in, a "My Activity" card
next to the course card: who they are, how many days in a row they have studied, and how
much they have earned.

## Outcome
- A sign-in screen in the Quarry look: name and password, a clear error when they are
  wrong. Intermediate and Advanced lessons open only after signing in; Home, Basic, every
  course outline and the sandbox are open to everyone (changed 2026-11-04, see below).
- One account on the machine. Its name and password come from the server's settings, with
  admin / admin when nothing is set. The server checks them and keeps the learner signed in
  for the browser session.
- On Home, once learning has started, a My Activity card beside the course card: the
  learner's initial in a circle, their name, the daily streak and the total XP.
- Streak and XP come only from real work: each finished step now records the day it was
  finished; XP follows one fixed rule. Nothing is shown that was not earned.

## Users and scenarios
The author on their own machine: opens Stepwise, signs in as admin, sees the course card
and their activity side by side, studies, comes back the next day and sees the streak grow.

## Acceptance criteria
- [x] Given no session, when Home, a Basic lesson, a course outline or the sandbox opens,
      then it shows without asking to sign in.
- [x] Given no session, when an Intermediate or Advanced lesson or review opens, then the
      sign-in screen shows instead, saying why; signing in as admin / admin opens that lesson.
- [x] Given no session, when the Intermediate or Advanced outline or map opens, then every
      lesson shows a lock, and the course cards on Home show one too.
- [x] Given a wrong name or password, when they sign in, then they stay on the sign-in
      screen with "Wrong name or password" and nothing else is revealed.
- [x] Given a signed-in learner, when they sign out, then Intermediate and Advanced lock
      again and the model's wording is refused until they sign in again.
- [x] Given any visit, when a query runs, then natural wording starts off; switched on
      without a session, it says to sign in and keeps the rules' wording.
- [x] Given a step finished today and on each of the two days before, when Home opens, then
      the streak reads 3 days; given no step finished today or yesterday, it reads 0 days.
- [x] Given finished steps and passed chapter reviews, when Home opens, then Total XP equals
      the fixed rule applied to them, and it rises when a step is finished.
- [x] Given progress saved before this feature (steps without days), when Home opens, then
      their XP counts and the streak is 0 days until a new step is finished.
- [x] Given a fresh start (no lesson opened), when Home opens, then the welcome hero shows
      and no activity card competes with it.

## Out of scope
More than one account, sign-up, password change or reset, roles, remembering the sign-in
across browser restarts, progress stored on the server, avatars from images, deployment.

## Decisions that change
- Intent and project spec: "Login, multiple users, deployment" are out of scope. Login comes
  in, for one local account only; multiple users and deployment stay out.
- Security (project spec §6): the model's wording (`/api/meaning/natural`) requires a
  signed-in session; the rest of the API is open; it still binds to 127.0.0.1 only.
- **Changed 2026-11-04** (the author's request after the first build): the sign-in no longer
  gates the whole app. It is asked only to open Intermediate and Advanced lessons, whose
  syllabus stays readable with a lock on each lesson; the SQL Query Stepper and Basic need
  none; natural wording is off on every visit and calls the model only when signed in. The
  lessons ship with the page, so this gate guides learning; it hides nothing. My Activity
  shows only when signed in. The page's glow and its switch live on Home only; the Stepper
  keeps its own motion switch.
- Progress (spec 040): each finished step also keeps the day it was finished.

## Open questions
1. **Where is the sign-in checked?** Recommended: on the server, which sets a session
   cookie (HTTP-only, same-site) after a correct name and password; the page never holds
   the password.
2. **Where do the name and password come from?** Recommended: two settings in the git-ignored
   `.env`, documented in `.env.example`, defaulting to admin / admin.
3. **What does the sandbox do?** Recommended: it needs the sign-in too; one gate for the app.
4. **XP rule?** Recommended: 10 XP per finished lesson step (Learn, Quiz, Practice; a
   practice step counts once, however many exercises it holds) and 30 XP per finished
   chapter review step; a skipped quiz earns nothing.
5. **What makes a day count for the streak?** Recommended: at least one step finished that
   day, by the browser's local date; a skipped quiz does not count.
6. **Where does progress live?** Recommended: in the browser as now (one machine, one
   account); not moved to the server.
7. **Avatar?** Recommended: the name's first letter in a circle in the level-neutral glacier
   ring; no picture.
8. **Where does sign out live?** Recommended: on the My Activity card's name and as a small
   item at the end of the top bar.
