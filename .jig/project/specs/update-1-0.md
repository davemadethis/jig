---
id: 01MA26XHVZPC4BE09ARF73ANCN
kind: spec
target: this
change: new
destination: .jig/project/specs/update-1-0.md
source: the owner, jig hubnode session, 2026-12-01 (staged as update-1-0.md)
joined-from: 01MA2X604JC02H5ZCCPD5SXZ8P
---
# update-1-0: numbered hand migrations with a shape check, a template for every shape, and skills that travel with jig

Source: the owner, jig hubnode session, 2026-12-01 (staged as update-1-0.md)

Source: the owner, 2026-12-01, in jig's hubnode session: "We should adopt the standard of versioned migrations starting in 1.0.0", and "We can get every single repo to the version before 1.0.0 … The move to 1.0.0 can be the move that not only updates, but updates how we migrate." On the shape: "i think instead of 'one release back' we should target having a stable-enough design that a more generalized update skill can migrate to new formats without needing to remember every old one. We have a lot of history at our fingertips from which to generalize the patterns, too." And: "comparing jig's files to the repo's jig files … and migrating the repo's own files to the new layout, which should also be pretty easy if everything has a template in .jig".
Source: the owner, 2026-12-01, on templates and skills: "the templates that get copied outside of .jig should all exist in one .jig folder called copy-in/"; "Put copy-in inside process"; "I'd rather the default be for skills to be in jig and not be copied in. It should be possible, when needed … That way the one that travels with jig gets updates and the repo can take or leave what's updated." And: "nothing is left off-template, except that which is in the repo and does not need a template, which I think we already map with survey".
Source: the owner, 2026-12-02, from jig's hubnode session on Windows: "Three old worktrees block jig's update check".
Source: the owner, 2026-12-10, on item-ids' migration: "I literally said in the damn spec that we could do the migration by hand and only check after that the docs were in the right format rather than trying to write more migration code when half the goal of 1.0.0 is to lose the thousands of lines of old migration code that are costing us so many hours of rework."
Source: a repo on jig, 2026-12-04 (jig-?feedback-2026-12-04-roadmap-edit-phase-rename), §2: "Recording findings and regenerating AGENTS.md's header can't be separate commits"
Source: a repo on jig / 2026-12-04 (staged as feedback-2026-12-04-roadmap-edit-phase-rename.md)

## Intent
From 1.0.0 on, `jig update` refreshes jig's own files and checks the repo's own files against jig's templates. A layout change is a numbered migration of hand steps, confirmed by that check; `jig.py` converts nothing. Every shape jig writes has its template in `.jig`, and skills ship in jig, copied into a repo only to customize them.

## Done when
**Refresh.**
- [ ] `jig update` compares the plugin's `templates/jig/` with the repo's `.jig/` and rewrites the files jig owns. This is the refresh the trim kept, now update's first step (smoke).

**A template for every shape.**
- [ ] Every file kind jig writes has its template in `.jig/process/templates/`, and `jig.py` writes each from it, with no shape held only in code. New templates:
  - `CHANGELOG.md`;
  - the JSON files: `config.json`, `jobs.json`, `systems.json`, `roadmap.json`, `meta.json`, `para.json`;
  - a staged file's header;
  - a feedback report;
  - an inbox message.
  (smoke)
- [ ] `.jig/process/copy-in/` holds what jig writes outside `.jig`, at the paths it lands on: `AGENTS.md`, `CLAUDE.md`, and any repo copy of a jig skill. `jig init` and `jig update` write those files from it (smoke).

**Skills travel with jig.**
- [ ] Board and toolchain skills (`esp-idf` today) ship in the plugin as skills, not templates. `/jig:hardware` names them on the board page and copies nothing.
- [ ] A repo customizes a jig skill by copying it into `copy-in/`. One rule makes its copy the one agents load in that repo, so they never see two. `jig update` diffs each copy against jig's current version and lists each change, to take or leave (smoke).

**The shape check.**
- [ ] `jig survey` and `jig update` list every repo file a template governs whose shape differs from its template: a missing or extra heading, field or key, named with the template. They skip what survey maps as needing no template (smoke).

**Numbered migrations, by hand.**
- [ ] Each layout version from 1.0.0 has one numbered migration, and the repo's layout stamp is its number. A migration is its hand steps in that release's notes, then the shape check. `jig update` lists the migrations past the repo's stamp, in order, refuses a repo older than the first, and moves the stamp past a migration only when the shape check finds nothing left in the old form (smoke: a repo one migration behind is refused until its files match the templates, then stamped).
- [ ] A migration's hand steps are moves from one playbook:
  - move or rename a file or folder;
  - add, rename or drop a field or heading;
  - split one file into many;
  - merge many into one;
  - change a file's format;
  - retire a line or key.
  The update skill walks the steps with the owner, and the shape check confirms nothing is left off-template after them. `jig.py` holds no code that makes a move, and the smoke no case that converts a file.
