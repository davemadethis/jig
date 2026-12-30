# Handoff: three-folder-boundary

Commit: c4f0c6c9d8c84c08620736772858b4a091c8b45a
Date: 2026-12-30
Spec: .jig/project/specs/three-folder-boundary.md
Id: 01MANGK2YEFEZJW0YZPQYHYE2C
Deferred: .jig/process/deferred/three-folder-boundary.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
- `docs/interoperability.md` says which three folders every flavor's dotfolder holds, what another repo may read in each, and what private means. An item's state in a repo of another flavor is asked through that repo's launcher.
- `jig init` writes `flavor: jig`. `init` run again, `jig update` and `jig survey` name a required key the config lacks, with its hand step. `jig survey` also lists a missing folder of the three.
- `jig repos` reads the config of whichever flavor's dotfolder a repo has, and prints the flavor. `jig repos add` refuses a config that can't be read, lacks a required key or gives `name` or `flavor` a wrong value, and a repo with two dotfolders; the list marks each and exits 0.

## Done-when evidence
Smoke below is `python3 .jig/jig.py queue -- bash tests/smoke.sh repos survey update board_split stored_paths kinds family`: rc=0, 191 PASS, 0 FAIL (`grep -c PASS` on its output). It ran on the code and tests of c4f0c6c9, before that commit's last wording edits to `docs/interoperability.md` and the spec.

- The page states the boundary: `docs/interoperability.md`, Three folders and Declaration.
- init writes the folders and the four keys: `PASS  init: config.json holds the settings, no jobs and no log; jobs.json is empty`, and `PASS  survey: with the three folders, the four keys and the map in place, none is listed`.
- repos reads name and flavor, keeps unknown keys, refuses a missing key: `PASS  repos add: a repo of another flavor is added under the name its own config gives, and nothing in it changes`, `PASS  repos add: a config without a required key is refused, naming each missing key and its hand step, and the list is untouched`, `PASS  repos: a repo behind stops no other command, and a write keeps the keys jig doesn't know`.
- The hook refuses `kind`, `type`, `members`: ``PASS  kinds: the hook refuses a config holding `type`, null or not, naming the key and its hand step``, and the same line for each of the other two. The cases were there before this job.
- survey lists a missing folder or key, and reads the map in its new place only: `PASS  survey: a missing folder and a missing required key are listed, the key with its hand step`, `PASS  survey: a map only at its old place is listed as a leftover, and what it says is not read`.
- `marketing/FEATURES.md` row: the file is gitignored, so it is in no commit here. The hubnode wrote it from this job's text; review 1 saw it in the trunk checkout.
- Check: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` on the tree of c4f0c6c9, rc=0.
- Test sections run: repos, survey, update, board_split, stored_paths, kinds, family, as above; homes and rules passed on the tree of 79840153, and not since. There is no `init` section: init's cases are in `board_split` and `rules`. Not run: the complete suite, nor `help`, `slash_names` and `export`.
- `tests/smoke.sh § board_split, init: config.json holds the settings`: its key list gains `flavor`, and it asserts flavor, name and trunk ← Done when 2.
- `tests/smoke.sh § repos, the jigdev fixture`: its config gains `flavor`, `version` and `trunk` ← Done when 3.
- The first run's fourth failure, the behind-repo row in `repos`, was that new case's own mistake: it expected `tools` to print as an ortho, and `tools` is a meta in that section. It checks `jigdev` now.

## Review
Round 1, review-work main..79840153: 0 blocking, 3 should-fix, 3 optional, 1 scope question; taken: 3 should-fix, 3 optional; deferred: 0.
The question, whether specs can be private while a wait needs an item's state, was answered by the hubnode; it is an `Interpreted:` line in the spec.
Round 2, review-change 79840153..c4f0c6c9: 0 blocking, 0 should-fix, 1 optional, 1 scope question; taken: 0 should-fix, 0 optional; deferred: 1.
Its question is three gaps in how an item's state is asked, all in what `cross-flavor-interop` builds: they are under Left.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/board.md — updated   (1 file)
- [x] docs/commands.md — updated   (2 files)
- [x] docs/family.md — no change because it says the kind is read from the config and points to the Interoperability page, both still true; the family code is unchanged   (1 file)
- [x] docs/interoperability.md — updated   (1 file)
- [x] docs/jobs.md — no change because it doesn't name the config's keys; only the key list in rules-jobs.md gained one   (1 file)
- [x] docs/registry.md — updated   (2 files)
- [x] docs/survey.md — updated   (1 file)
- [x] docs/update.md — updated   (1 file)

## Shared files changed
- `docs/interoperability.md`: the boundary, and Differences in jig.
- `docs/commands.md`, `docs/registry.md`, `docs/survey.md`, `docs/board.md`, `docs/update.md`: what the commands now print.
- `src/jig/board/board.py`: the `flavor` default and `missing_keys`. `src/jig/registry/registry.py`: `dotfolder` and `declared`. `src/jig/commands/main.py`, `src/jig/survey/survey.py`, `src/jig/update/update.py`: their readers. `plugin/templates/jig/jig.py`: the build.
- `rules-repos.md`, `rules-jobs.md`, `plugin/skills/repos/SKILL.md`: the new key and what refuses.
- `CHANGELOG.md`: two lines, one Breaking. `tests/smoke.sh`: the cases above.

## Test by hand
Run `jig repos` on a machine with repos of more than one flavor: each row has its flavor, and a repo whose config lacks `flavor` has a `refused:` line and stops nothing.

## Left
Nothing on this job's spec. After the merge, this repo's own config needs `"flavor": "jig"`, by hand on trunk, at its update.

For `cross-flavor-interop`, which builds the reads across flavors:
- An item in no scope: `roadmap --json`, as the page describes it, gives no state for one, and a wait may name one.
- A member with no roadmap of its own answers `roadmap --json` with its head's. A head that asks such a member of another flavor could be asked back, without end, unless a launcher answers only for the items its own repo holds. Read from the page and the code by review 2, not run.
- That spec still says each entry's state is "read straight from the member that holds the item", which the page now rules out for a member of another flavor.

Not this job's: `jig survey` ends in a traceback on a `.jig/process/config.json` that isn't valid JSON. Review 2 found that trunk does the same.
