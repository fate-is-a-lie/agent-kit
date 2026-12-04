---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

Spin up a **background agent** to do the research, so you keep working while it
reads. Start it with a fresh context window. Launch it automatically — the user
just asks for research; do not ask which mechanism to use.

Launch an **Orca worker**, from any harness (OpenCode, Codex, Pi, ...). Do not
substitute a native subagent tool here: Orca is the single place where the
worker agent is defined (Orca → Settings → Agents; available ids:
`orca agent installed`). See the `orchestration` skill for the full loop.

Write the task below to a file, then run:

```sh
orca-ide orchestration worker-start --environment local \
  --worktree current --agent opencode --spec-file <file>
```

Then end your turn — Orca wakes you with the worker's report. Do not poll.
(In an Orca-managed terminal resolve the executable as the `orchestration`
skill says; `orca-ide` is the right one on Linux outside Orca.)

The worker's job:

1. Investigate the question against **primary sources** (official docs, source
   code, specs, first-party APIs), not a secondary write-up of them. Follow
   every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Save it where the repo already keeps such notes; match the existing
   convention, and if there is none, put it somewhere sensible and say where.