- [ ] The first migration is 1.0.0's own, from the last pre-1.0 release's layout, written as hand steps in `dist/notes-1.0.0.md`. Migrations are squashed into one at each major version.
- [ ] `/jig:update` is rewritten around the refresh, the shape check and the playbook.

**What blocks an update** (from the staged `bug-update-refuses-worktrees.md`; its whole text is in git at 1ca2a15). `jig update` plans first, then decides what blocks that plan:

| The plan | Open jobs | Worktrees |
|---|---|---|
| changes only this clone's git folder: hooks, gate scratch | don't block | don't block |
| also changes or adds tracked files, all staying at their paths (the refresh alone) | block | don't block |

- [ ] The reported symptom is gone: current version, stale hooks only, a clean leftover worktree. The dry run exits 0 with no refusal. `--apply` rewrites the hooks, and the worktree and its branch are unchanged. The same holds with an open job, with a worktree record whose folder is gone, and with a worktree outside the repo (smoke).
- [ ] A plan that only replaces `jig.py`: a worktree doesn't block it and stays. An open job does, and the refusal says neither "moves" nor "behind" (smoke).
- [ ] A clean leftover gate checkout beside a clean worktree: `--apply` removes the gate checkout and keeps the worktree. One with a tracked edit or a merge in progress is left alone and named. Update never removes it (smoke).
- [ ] The hand steps of a migration that moves or removes a file say to close every job and remove every worktree first, and the shape check refuses to stamp while one is open (smoke).
- [ ] Each refusal's first line gives the true reason, and says "behind" only when the version is lower (smoke).
- [ ] `plugin/skills/update/SKILL.md` says when each refusal applies.

**Steps after a migration** (from two field reports of 2026-12-03 and 04, on 0.19.0 updates).
- [ ] The repo's `check.sh` runs from the repo root wherever its migration puts it: the template finds the root from git, not by climbing a fixed number of folders, so a hand step that moves the script leaves no `cd` that depends on its depth (smoke: with the script moved, the check's first command runs at the root).
- [ ] After a migration that changes `.jig/process/config.json`, the next commit recording `findings` passes: the update skill's next step is one commit holding both the findings and `AGENTS.md`'s regenerated header (smoke: a pararepo whose config just changed commits its findings).

**Every part.**
- [ ] `marketing/FEATURES.md` has rows for numbered hand migrations, the shape check, `copy-in/` and skills shipped in jig, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs where the release does.

## Out of scope
- Removing old shapes and the command audit: `trim`, before this.
- Code that converts a repo's files: none is written (the owner, 2026-12-10).
- The roadmap-edit report's §1 (`superseded_kept`) is `superseded-records`'s, and its §3 (`Scope:` lines checked from trunk) was built by `item-ids`.
- `jig status` naming leftover worktrees (the owner, 2026-12-02: "leave out the leftover list"), and removing any worktree or branch.

## Touches
- `plugin/templates/jig/jig.py`
- `plugin/templates/jig/process/templates/**`, `plugin/templates/jig/process/copy-in/**` (new)
- `plugin/templates/AGENTS.md`, `plugin/templates/CLAUDE.md` (moving into `copy-in/`)
- `plugin/templates/skills/**` (becoming plugin skills), `plugin/skills/**`
- `tests/**`, `docs/**`, `marketing/FEATURES.md`

## Decisions
- The owner, 2026-12-01: `copy-in/` lives in `.jig/process/`.
- The owner, 2026-12-03, on the PC's report that old worktrees block an update: "add the worktree fix to update-1-0". It takes the place of "then the update fix as its own" from the same day.
- The owner, 2026-12-04, on two update steps from the field reports that outlive 1.0 (the check script's first `cd`, and findings refused until the header is regenerated): "add both to update-1-0's Done when".
- The owner, 2026-12-01: skills live in jig by default. Moving non-essential ones to a separate collection was considered, and the owner leans against it.
- The owner, 2026-12-04, placed the roadmap-edit report's §2 here.
- Interpreted: "We should adopt the standard of versioned migrations" (2026-12-01) and "do the migration by hand and only check after that the docs were in the right format" (2026-12-10) are one design: versions stay numbered and stamped, and each is hand steps plus the shape check, so the playbook's mechanical moves leave `jig.py`. With no move made by update, the worktree table's third row ("moves or removes a file") has no plan to block, and the hand steps carry it instead.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
