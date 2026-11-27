# Agent Kit

A shared harness for practice cases: the root holds what any project shares, and each case in `cases/` holds its own domain docs (glossary and ADRs).

## Layout

- `.agents/skills/` — shared skills for all cases (Matt Pocock's set). `.claude/skills` is a symlink to this folder.
- `docs/agents/` — agent settings: issue tracker, triage labels, domain doc layout.
- `cases/` — the cases, one folder each, isolated from one another.
- `GLOSSARY-MAP.md` — map of per-case glossaries.

## Current case

- `cases/process-panel/` — the Process Panel (Панель процессов). Its glossary and ADRs live inside its folder.

## Agent skills

### Issue tracker

Issues live in this repo's GitHub Issues, managed through the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five canonical triage labels with their default names (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Multi-context: a root `GLOSSARY-MAP.md` points at one `GLOSSARY.md` and one `docs/adr/` per case in `cases/`. See `docs/agents/domain.md`.
