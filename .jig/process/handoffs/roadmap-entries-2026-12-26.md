# Handoff: roadmap-entries

Commit: 7e02972df751a23840bee10c8276608b49caea50
Date: 2026-12-26
Spec: .jig/project/specs/roadmap-entries.md
Id: 01MAK8E0H3DVPZAH0B8RNR9D7V
Replaces: .jig/process/handoffs/roadmap-entries-2026-12-25-2.md
Deferred: .jig/process/deferred/roadmap-entries.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
- A scope's list of work is `entries`; its `touches` and `labels`, `jig roadmap --label` and every reader of them are gone. A roadmap holding a removed field is refused at commit, naming it, and `jig update` lists it with its hand step.
- An item's `after:` may name another repo's item, `<repo>:<item id>`: `jig open` reads it on that repo's trunk and refuses until it has ended, or names the repo as not reached.
- A family whose docs-only head has a roadmap has that one: `jig roadmap` in a member prints it, the hook refuses a new one there, and a file a member still has is named as left over, with its hand step. Where the head has none, each member keeps its own.
- Each entry's state is read on its own repo's trunk as the command runs. The end messages, `jig roadmap record`, the `ended` list and the post-commit hook that sent them are gone. An item split or joined in a member reads under way everywhere until each item it became has ended.

## Done-when evidence
Every section below ran through `python3 .jig/jig.py queue -- bash tests/smoke.sh <sections>`; none printed FAIL in its last run. `.jig/process/scripts/check.sh` → rc 0. `roadmap`, `update`, `staging_batches`, the check and the hubnode's sections ran after the last change to jig.py (one message); the other sections ran before that message changed.

- 1, removed fields refused: `roadmap`, "the hook refuses a scope's old fields, naming each". The search of jig.py, the rules and the skills finds no scope's touches or label but `jig update`'s list of what to delete; every other hit is a decision record's Touches, a spec's, or an idea's labels.
- 2, `entries` in `jig roadmap` and `--json`: `entries`, `family_items`.
- 3 and 4, another repo's item, and that repo not reached: `repo_waits`, in two throwaway repos.
- 5, a member prints the head's roadmap and holds no file: `family`.
- 6, a staged `roadmap` file from a member checks and lands in the head: `family_items`.
- 7, done in a member shows in the head and every member, and not reached with it moved away: `family`, `family_items`.
- 8, `jig roadmap record` unknown and nothing pushed or printed at an item's end: `family_items`; `grep -nE "send_ends|end_branch|jig/messages" plugin/templates/jig/jig.py` prints nothing.
- 9, draft and edit on the renamed field: `roadmap_edit`.
- 10, sections: `labels` is gone, `holds` is now `entries`; `touches`, `touches_terms` and `ideas_labels` hold only decision records' Touches and ideas' labels, which stay.
- Sections run: roadmap, update (181 PASS); roadmap, entries, repo_waits, waiting (230); family (37); families (19); roadmap_edit, family_items; page_contract, phase_types, boundary, ideas_labels, touches,touches_terms, moves, move, inbox, items, waiting, next, cites, slash_names, homes (576); metarepo,staging, pararepo, update, families, rig, wave, rig_batch, rig_speed, structure, decide, decisions, repos (383, and one FAIL in `families` that main has too, fixed here and passing in its rerun).
- staging_batches (36 PASS) and the check again at a39e8105. The spec changed what one of its cases asserts ("header: a quoted id, a bracketed list…"): `app:<id>` in an `after:` is another repo's item now, read by `after_repos`, no longer a file's name read by `after_names`.
- Run by the hubnode in the gate's checkout of 32b7139d, before that test changed: grant, report_fixes, feedback, cheaper_rounds, designer, glossary, folders (174 PASS, 0 FAIL); survey, board_split, agents_lines, worktrees, ledger_rows, release, data (156 PASS, 0 FAIL); merge_after_sync, merge_derived, worktree_setup, removals, rules, workflow, git_env, export (225 PASS, 0 FAIL); ideas, ideas_meta, supersede, staging_batches, close, svg, findings (146 PASS, 1 FAIL, the case above).
- After the sync, at c637e81c: families, stored_paths, repos, export, designer, rig, wave, rig_batch, rig_speed (281 PASS, 0 FAIL); roadmap, roadmap_edit, family, family_items, entries, repo_waits, metarepo,staging, pararepo, staging_batches, items, update (485 PASS, 0 FAIL); report_fixes, python, next, waiting, inbox, help, slash_names (210 PASS, 0 FAIL); the check → rc 0. They cover every section main's side added cases to. Only docs/interoperability.md changed after c637e81c. The sections in the lines above that aren't in this one ran before the sync.
- Not run: the full suite as one run, which is the gate's.

