# Agent Kit

Agent Kit is a standalone, self-contained library of agent skills and a pinned
distributor for copying them into projects. It is kept as the original
alternative approach: there is no global skill store, no multi-provider
backend, and no automatic update of consumers.

## What is here

| Path | Purpose |
| --- | --- |
| `.agents/skills/` | Active skill library. `.claude/skills` is a symlink to it. |
| `skills/catalog.json` | Catalog for the single provider, `agent-kit`: skill paths, groups, rows, and notice sources. |
| `tools/upstream.py` | Three-way update of the pinned Matt Pocock upstream snapshot into the library. |
| `tools/skills.py` | Select, preview, install, adopt, and check pinned skill copies in a project. |
| `tools/setup.py` | Preview or apply the complete project starter and its selected skills. |
| `templates/project/` | Starter template files used by `setup.py` (`starter.json` carries the starter version). |
| `provenance/upstream/mattpocock/` | Pristine upstream snapshot: `SOURCE` commit SHA, `ARCHIVE.json`, `skills.tar.gz`, `RENAMES`, `LOCAL`. |
| `provenance/skill-renames` | Local upstream-to-library skill renames (`setup-matt-pocock-skills` → `setup-project`). |
| `docs/skills.md` | Detailed guide to upstream updates, distribution, and project setup. |
| `docs/agents/` | Agent settings used by practice cases: issue tracker, triage labels, domain docs. |
| `cases/` | Practice cases, each with its own glossary and ADRs. |
| `tests/` | Standard-library `unittest` checks for catalog integrity and pinned distribution. |

The canonical skill name is the directory name, the `skill` value in
`skills/catalog.json`, and the `name` field in the skill's `SKILL.md`
frontmatter. For example, `ea` is canonical everywhere; do not reintroduce a
separate directory/name translation.

## Requirements

- Python 3.10 or newer.
- Git.
- No third-party Python packages.

Run the tools from the repository root. Commands that select a release require
a full lowercase 40-character git commit SHA that is already available in the
local repository. Only `tools/upstream.py update` fetches from the network
(`git clone`); listing, installing, checking, and project setup are local.

## Update the Matt Pocock upstream

The pristine upstream source lives outside skill discovery in
`provenance/upstream/mattpocock/`. The editable library lives in
`.agents/skills/`. `tools/upstream.py` compares the old snapshot, the adapted
library copy, and the requested upstream revision.

Inspect the pinned source and preview an update:

```bash
python3 tools/upstream.py diff --stat
python3 tools/upstream.py update FULL_MATT_POCOCK_COMMIT_SHA --stat
python3 tools/upstream.py update FULL_MATT_POCOCK_COMMIT_SHA
```

The preview does not modify the library. It prints an input fingerprint.
Conflicts and upstream removals stop the update; resolve those decisions and
preview again. New upstream skills are reported but are not added
automatically. Apply only an exactly reviewed proposal from a clean checkout:

```bash
python3 tools/upstream.py update FULL_MATT_POCOCK_COMMIT_SHA \
  --apply --expected-input FINGERPRINT_FROM_PREVIEW
```

Applying updates the pristine snapshot and the adapted library together.
Review and commit the resulting library change before distributing it. Local
adaptations are recorded in `provenance/skill-renames` and, for retained
skills whose upstream was retired or removed, in
`provenance/upstream/mattpocock/LOCAL`.

## Install pinned skills into a project

Projects receive copies in their own `.agents/skills/` directory, not links to
the library. The project records the selected revision and per-skill hashes in
`.agents/skills-manifest.json` and `.agents/skills-lock.json`.

List the released skills at a commit, choose a selection, and review the plan:

```bash
python3 tools/skills.py list --ref FULL_AGENT_KIT_COMMIT_SHA
python3 tools/skills.py select --project /path/to/project \
  --ref FULL_AGENT_KIT_COMMIT_SHA --skill ea --client both --apply
python3 tools/skills.py preview --project /path/to/project
```

Install and verify:

```bash
python3 tools/skills.py install --project /path/to/project
python3 tools/skills.py check --project /path/to/project
```

Useful selection forms:

- `--all` selects every released non-internal skill.
- `--section engineering` selects a catalog section; it can be repeated.
- `--feature NAME` enables a conditional dependency where the catalog defines
  one.
- `--client codex`, `claude`, or `both` controls project discovery. With
  `claude`, the project gets `.claude/skills` linked to `.agents/skills`.
- `--skill NAME` selects an explicit skill and can be repeated.

`select` only writes the manifest after `--apply`; `install` writes the skill
copies and lock. Locally edited copies are refused instead of overwritten, with
backups kept under `.agents/skills-backups/`. A project updates by selecting a
newer Agent Kit SHA and then running preview/install/check again. Updating the
library never updates projects automatically.

If an unmanaged destination already contains the exact pinned source without
provider notices, `skills.py adopt` can record it explicitly after review.

## Complete project setup

`setup.py` previews or applies the project starter plus selected skills. The
target project must already exist.

```bash
python3 tools/setup.py --project /path/to/project --ref FULL_AGENT_KIT_COMMIT_SHA
python3 tools/setup.py --project /path/to/project --ref FULL_AGENT_KIT_COMMIT_SHA \
  --client both --apply
```

Options include `--section`, `--client`, and `--full` (show full skill file
diffs instead of one line per skill). After applying, run the `setup-project`
skill inside the target project to agree its policies. Starter-managed files
are tracked in `.agents/setup-lock.json`; `setup.py` preserves files once the
project has edited them and refuses to overwrite conflicting unmanaged files.

## Provider notices and trust model

Provider notices listed in `skills/catalog.json` are copied into every
installed skill under `PROVIDER-NOTICES/`. Skills are pinned to a full commit
SHA and verified by content hash in the project lock. Upstream changes are
never applied automatically, and skill copies are never fetched from a global
directory at runtime.

## Tests

Run the test suite with the standard library only:

```bash
python3 -m unittest discover -s tests -v
```

The tests validate catalog/directory/frontmatter agreement and the pristine
upstream snapshot, then run list, select, install, check, edit-refusal, and
setup workflows against temporary git repositories and temporary consumer
projects. They do not modify the working repository and do not use the
network.

## Scope

This repository is intentionally single-provider and self-contained. It does
not implement multi-provider catalogs, global skill discovery, or automatic
updates. See `docs/skills.md` for the full command reference and maintenance
details.
