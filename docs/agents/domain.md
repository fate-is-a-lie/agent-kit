# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`GLOSSARY-MAP.md`** at the repo root: it points at one `GLOSSARY.md` per case. Read each one relevant to the topic.
- **`cases/<case>/GLOSSARY.md`**: the glossary of the case you are working in.
- **`cases/<case>/docs/adr/`**: read ADRs that touch the area you're about to work in.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

This is a **multi-context** repo: each case in `cases/` has its own glossary and its own decisions, because the same word can mean different things in different cases.

```
/
├── GLOSSARY-MAP.md                     ← map of per-case glossaries
└── cases/
    └── process-panel/
        ├── GLOSSARY.md
        └── docs/adr/
            ├── 0001-....md
            └── 0002-....md
```

Work inside a `cases/<case>/` folder uses that case's glossary and ADRs only; the root of the repo stays for what any case shares (skills, agent settings, the development pipeline).

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in the case's `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0007 (event-sourced orders), but worth reopening because…_
