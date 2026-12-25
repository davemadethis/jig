# Handoff: family-machinery-goes

Commit: 94131deb541d0763630b74d88032cdbd64f0fd17
Date: 2026-12-25
Spec: .jig/project/specs/family-machinery-goes.md
Id: 01MAK8DZ5805E1XRSSFKEF4Y0M
Deferred: .jig/process/deferred/family-machinery-goes.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: no review: docs-only change, waived by the owner

## Built
What tied a pararepo to its metarepo is gone from jig: `jig propose`, `jig family`, `jig move-in`, `jig sync` on a trunk, the buffer, the cache, pointers, pins, the `pin-bump` kind, `jig init --meta` and `--para`, and the two family rulesets. One repo asks another for a change by staging a file there, and relies on its text through the cites list. `jig update` lists what an older jig left, each with its hand step, and converts nothing.

| Lines | trunk 49ff49da | this branch |
|---|---|---|
| `jig.py` | 24028 | 20940 |
| `tests/smoke.sh` | 14404 | 12348 |
| the rulesets | 2919 | 2474 |

Where the job began, b0ab7248: 23571, 13757 and 2821.

What the gate should know, beyond the list above:
- **Enforcement is looser in a metarepo.** M5 (each merge on trunk was reviewed), M6 (ids in a merge's subject) and the check that a tag came from `jig release` went with the family rulesets. M1, M2 and M4 stay. M3 is now C2, and holds only where the config sets `"held": true`.
- A family's keys are written into the config by hand: no `jig init` writes a metarepo or a pararepo.
- In a pararepo `jig roadmap draft`, `edit`, `hold` and `unhold` refuse, naming the file to stage. The metarepo's own `edit` may change any section.
- `jig move` up stages as the other directions do, and step 2 lists the metarepo's citations of what moved, to fix by hand.
- `jig update` takes a citation in prose as settled once the cites list has a row for that file, not for that section.
- "Newer wins" is no longer a rule of its own.

## Done-when evidence
- `jig propose` and `jig family` unknown; sync takes nothing in: smoke `kinds` ("jig propose and jig family are unknown commands") and `staging` ("sync: on a member's trunk it is refused as no job branch, fills no cache and takes nothing from the docs repo"). `jig move-in` is an `invalid choice` too, by hand.
- Plain search of `jig.py`: only what the spec line excepts, `buffer.md` (line 78), the buffer folder (17304) and `contract_paths` (147).
- The two rulesets are gone; their names stay only in `GONE_RULE_FILES`, by which update removes them, and in the smoke case for that.
- `pin` or `contract_paths` in a config refused, naming the key: `kinds`, "the hook refuses a config holding".
- `jig update` lists each leftover, and none once removed: `update`, "lists each thing an older jig tied repos with" and "with each removed by hand".
- `pin-bump` refused: `staging`, "a staged file of kind pin-bump is refused as an unknown kind".
- A docs repo refuses code and a direct commit on trunk: `metarepo`, "meta M1: a source file outside .jig/ is refused" and "meta M4: a direct commit on main is refused".
- Of the sections the spec names, `pararepo_commands`, `sync_buffer`, `buffer_answered`, `pointers`, `pin_bump`, `family_report`, `meta_shape` and `movein` are gone; `metarepo`, `pararepo` and `claims` hold only what exists.
- Line counts: the table above.

Test sections, through the queue, each at its last run with 0 FAIL:
- At 2e0d66fa, both syncs in: `check.sh` rc 0; `frozen removals rules` 119 PASS; `merge_after_sync rig` 63. The commits since cut three clauses of `docs/`.
- At ad0c5374, the first of the two syncs in: `check.sh` rc 0; `firmware update systems help svg hardware` 147; `release autostart workflow next` 162; `homes survey decisions staging_batches worktrees` 253; `inbox privacy data items` 203.
- Before those syncs, on the branch: `move moves family_items rig_batch metarepo staging kinds slash_names holds roadmap family roadmap_edit ideas_meta supersede grant touches_terms glossary_form cheaper_rounds page_contract phase_types feedback findings cites agents_lines structure decide pararepo waiting touches ideas boundary close headings ideas_labels labels claims designer families export spaces r6_ints repos ledger_rows entry_globs report_fixes meta_docs glossary`.
- Not run on this branch: `merge_derived board_split worktree_setup r6_takes check_levels role_line rig_speed versioning queue folders utf8 python crlf git_env`. A search found no case in them that reads something this job removed.

## Review
Round 1, review-work ..9b1f6401: 1 blocking (step 2 of `jig move` listed the wrong citations of the metarepo; fixed). taken: 6 should-fix, 4 optional; deferred: 0
Round 2, review-change 9b1f6401..614b1fd0: 1 blocking (the same list missed a citation first on its line, second on it or wrapped; the matcher now reads the whole file). taken: 1 should-fix, 1 optional; deferred: 0
Round 3, review-change 614b1fd0..d4695720: 0 blocking. taken: 2 should-fix, 1 optional, and one case of a second; deferred: 1
Round 4, review-change d4695720..2e0d66fa (round 3's fixes and both syncs): 0 blocking. taken: 1 should-fix; deferred: 1
Round 5, 2e0d66fa..94131deb: no review: docs-only change, waived by the owner's standing rule. Three clauses cut, each for what this job removed:
- `docs/commands.md`, `jig survey`: "in a metarepo, it also lists what it holds that is one pararepo's". `cmd_survey` prints no such list.
- `docs/commands.md`, `jig mark`: "(led by `BOARD: ` in a metarepo)". No code writes that lead.
- `docs/hooks.md`, commit-msg: "and checks a metarepo's commit subjects". The hook's branch in `jig.py` runs the idea, held-item and grant checks alone.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: the removed commands, action words and flags, with their inventory rows, and the `jig sync`, `jig survey` and `jig mark` lines   (16 files)
- [x] docs/data.md — no change because it states only that a pararepo's schema name is its metarepo's, which is as it was   (1 file)
- [x] docs/hooks.md — updated: commit-msg checks no metarepo's subjects   (1 file)
- [x] docs/jobs.md — updated: R5 has no `pin` or `propose/` exception   (6 files)
- [x] docs/metarepos.md — updated: rewritten around staging and the cites list   (6 files)
- [x] docs/records.md — updated: the buffer is out of the ledgers, and a roadmap moves by hand   (10 files)
- [x] docs/workflows.md — updated: the steps that proposed, bumped a pin or synced a trunk are out   (8 files)

## Shared files changed
- `plugin/templates/jig/jig.py`, `tests/smoke.sh`: the machinery and its cases, and by hand in both syncs, the firmware ruleset, the hazard gate and R9 kept beside what went.
- The rulesets: `rules-docs.md` takes what survives of the two deleted ones (Cites, A docs-only repo); `rules-roadmap.md`, `rules-staging.md`, `rules-jobs.md` and the others lose what named the machinery.
- The skills and docs that named a proposal, the buffer, a pointer or a pin.
- `CHANGELOG.md`: one Breaking line under Unreleased, Removed, with the hand steps.

## Test by hand
Nothing: each behavior is a command's output, which the smoke sections cover. Before the release, `jig update` in one real pararepo shows its own leftovers to settle by hand.

## Left
Nothing on this job. Two later specs find part of theirs done:
- `roadmap-entries`: a pararepo's `jig roadmap draft`, `edit`, `hold` and `unhold` already refuse and name the `kind: roadmap` file to stage in the metarepo.
- `moves-by-hand`: `jig move-in` and its `movein` section are gone, and `jig move` has no proposal or pointer branch; it stages in every direction. `jig move` between repos and its sections `move` and `moves` are still there.

`marketing/FEATURES.md` lives in the trunk checkout; the rows to drop or change went to the hubnode.
