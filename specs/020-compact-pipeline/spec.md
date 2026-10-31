# Spec 020: A pipeline that fits without scrolling
Status: Approved (2026-10-31, the user approved the proposal) · Intent: user question
2026-10-31 ("with many steps, is dragging sideways to the last step OK?") · Author:
koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
The stepper (spec 018) gives each step a fixed width and scrolls sideways when they do not
fit. A query with CTEs, subqueries or UNION easily has 15–30 steps: most of them are then
off screen, so the pipeline no longer shows the whole path and where rows are lost, and
reaching them takes a scrollbar or Shift + wheel.

## Outcome
The pipeline always fits on one line. Groups (CTE, subquery, query k) that do not hold
the current step fold into one node ("WITH big_orders · 3 steps · 6 rows"); the group
being looked at, and the main query, stay open. If the open steps still do not fit,
steps other than the current one shrink to their circle, keyword and row change, with
their detail on hover; the current step always shows in full.

## Acceptance criteria
- [ ] Given groups, then each group without the current step shows as one node with its
      name, its number of steps and the rows of its last step; the main query's steps and
      the current step's group are shown step by step.
- [ ] Given I click a folded group, then it opens (its steps show) without changing the
      current step; moving into a group opens it.
- [ ] Given the open steps would not fit the width, then all steps but the current one
      show compact (circle, keyword, row change; detail and full label on hover).
- [ ] Given they fit, then steps show in full as today.
- [ ] Given the window is resized, then the choice between full and compact follows.
- [ ] Given playing, keyboard or the progress bar moves into another group, then that
      group opens and the one left folds again (unless I opened it myself).

## Out of scope
- A vertical pipeline.

## Decisions that change
- Spec 018's stepper keeps its look; only folding and compact steps are added.