## Review
Round 1, review-work 84a53633..32b686f2: 2 blocking (a split item read as ended and freed what waited on it; a smoke case called a deleted function), both fixed; taken: 4 should-fix, 2 optional; deferred: 1
Round 2, review-change 32b686f2..af754d0a: 0 blocking; taken: 1 should-fix (the order a family updates in), 1 optional; deferred: 1
Round 3, review-change af754d0a..1baa9f05: 0 blocking; taken: 1 should-fix (`jig update`'s step gives that order too); deferred: 0
Round 4, review-change 1baa9f05..276a2b31: 0 blocking; taken: 1 should-fix (the changelog sentence below); deferred: 1
276a2b31..bad2d4de was waived as docs only, not reviewed. It adds one sentence to CHANGELOG.md: "A pararepo's config change made before the metarepo's roadmap change is refused with the same words: untrack nothing, and commit it after that change." The code it states: in a pararepo with no roadmap of its own, the hook refuses a tracked staged doc the metarepo's roadmap doesn't hold, "is tracked, and …'s roadmap doesn't hold it" (jig.py:14173). The hubnode checked it against that code.
Round 5, review-change bad2d4de..a39e8105 (the first note and one test assert): 0 blocking, no findings; taken: 0; deferred: 0
Round 6, review-change a39e8105..c637e81c (the merge of main at 788b4644; one conflict, the section list in tests/smoke.sh, both sides kept): 0 blocking; taken: 1 should-fix (the sentence below); deferred: 1
c637e81c..7e02972d was waived as docs only, not reviewed. It adds one sentence to docs/interoperability.md, Read-only JSON: "In a metarepo without one, neither commits one, and `jig roadmap --json` prints a line of text in place of JSON." The code it states, both in jig.py: `ensure_roadmap` returns early where `load_meta(trunk)` is set, and the roadmap command prints "each repo of this family plans from its own" for a metarepo with none. The hubnode checked it against both.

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
- [x] docs/commands.md — updated: `--label` and `record` are gone; what `roadmap` prints in a pararepo, `item split` and `staging drop` there   (6 files)
- [x] docs/data.md — no change because it names no roadmap, entry, label or end message   (1 file)
- [x] docs/hooks.md — updated: the post-commit lines are gone with that hook   (1 file)
- [x] docs/interoperability.md — updated: what `jig rig --json` and `jig roadmap --json` do in a metarepo with no roadmap; its other lines name nothing this job changed   (2 files)
- [x] docs/jobs.md — no change because its line on waits ("everything the spec's own `after:` names") holds for another repo's item too, and nothing on it names a scope's fields   (2 files)
- [x] docs/metarepos.md — updated: one roadmap for a family, states read live, waits on another repo's item   (2 files)
- [x] docs/records.md — updated: `entries`, who keeps a roadmap, no labels on a scope   (4 files)
- [x] docs/workflows.md — no change because it names the roadmap only as what rig and a wave read, and its Messages section is the inbox, which stays   (3 files)

## Shared files changed
- plugin/templates/jig/jig.py: all of the above, mostly removals.
- plugin/templates/jig/process/rules/rules-{roadmap,staging,inbox,handoff,decisions}.md: the fields, waits, family roadmap and live states; an idea's labels are defined there without a scope's; the fold-in has no line for a scope.
- plugin/skills/{hubnode,drafter,init,fix}/SKILL.md and adopt/pages.md: each line that named a removed field or command, and which repos keep a roadmap. `rig` and `stage` needed no change.
- tests/smoke.sh, tests/roadmap.py, tests/roadmap_form.py: the sections and the fixture form for the new fields.
- tests/fixtures/roadmap-show/: labels leave the fixture because a scope carries none, and a2 and a3 swap in both charts because the chart had grouped scopes by label. It now lists a phase's scopes in the file's order.
- tests/smoke.sh, the `families` case "one reader: outside links_of": it now lets `tiers.get("family"` be read. This is a fix for a failure main has, carried here at the hubnode's request, not part of the spec.
- CHANGELOG.md, docs/{commands,glossary,hooks,interoperability,metarepos,records}.md: the same changes for a reader.
- marketing/FEATURES.md: the row was sent to the hubnode, who added it in the trunk checkout.

## Test by hand
In a family's member, run `jig roadmap`: it prints the head's roadmap with each entry's state. End an item there and run it in the head: it reads done with nothing run in between.

After this release is installed in this repo, by hand in one trunk commit: rename each `holds` to `entries` in `.jig/project/roadmap.json` (14 scopes; it has no `touches`, `labels` or `ended`). This job left that file alone, since the installed jig reads it.

In a family, update in the changelog's order: the head's update, then its config change; each member's update; the head's roadmap change; each member's config change.

## Left
Nothing on the spec. Four findings are in the deferred file.

Readings the hubnode confirmed: an idea keeps its labels; a head with no roadmap elects none. One it was told of: the hook refuses a new roadmap file in a member as soon as the head has one, not only once the head's holds the member's product.
