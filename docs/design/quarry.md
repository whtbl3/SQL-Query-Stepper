---
name: Quarry
slug: quarry
genre: modern-minimal
paper: dark 12.5 258
display: roman-serif Newsreader
accent: cool 225
posture: committed
keywords: learning, course, lesson, platform, education, study, sql, python, spark, data, developer, interactive, practice, progress, dashboard, editorial
material: ink-navy ground in four lifts, hairline wells, a two-pitch grid in the margin and stratum lines in their own strip, Newsreader heads over Geist with Geist Mono for labels and code, pill controls, one glacier signal, mineral lime for done, one mineral colour per level
photo: none
---

# Quarry

A field notebook at night, for learning by doing: an ink-navy ground, hairline wells, heads in a quiet serif, short labels and code in mono. The page reads like a printed spread: a narrow margin column names each section, the wide column carries it. Two faint motifs come from rock: a two-pitch grid (48px over 12px) in the margin and stratum lines, thin layered waves that bunch and thin like bedding planes, always in their own strip. One glacier blue marks what to do and where you are; mineral lime marks what is done; each level has its own mineral. It is not a neon developer dashboard, not a marketplace grid of identical cards and not a blue-on-black SaaS page.

Written from the author's brief and review for Stepwise (spec 042, 2026-11-03); custom, not dealt.

## Tokens

```css
:root {
  --color-bg: oklch(12.5% 0.03 258); --color-surface: oklch(16% 0.032 258); --color-surface-2: oklch(20% 0.034 258); --color-surface-3: oklch(24% 0.034 258);
  --color-line: oklch(28% 0.035 258); --color-line-2: oklch(38% 0.04 258);
  --color-text: oklch(96% 0.008 250); --color-text-2: oklch(85% 0.015 250); --color-muted: oklch(70% 0.025 252);
  --color-accent: oklch(84% 0.075 225); --color-accent-ink: oklch(12.5% 0.03 258);
  --color-lime: oklch(89% 0.15 118);
  --level-basic: oklch(81% 0.11 70); --level-intermediate: oklch(84% 0.08 350); --level-advanced: oklch(74% 0.13 300);
  --color-success: oklch(80% 0.14 155); --color-error: oklch(74% 0.14 25);
  --color-grid: oklch(96% 0.008 250 / 0.05); --color-strata: oklch(96% 0.008 250 / 0.075);
  --font-display: "Newsreader", ui-serif, Georgia, serif; --font-body: "Geist", ui-sans-serif, system-ui, sans-serif; --font-outlier: "Geist Mono", ui-monospace, monospace;
  --radius-card: 10px; --radius-pill: 999px;
}
```

Contrast on the ground: ink 18:1, muted 7.6:1, glacier 12.7:1 (navy text on a glacier button 12.7:1), lime 14.9:1, sandstone 11.0:1, rose quartz 12.0:1, amethyst 8.4:1. One dark look; there is no light colourway.

## Type

- **Display:** Newsreader 400, -0.015em, line-height 1.0 to 1.1, sentence case; the lesson title on Home at display size.
- **Body:** Geist 400 and 500, line-height 1.6 to 1.7.
- **Labels and code:** Geist Mono 400 and 500 for short labels (crumbs, lesson numbers, step words, counts), figures and code; never prose or heads.
- All three faces set Vietnamese.

## Surfaces

- Wells: surface on the ground, a 1px line, 10px radius; a well in a well steps down to the ground.
- A planned or empty thing is a dashed hairline on the ground.
- The grid only in a margin column; stratum lines only in their own strip (a seam between sections), never under text.
- Depth by lightness; a shadow only under the floating pill nav.

## Range

- **The spread:** a 260px margin column (the section's name, a note, quiet filters) beside a wide body.
- **The feature:** the thing to do now set large, its steps as pills, one glacier action, a slim progress bar in its level colour.
- **A shelf of subjects:** panels of two sizes, each with a few lines of its own language, its levels as ruled rows.
- **A path:** numbered stations on one hairline; passed stretches lime, the current station glacier.

## Controls

- Pills: the primary filled glacier with navy text; the secondary a 1px line-2 ring; tabs and segments lift to surface-3 with a glacier ring when chosen.
- Selects as a line under the value, no box.
- Focus: a 2px glacier outline, offset 2px.

## Colour roles

- Glacier: act, focus, you are here. Lime: done, milestones. A level colour: which level (a marker beside its name, course progress). Coral and green: SQL syntax and status only.
- SQL clause colours stay on mono code and on named step chips; UI colours are fills, rings and rules, never text in code.

## Do-nots

- Never a second interface accent; never a level colour on a button.
- Never the grid or the strata under running text.
- Never a uniform grid of identical cards for courses; never a horizontal filter bar.
- Never invent a course, a count or progress for a planned subject.
