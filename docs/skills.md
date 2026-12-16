# Skill sources, updates, and project copies

This repository is the library source. Its active skills live in `.agents/skills/`.
Skills authored for a consuming project stay in that project's own `.agents/skills/`
directory and are not listed in this library catalog, so library updates do not touch them.

## Update Matt Pocock source into this library

The pristine source snapshot is stored in `provenance/upstream/mattpocock/`, outside
skill discovery. Editable library skills are in `.agents/skills/`. The source file
records the full upstream commit SHA. `tools/upstream.py` compares the accepted source,
the adapted library copy, and a requested upstream commit.

First inspect a candidate commit and its changes, then preview the merge:

```bash
python3 tools/upstream.py diff --stat
python3 tools/upstream.py update FULL_40_CHARACTER_MATT_SHA --stat
python3 tools/upstream.py update FULL_40_CHARACTER_MATT_SHA
```

Preview does not change the library. It prints an input fingerprint. Conflicts or
upstream removals stop the update; resolve those decisions separately and preview again.
New upstream skills are reported but are not added automatically. Use a clean checkout
to apply the exact reviewed proposal:

```bash
python3 tools/upstream.py update FULL_40_CHARACTER_MATT_SHA \
  --apply --expected-input FINGERPRINT_FROM_PREVIEW
```

The fingerprint binds the preview to the current library state and exact upstream SHA.
Applying updates the pristine snapshot and the adapted skill tree together. Commit and
review that library change before distributing it.

`research` is an adapted skill and remains in the merge flow. The provider rename
`ea` currently maps to the local directory `chief-of-staff` in
`provenance/upstream/mattpocock/RENAMES`; update its directory name only as a separate,
reviewed API change. `setup-pre-commit` is retained as a local copy because upstream
retired it; it is not part of the accepted upstream snapshot and will not be refreshed.

## Install a pinned library version into a project

The project receives copies in its own `.agents/skills/` folder. There is no global
skill store involved. Choose a full Agent Kit commit SHA and preview the desired set:

```bash
python3 tools/skills.py list --ref FULL_40_CHARACTER_AGENT_KIT_SHA
python3 tools/skills.py select --project /path/to/project \
  --ref FULL_40_CHARACTER_AGENT_KIT_SHA --all --client both
python3 tools/skills.py preview --project /path/to/project
```

If the preview is right, write the selection and then install it:

```bash
python3 tools/skills.py select --project /path/to/project \
  --ref FULL_40_CHARACTER_AGENT_KIT_SHA --all --client both --apply
python3 tools/skills.py install --project /path/to/project
```

The project manifest records the selected Agent Kit revision. Installation shows a diff,
keeps backups, and refuses to replace locally edited managed copies without an explicit
resolution. Project-authored skills outside the manifest remain project-owned. Updating
the library does not update consumer projects; each project explicitly selects and installs
a newer Agent Kit SHA after reviewing its preview.

## Project setup

`setup-project` adapts Matt Pocock’s `setup-matt-pocock-skills`; the source is pinned in `provenance/upstream/mattpocock/SOURCE` and the local rename is recorded in `provenance/skill-renames`. Its expanded setup and `tools/setup.py` are adapted from Kirill Sachkov’s Agent Kit (commit `32ec03b`).

Preview a complete setup with `python3 tools/setup.py --project /path/to/project --ref FULL_40_CHARACTER_AGENT_KIT_SHA`; add `--apply` to install after review. The SHA must contain the starter template and selected skills. Run `$setup-project` in the target project afterwards to agree its policies. Existing locally modified skills are not overwritten.
