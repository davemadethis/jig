# Handoff: jig-0.19.0-upgrade

Commit: 7917a31f9291048f2e2a5ab10cf4206c64e48455
Date: 2026-12-02
Spec: .jig/project/specs/jig-0.19.0-upgrade.md
Deferred: none

## Built
This repo's own `.jig/` runs the released 0.19.0. The work was made on trunk by the hubnode, with no
job: it changed only `.jig/`, `AGENTS.md` and `CHANGELOG.md`.

Rollback: main at f482d4d2151dc5b4b0777ec6c83a42ba7c6c5c88, pushed to origin on 2026-12-02
Update's trunk commits: 59b4119 (run 1), f06da0a (run 2).

| Repo | Layout |
|---|---|
| jig | 18 |

The owner, 2026-12-02: "push the rollback point and apply both runs"; "roadmap A now, then B after the
privacy scrub"; on AGENTS.md, "fix the paths and keep the wording"; on the docs lines that name
`.jig/` paths, "Keep them all". B is a Done when item of the staged `scrub-public-history.md`.

## Done-when evidence
- Rollback line: 5cf3530, pushed before run 1 (59b4119).
- `jig update` (the plugin's copy): `up to date`. `cmp .jig/jig.py` with it prints nothing, and that
  copy is the v0.19.0 tag's, byte for byte.
- The config prints `18 ortho False`.
- The old files: none is left. `.jig/product/` doesn't exist.
- `CHANGELOG.md` has every release heading the old log had. `.jig/process/systems.json` is the old
  one, moved.
- `jig roadmap show`: 1.0.0, each open scope holding one `roadmap-1-0-0-*.md` file.
- Every staged file in the hold is in `.jig/project/staging/`, but this spec, which was resolved.
- `git diff f482d4d..HEAD -- plugin tests` is empty.
- `jig rules`: ok. `jig queue -- .jig/process/scripts/check.sh`: exit 0. No smoke section was run, and
  the full suite wasn't: nothing in `plugin/` or `tests/` changed.
- `--merge-log`, `--glossary` and `--sweep` list nothing.
- Left as they are: `jig update` still lists plugin and docs lines that name old or `.jig/` paths.
  The product reads old layouts, and the docs describe the product.

## Review
None: no job, and the diff is the update's own output but for three paths in `AGENTS.md`.

## Fold-in
- [x] no code changed — nothing to fold in

## Shared files changed
- `AGENTS.md`: the paths on lines 14, 15, 16, 20, 25 and 26.
- `CHANGELOG.md`: written from the old log.

## Test by hand
Open a new session here: the hubnode should start with no "behind the plugin's layout" line.

## Left
Nothing here. The other repos have their own specs.
