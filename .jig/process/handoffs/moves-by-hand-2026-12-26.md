# Handoff: moves-by-hand

Commit: 16aae854e3c098a07ab5f0e2dde1ebf2360c3b6f
Date: 2026-12-26
Spec: .jig/project/specs/moves-by-hand.md
Id: 01MAK8E19JQ4Z7RGPSXRGKSSC0
Deferred: .jig/process/deferred/moves-by-hand.md
Review: tier and effort not recorded
Ran: opus at 2
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
`jig move` is gone. A move between any two repos is two specs and hand steps: the receiver's file
carries `moved-from: <sender>`, and the sender's spec for the deletion waits on it by
`after: <receiver>:<item id>`. `jig staging check` refuses the first while the sender holds no such
spec, and warns when the sender isn't on the machine. The second reader is defined once, in
`rules-staging.md`, and the skills point there.

`jig.py`'s `moving` section went from 364 lines to 0. The spec's 938 was out of date: the section was
428 lines when the job began and 364 at its last sync. `glossary_rules`, `roadmap_headings` and
`list_base`, which only sat in it, stay under a heading of their own. `jig.py` went from 21,175 lines
to 20,443.

What read the changelog's move lines, traced:
- Stays: `moves_in`, and what reads it: the deletion rules for a record and an idea, `jig decision`,
  `hold_chain` and `jig reading-list --claims`.
- Goes: the `moved from` lines and their readers, and the hook's check that the other end answers.
- Gone before this job, with `roadmap-entries`: the roadmap's readers of a moved page.
- Unrelated and untouched: `map_unmoved`, which is about pages moved inside one repo.

Interpreted: the hook's checks on the changelog's `moved to` and `moved from` lines go with `jig move`
(the hubnode accepted it).
Interpreted: one line, `moved to <repo>/<path>`, stays as the way out for a record or an idea with
nothing to replace it; a deletion with neither is still refused (the hubnode accepted it).
Interpreted: the second reader's section is in `rules-staging.md`; the other skills point to it, the
stage and reviewer skills to the plugin's own copy, which is there with no repo open (the hubnode
accepted it).
Interpreted: another repo's item frees a wait only when it is done there. One dropped, or split with a
piece dropped, no longer does. This covers every wait between repos written `<repo>:<item id>`, not
only moves: the owner takes such a wait off by hand (the hubnode accepted it).
Interpreted: a roadmap doesn't move by two specs. The section points at `rules-roadmap.md`, A roadmap
moves by hand (the hubnode accepted it).

## Done-when evidence
- `jig move` and `jig move-in` are unknown commands, and `docs/commands.md` has neither: smoke `kinds` PASS.
- `jig staging check` on `moved-from:` passes with the sender's half and refuses without it, naming the
  `after:` it needs: smoke `repo_waits` PASS, in two throwaway repos.
- With the sender absent it warns and exits zero: smoke `repo_waits` PASS.
- `jig open` refuses the sender's deletion while the receiver's half is staged, specced, dropped, split
  with a piece dropped, or split in a commit naming no ids, and opens it once done: smoke `repo_waits` PASS.
- The second reader is one section and its questions are nowhere else in the rules or skills: smoke
  `staging_batches` PASS.
- The smoke sections `moves` and `move` are gone (`movein` went before this job): `tests/smoke.sh --list`.
- The `moving` section's line count, before and after: under Built.
- Sections run through `jig queue`, each last run PASS: `repo_waits`, `family_items` and `staging_batches`
  on 0dfa3bc2; `glossary` and `roadmap` on 17d57f05; `decisions` on 0773ac56; `items` and `staging` on
  e6e6ad9c; `ideas`, `kinds`, `help`, `supersede`, `glossary_form`, `rig`, `update`, `release`, `claims`
  and `wave` on 7fd350f6 or later. `check.sh` rc=0 on 0dfa3bc2. After it only `docs/metarepos.md` changed.
- Not run: the full suite.

Changed tests, existing cases only:
- `moves` (40 cases) and `move` (29): dropped with the command and the hook checks they tested. Source: the
  spec's Done when. What stays is tested by new cases: a record leaving by its move line in `decisions`, an
  idea in `ideas`, the two halves and the wait in `repo_waits`.
- `staging_batches`: three cases on the stage skill's own second-reader text became three on the one
  definition in `rules-staging.md`. Source: the spec's Decisions, "don't duplicate, just call the same function".
