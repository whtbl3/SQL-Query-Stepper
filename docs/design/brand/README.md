# Stepwise brand

The block S: three blocks that make an S, one per step, on a 16-pixel grid (bars 3 thick
and 3 apart; each side drops 2 of the 3, leaving a 1-pixel cut). Only the last block takes
the accent. The wordmark is lowercase "stepwise", monoline paths drawn for it (no font).

| File | Use |
|---|---|
| `stepwise-icon-dark.svg`, `-light`, `-mono-dark`, `-mono-light` | the mark alone |
| `stepwise-lockup-*.svg` | mark and wordmark side by side |
| `stepwise-app-icon.svg`, `-app-icon-light.svg` | the mark on a rounded square |
| `stepwise-favicon.svg` | follows the system theme (also `frontend/public/favicon.svg`) |

Colours: dark, ink `#eef2f7` and the last step glacier `#95d6f0` (12.7:1 on the navy);
light, ink `#0b1a2e` and `#1d6f93` (5.2:1 on light paper). One colour drops the accent; the
cuts keep the three steps. Smallest sizes: the mark 16 px, the lockup 96 px wide. In the app
the shapes are `frontend/src/learn/Brand.tsx`, coloured by the design tokens.
