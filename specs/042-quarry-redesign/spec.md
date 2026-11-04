# Spec 042: Stepwise, the Quarry redesign
Status: Implemented · Intent: review of 2026-11-03 · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. Approved from the preview pages the author reviewed on 2026-11-03. -->

## Problem
The learning platform (spec 040) looked like a generic course site, its Home listed only SQL
and its look was a light-and-dark slate theme the author no longer wanted. The platform is
meant to grow past SQL (Python, Spark), and its name, SQL Stepper, says SQL only.

## Outcome
One dark look, "Quarry": a deep ink-navy ground, a faint two-pitch grid and stratum lines as
the motif, a serif for heads, a sans for text, a mono for labels and code. Glacier blue is the
one interface accent (act, focus, you are here); mineral lime marks what is done; each level
(Basic, Intermediate, Advanced) has its own mineral colour, used for identity and course
progress only. Coral and green stay for SQL syntax and status. The platform is called
Stepwise; the tool keeps its name, SQL Query Stepper.

Home is a hero and a catalog over one faint grid with a glacier glow in a corner (changed
after review, 2026-11-04): before any lesson opens the hero welcomes the learner to SQL, after
that it is a small card for the course being learnt (its name, its progress by finished
steps, Continue learning to the course page; changed 2026-11-04); the
catalog has subject and level pills over a grid of course cards, each with its level dot,
description, size, status and progress; Python and Spark are planned, smaller and dimmed,
with no lessons, counts or progress. Browsing by subject and level is available and quiet. The lesson page puts the reading on the
left and the Stepper on the right (changed after review, 2026-11-03), with the three steps as stations on one line and the
course's progress as one slim bar beside the title.

## Users and scenarios
The author, learning on a desktop: opens Home, sees the lesson to continue and continues it;
looks at what other subjects are planned; works through Learn, Quiz and Practice with the
Stepper beside the text.

## Acceptance criteria
- [x] Given any screen, then the ground is ink-navy, there is no theme switch, and every
      text and control colour reads at 4.5:1 or more (UI accents and level colours 7:1 or more
      on the ground).
- [x] Given Vietnamese titles, then heads, text and mono all set them in their own face.
- [x] Given a fresh start, when Home opens, then it offers the Basic course; given progress,
      then it features the current lesson with its three steps, a Continue action, the
      course's progress and the lesson after it.
- [x] Given Home, then SQL lists Basic, Intermediate and Advanced with their counts, and
      Python and Spark are marked planned with no counts or progress.
- [x] Given a subject or level filter, when it matches nothing, then Home says so and offers
      to show everything.
- [x] Given a lesson, then Learn and Practice show the text on the left and the Stepper on
      the right, Quiz is one column, and the three steps sit on one line at the top.
- [x] Given every existing test, then it passes unchanged.

## Out of scope
Real Python or Spark courses; a catalog page; a light theme; mobile.

## Decisions that change
- Spec 040's look (Chalkline, light and dark) is replaced by Quarry, dark only.
- The platform name SQL Stepper becomes Stepwise (the tool stays SQL Query Stepper).
- Home lists subjects, not only the SQL courses.

- **Changed 2026-11-04 (spec 044):** beside Learn the Stepper opens only when the learner
  asks for it (Show Stepper, or running an example); it was shown unless hidden, the choice
  remembered. Practice still shows it.

## Open questions
None; settled in the review: lesson layout B, planned panels for Python and Spark, dark only,
the name Stepwise.