- `glossary`: the table-row case no longer calls `pointer_gap`. Its other callers were `move_rules` and
  `moved_from_rules`, the hook's checks on move lines, so it went with them. The case still asserts that a
  table row is no term.
- `tests/roadmap.py`, the roadmap fixture: it names its files by a `slug` of its own. It called
  `move_slug`, whose other callers were `cmd_move` and `move_state`.
- The assertion corrected in 0773ac56 is in `decisions`' `moved:` case, which this job added, so no existing
  test changed there. It asked `jig decision 1` for the place its successor moved to; for a deleted record
  the command names the successor only, on main too.

## Review
Round 1, review-work bbb1cf91..65da00f9: 2 blocking (a dropped half freed the deletion; `docs/commands.md`
still documented `jig move`), both fixed. taken: 3 should-fix, 4 optional; deferred: 0. The fourth optional is
the rows of `marketing/FEATURES.md`, which git ignores: their text went to the hubnode.
Round 2, review-change 65da00f9..7fd350f6: 0 blocking. taken: 1 should-fix, 1 optional; deferred: 2.
Round 3, review-change 7fd350f6..17d57f05: 0 blocking. taken: 1 should-fix, 1 optional; deferred: 2.
Round 4, review-change 17d57f05..0dfa3bc2: 0 blocking. taken: 0; deferred: 2.
There were four rounds, one past the owner's limit of three: round 3's should-fix, a regression in round
2's fix, was taken instead of deferred, and jig refuses a handoff on an unreviewed fix.

16aae854, after round 4, was not reviewed: its review was waived, under the owner's standing rule for
docs-only changes. It replaces Moving claims in `docs/metarepos.md`, which still documented `jig move`; the
fold-in found it, after four reviews had missed it. What each sentence states:
- "Anything moves between two repos, … by two specs, on your yes.": `rules-staging.md`, Moving between repos, its lead.
- "The receiver's says what lands there and names the sender in `moved-from:`.": the same, step 1.
- "The sender's says what is deleted, and waits on the receiver's.": the same, step 1.
- "`jig staging check` refuses the first while the sender holds no such spec": `sender_half`, jig.py:13542.
- "and `jig open` refuses the second until the first is done.": `waits_left`, jig.py:14598, read by
  `spec_waits`, jig.py:2183; step 3.
- "References are found by a search of both repos and rewritten by hand": the same section, step 4.
- "and a second reader checks both ends before the deletion is committed.": the same, step 5.
- "A roadmap has its own hand steps": `rules-roadmap.md`, A roadmap moves by hand.

## Fold-in
- [x] docs/commands.md — updated: the `move` line and its four inventory rows are gone   (4 files)
- [x] docs/data.md — no change because it describes the data module, which this doesn't touch; it names no move   (1 file)
- [x] docs/hooks.md — no change because it never named the hook's checks on move lines, and says nothing this changed   (1 file)
- [x] docs/interoperability.md — no change because its staging text (attachments, `propose`) still holds; it names neither `jig move` nor `moved-from:`   (2 files)
- [x] docs/jobs.md — no change because it describes jobs and shares, and names no move between repos   (2 files)
- [x] docs/metarepos.md — updated: Moving claims became Moving between repos, and the wrong-repo line says two specs by hand   (1 file)
- [x] docs/records.md — no change because it says how an item ends in its own repo, which is as it was   (5 files)
- [x] docs/workflows.md — no change because it describes the roles and flows, and names no move between repos   (4 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `jig move` out, the `moved-from:` check and the wait's rule in.
- `rules-staging.md`: the second reader and the hand steps. `rules-decisions.md`, `rules-workflow.md`,
  `rules-roadmap.md`: what named `jig move`, and the wait's rule.
- The stage, reviewer and hubnode skills: they point at the one definition of the second reader.
- `docs/metarepos.md`: the two places that named `jig move`.
- `CHANGELOG.md`: a Breaking line under Unreleased, Removed.
- `docs/commands.md`: the removed command's line and rows.
- `tests/smoke.sh`: the removed sections and the cases named above.
- `tests/roadmap.py`: the fixture's `slug`.

## Test by hand
Move one page between two repos by `rules-staging.md`, Moving between repos, and watch `jig open` refuse
the deletion until the receiver's note lands.

## Left
Nothing on this job. At the merge the hubnode takes `moves` and `move` out of the `metarepos` system's
tests in `.jig/process/systems.json`, which only main changes.
