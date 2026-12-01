---
name: Chalkline
slug: chalkline
genre: modern-minimal
paper: dark 20.5 262
display: grotesk-sans Be Vietnam Pro
accent: cool 258
posture: restrained
keywords: learning, course, lesson, tutorial, education, study, classroom, curriculum, quiz, exercise, practice, sql, database, query, developer, interactive, teaching, progress
material: calm slate paper in three lifts, soft chalk-white ink, Be Vietnam Pro throughout with JetBrains Mono for code, rounded surfaces grouped by tone, one chalk-blue signal, a set of category colours on code only
photo: muted sat=-20 con=5
---

# Chalkline

A study room after dark: slate paper that rises in three soft lifts instead of drawing boxes, chalk-white ink, one rounded sans for everything a person reads and a mono face only where code is. A single chalk-blue marks what is live (the action, the progress, the current place). It reads as calm and roomy because tone does the grouping, not lines. It is not a neon terminal, not a glassy dashboard and not a cream page with a serif.

## Tokens

```css
:root {
  --color-paper: oklch(20.5% 0.013 262); --color-paper-2: oklch(24.5% 0.015 262); --color-paper-3: oklch(28.5% 0.017 262);
  --color-ink: oklch(95% 0.006 262); --color-ink-2: oklch(86% 0.009 262); --color-muted: oklch(77% 0.014 262);
  --color-rule: oklch(37% 0.017 262);
  --color-accent: oklch(72% 0.13 258); --color-accent-ink: oklch(19% 0.03 262); --color-focus: oklch(82% 0.11 258);
  --color-success: oklch(78% 0.13 155); --color-error: oklch(74% 0.14 25);
  --font-display: "Be Vietnam Pro", ui-sans-serif, sans-serif; --font-body: var(--font-display); --font-outlier: "JetBrains Mono", ui-monospace, monospace;
  --radius-card: 16px; --radius-control: 10px; --radius-pill: 999px; --rule-hair: 1px;
  --shadow-card: 0 24px 48px -24px oklch(8% 0.01 262 / 0.45);
  --tracking-display: -0.025em; --display-weight: 700;
}
```

Two colourways, set once per page from the reader's own theme choice and stated in the stamp (`chalkline: slate` or `chalkline: daylight`).

| Colourway | Paper, ink, signal |
| --- | --- |
| `slate` (default) | the block above |
| `daylight` | paper `oklch(97% 0.005 262)`, paper-2 `oklch(100% 0 0)`, ink `oklch(22% 0.02 262)`, muted `oklch(44% 0.02 262)`, accent `oklch(52% 0.17 258)` with paper-white accent ink |

## Type

- **Display:** Be Vietnam Pro 700, `--tracking-display`, line-height 1.2, sentence case. Drawn for Vietnamese, so stacked diacritics set cleanly in heads and long titles; heads stay one weight and one colour.
- **Body:** Be Vietnam Pro 400, line-height 1.6 to 1.7 for reading, 500 and 600 for emphasis and controls. One family carries heads, prose, labels and buttons.
- **Outlier, code only:** JetBrains Mono 400 and 600 for queries, column names and keywords inside prose; never for labels, captions, counts or navigation.
- **Labels, table heads, tags, nav links:** the body face a step smaller, sentence case, untracked, in muted ink; a state word (done, skipped) takes its state colour, never capitals.

## Surfaces

- No rules between parts: a part sits on the next paper lift (paper, paper-2, paper-3) and space separates it; `--color-rule` appears only where an edge must exist (an input, a divider inside a dense table).
- Radius 16px on surfaces, 10px on controls and code wells, pills only for progress bars and small tags; a surface inside a surface steps down one lift and one radius.
- Depth is tone, not shadow: `--shadow-card` only under something that floats over the page (a menu, a dialog).
- Category colours (one per kind of thing in the subject, such as each clause of a query) live only on mono code and on small markers beside it; they never fill a surface, a button or a head.
- Photographs are rare: screenshots of the real product at its true colours, in a 16px-rounded frame on paper-2; library photos take the muted treatment and never sit behind text.
- No texture, no gradient fills, no glow.

## Range

- **Progress as a Table or Rows:** each row a name, a short pill bar in the accent and its percent in tabular figures at the right edge; the current row lifted one paper step and tinted with the accent at low strength.
- **Code as the figure:** a query set large in the outlier on paper-2, its keywords in their category colours, the rest in ink; it carries a section on its own without a picture.
- **A sequence as Steps:** numbered circles joined by a hairline that turns the success colour once a step is done, the current step ringed in the accent and named in 700.
- **Feedback as a Band:** a soft wash of the success or error colour at low strength under a short head in that colour, the explanation in ink below it.

## SQL lesson diagrams

- Inherit the lesson's active surface, line and typography tokens. Give the primary component a subtle lift and use spacing and quiet borders to show nesting.
- Localize reading labels alongside the lesson. Keep SQL keywords and schema identifiers as authored.
- Choose the shape that explains the concept. Architecture shows component boundaries and direction, query walkthroughs show intermediate results, and table concepts show rows, columns or states.

## Controls

- The primary button is a filled accent pill-cornered rectangle (10px) with accent ink, 600; the secondary is transparent with a 1px paper-3 ring; a quiet text action has no ring.
- Choice sets are segmented: a paper-2 track, the chosen cell lifted to paper-3 in 600; toggles are switches with the accent track when on.
- The accent marks only what is live: the one primary action, progress fill, the current place and focus. Links are ink with an underline offset, accent only on focus.

## Motion

Quick and quiet: `--dur-micro` colour and background changes with `--ease-out`, `transform` for a 1px press; nothing moves on scroll, and a running process shimmers its text rather than spinning.

## Voice

A patient tutor: plain words, short sentences, the reason given once ("NULL is not TRUE, so the row is dropped"). Headings name the thing, never a slogan.

## Do-nots

- Never a second accent: success and error are states, category colours are code; neither becomes decoration.
- Never borders around every part; if two lifts look the same, change the lift, not the line.
- Never mono for prose, labels or numbers that are not code.
- Never a neon accent on near-black or a glow under a control; the paper is slate, not black.
- Never a filled surface in a category colour.

## Build hint

```html
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
```

```css
body { background: var(--color-paper); color: var(--color-ink); font: 400 var(--text-md)/1.6 var(--font-body); }
h1, h2, h3 { font-family: var(--font-display); font-weight: var(--display-weight); letter-spacing: var(--tracking-display); line-height: 1.2; }
code, pre { font-family: var(--font-outlier); }
.surface { background: var(--color-paper-2); border-radius: var(--radius-card); }
.surface .surface { background: var(--color-paper-3); border-radius: var(--radius-control); }
.btn { border: 0; border-radius: var(--radius-control); background: transparent; box-shadow: inset 0 0 0 var(--rule-hair) var(--color-paper-3); color: var(--color-ink); font-weight: 600; transition: background-color var(--dur-micro) var(--ease-out), transform var(--dur-micro) var(--ease-out); }
.btn--primary { background: var(--color-accent); box-shadow: none; color: var(--color-accent-ink); }
.btn:active { transform: translateY(1px); }
progress { accent-color: var(--color-accent); border-radius: var(--radius-pill); }
::selection { background: oklch(72% 0.13 258 / 0.25); color: var(--color-ink); }
```
