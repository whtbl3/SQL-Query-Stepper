# Claude Project Template

A reusable starting point for any new project built with Claude Code, following
[Claude Code best practices](https://code.claude.com/docs/en/best-practices) and the
[AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook).

Stack-agnostic: works for Python, Node, dbt, Go, anything with a `Makefile`.

## Quick start (Hướng dẫn nhanh)

```bash
cp -r claude-project-template my-new-project   # or: GitHub "Use this template"
cd my-new-project && git init
claude
> /bootstrap-project
```

`/bootstrap-project` interviews you, writes `docs/intent.md`, proposes a tech stack,
then fills every `{{PLACEHOLDER}}` in this template for your stack. It stops for your
approval after the intent and after the spec.

After bootstrap, each new feature: `/new-feature <one-line intent or issue #>`.

## What's inside

| Path | Purpose | Advice or enforced? |
|---|---|---|
| `CLAUDE.md` | Claude's day-one notes: commands, rules, workflow | Advice |
| `.claude/rules/` | Path-scoped rules, loaded only when relevant | Advice |
| `.claude/settings.json` | Permissions: deny / ask / allow | **Enforced** |
| `.claude/hooks/protect_secrets.py` | Blocks edits to secret files (exit 2) | **Enforced** |
| `.claude/hooks/format_after_edit.py` | Formats + lints the edited file only | **Enforced** |
| `.claude/skills/bootstrap-project/` | One-time: interview → intent → spec → fill template | Skill (`/bootstrap-project`) |
| `.claude/skills/new-feature/` | Per feature: spec → plan → tasks, with 2 approval stops | Skill (`/new-feature`) |
| `.claude/agents/spec-reviewer.md` | Subagent: checks a diff against its spec | Subagent |
| `docs/` | Intent, project spec, tech stack, roadmap, ADRs | Long-lived spec |
| `specs/_template/` | `spec.md`, `plan.md`, `tasks.md` (Spec Kit-compatible names) | Per-feature artifacts |
| `Makefile` | `make check` = the quality gate (no CI in this project) | Feedback loop |
| `.github/` | PR template (Definition of Done), Intent issue form | Gate |
| `REVIEW.md` | Instructions for Claude PR review | Review |
| `scripts/test_hooks.sh` | Tests the hooks without opening Claude | Self-check |

## The three principles

1. **Write it down.** Claude forgets between sessions; files don't.
2. **Advice vs. law.** `CLAUDE.md` and skills advise. Hooks and permissions enforce.
3. **Every stage commits a file the next stage reads.** intent → spec → plan → tasks → PR.

## Order of adoption for a new project

| # | Step | When | Output |
|---|---|---|---|
| 1 | Project intent | Hour one | `docs/intent.md` |
| 2 | Project spec | Day 1 | `docs/project-spec.md`, `tech-stack.md`, `roadmap.md`, ADRs |
| 3 | Walking skeleton | Day 1–2 | Thinnest end-to-end slice + test + `make check` |
| 4 | Minimal CLAUDE.md | Day 2 | ~20–40 lines; grows when Claude repeats a mistake |
| 5 | Minimal guardrails | Day 2 | Already here: settings + 2 hooks. Add more as risks appear |
| 6 | Feature loop | Feature 2+ | `specs/NNN-*/` via `/new-feature` |
| 7 | Review + operations | Team or production | `REVIEW.md`, alerts, runbook |

## Manual setup on GitHub (cannot be done from files)

- [ ] Settings → Rules: protect `main`, require one approval.
- [ ] Create an `intent` label.
- [ ] (Optional) Settings → General → tick "Template repository" if this is your template repo.

## Maintenance rules

- Claude makes the same mistake twice → add one line to `CLAUDE.md`.
- A rule must never be broken → make it a hook or a `deny` permission, not a sentence.
- `CLAUDE.md` stays under ~100 lines. For each line ask: "Would removing this cause mistakes?"
- Procedures (checklists, workflows) go in skills, not in `CLAUDE.md`.
