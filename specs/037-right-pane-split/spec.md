# Spec 037: The right pane split up and down; waiting for the model's purpose
Status: Implemented · Intent: user request 2026-11-03 (a way to drag the right side up
and down or fix it; the examples opened sometimes up, sometimes down; two scrollbars;
a clear effect while the purpose loads; is "Show the rules' wording" still needed?)
· Author: koldbreaks@gmail.com

<!-- WHAT and WHY only. No file names, no code, no SQL. Target: under ~80 lines. -->

## Acceptance criteria
- [x] On wide screens the editor sits above the meaning with a divider between them to
      drag up or down (also ↑ / ↓ when focused), remembered; each part scrolls on its
      own and the pane itself never scrolls.
- [x] The examples always open below their button, over the meaning, down to the
      bottom of the window at most.
- [x] While the local model writes the purpose, a light sweeps across the rules'
      sentence and the note says it is writing (also with motion off); its sentence
      fades in when it arrives.
- [x] "Show the rules' wording" is removed: the steps below are the rules' wording.
