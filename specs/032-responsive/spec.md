# Spec 032: A layout for every screen width
Status: Implemented · Intent: user request 2026-10-31 ("the responsive layout is not
right, on the whole screen") · Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Problem
At 1024 px three columns were cramped (tables cut, editor ~200 px, player in two rows);
at 900 px the editor and the meaning were squeezed into thin strips; on a phone the
tables panel filled the first screen and the meaning came before the steps; the
examples menu covered the content.

## Acceptance criteria
- [x] 1280 px and wider: as before (tables, steps, editor and meaning).
- [x] Below 1280 px the tables panel is a drawer over the page, opened from the top bar
      and closed by Escape, a click beside it or the same button.
- [x] Below 1000 px (one column) the editor and the meaning keep their height; the
      meaning shows its purpose and folds the steps' sentences behind a button.
- [x] The player's progress bar takes a line of its own when the player is narrow.
- [x] On narrow screens the examples open as a sheet at the bottom of the screen; a
      phone never scrolls sideways.

## Decisions (approved 2026-10-31)
- The 1000–1280 px range uses the drawer instead of an icon strip (one way to open the
  tables at every narrow width).
