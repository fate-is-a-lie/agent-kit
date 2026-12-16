# Agent Kit

A shared harness for practice cases: the root holds what any project shares, and each case in `cases/` holds its own domain docs (glossary and ADRs).

## Layout

- `.agents/skills/` — the active skill library shared by cases in this repo. It contains adaptations of Matt Pocock skills and locally maintained skills. `.claude/skills` is a symlink to this folder.
- `provenance/upstream/mattpocock/` — pinned pristine upstream snapshot, outside skill discovery. Use `tools/upstream.py` to compare and preview three-way updates.
- `skills/catalog.json` and `tools/skills.py` — pinned distribution of selected library skills into consumer projects. Each project owns its installed copies and updates them explicitly.
- `docs/agents/` — agent settings: issue tracker, triage labels, domain doc layout.
- `cases/` — the cases, one folder each, isolated from one another.
- `GLOSSARY-MAP.md` — map of per-case glossaries.

## Current case

- `cases/process-panel/` — the Process Panel (Панель процессов). Its glossary and ADRs live inside its folder.

## Agent skills

Upstream maintenance and project installation are separate operations. See `docs/skills.md` before changing the library or distributing it.

### Issue tracker

Issues live in this repo's GitHub Issues, managed through the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five canonical triage labels with their default names (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Multi-context: a root `GLOSSARY-MAP.md` points at one `GLOSSARY.md` and one `docs/adr/` per case in `cases/`. See `docs/agents/domain.md`.
