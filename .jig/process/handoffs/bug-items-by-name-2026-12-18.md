# Handoff: bug-items-by-name

Commit: fe8fb7528eae4f35af12d58ed3ef49b7bec3b798
Date: 2026-12-18
Spec: .jig/project/specs/bug-items-by-name.md
Id: 01MA2XE1G8PG5T75GA4RMQDX52
Deferred: .jig/process/deferred/bug-items-by-name.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
One reader names every item: `item_names` (id → the live file's stem, else the stem of the newest note's `Spec:` carrying the id, else the file its resolve, drop, forward, split or join line names), and `family_item_names` across a family. `jig roadmap` (text, chart, waits), `jig item show` (`name (id): …`), rig's next step, placements (`No phase/<name>`) and waits, `jig take`'s next/skipped/paused lines, `jig next`'s scope line and the scope gate's refusal name items through it; an id follows a name only where two items in one output share it. `--json` keeps ids and adds `name` (roadmap holds and No phase entries) and `names` (rig). Split and join body lines are `split|join <file> into <ids> (<id>)`; END_SUBJECT reads both forms. `jig update`'s hand list offers one id per closed spec across all its notes (a note's existing `Id:` first), partial notes "name" the spec, and the roadmap line names that id. rules-roadmap.md Items says how an item is named.

## Done-when evidence

- Closed specs read by name, no ULID: smoke roadmap "names: two specs held in scopes, handed off and closed: jig roadmap and its chart name them, done, with no id" (`    1. store-and-buy-pages  done`, chart `1. store-and-buy… done`): PASS.
- `jig item show <id>` → `store-and-buy-pages (<id>): this repo, done` and `  held by alpha/store`: smoke roadmap "names: jig item show leads with the closed item's name…": PASS.
- Live spec leads with its name: smoke roadmap "names: a live spec's line leads with its name…" and the rewritten `1\. s1 +specced$` case: PASS.
- Resolved into a page, dropped, forwarded, each by stem: smoke holds "holds names: a held doc resolved into a page … done, and a dropped one … cancelled"; family_items "the forwarded item, gone from the metarepo's trunk, still reads by its staged file's stem there": PASS.
- Split/join write the file; old-form line still ends as cancelled: smoke items "jig item split puts the new ids…" (`split h.md into …`) and "an item ended by a split reads by its old file's stem, and one ended by a body line from before…": PASS.
- Metarepo names a pararepo's live spec and after its recorded end: smoke family_items "the metarepo's roadmap and its chart name a pararepo's live spec by its stem" and "once the pararepo's note ends it and the end is recorded…": PASS.
- Wait on a held entry by name: smoke roadmap "names: … a wait on a held entry names it" (`after alpha/links/link-pages`): PASS.
- rig's next step and placements by name, commands keep id/file: smoke roadmap "names: rig's next step names the spec it offers…", "names: rig's No phase placement names the entry…"; rig cases `next    No phase/offline (No phase)`; rig "rig's text names the entry w waits on, and --json keeps its id in waits_on". take's next/skipped by name and `jig next`'s scope line: smoke stubnode cases (`next: one`, `skipped: two is paused`, `skipped: two|four is done elsewhere`, `Scope alpha/s; two:`): PASS.
- `--json` `name` beside `entry`: smoke roadmap "names: a live spec's line…" and "names: two items one output names alike…" (No phase): PASS.
- update: one id over two partial + one full note, same id on the roadmap line; an existing `Id:` offered to the others: smoke update "items by hand: a spec's notes, partial or not, are offered one id…" and "…with one of a spec's notes carrying an Id:…": PASS.
- Same name twice → each followed by its id: smoke roadmap "names: two items one output names alike are each followed by their id…": PASS.
- rules-roadmap.md Items carries the naming rule; entry_cell's docstring changed: in the diff.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0. Sections run through `jig queue`: roadmap, holds, items, family_items, rig, update, stubnode, family, close, page_contract (last runs: roadmap holds rig close page_contract 320 PASS 0 FAIL; stubnode holds rig family_items roadmap 370 PASS 0 FAIL; items family_items update stubnode family all PASS).

## Review

Round 1, review-work 91c32f9c: 2 blocking (B1 `jig next`'s scope line printed the bare id; B2 no smoke for resolved/dropped/forwarded names and take's skipped lines), both fixed in fe8fb752; taken: 1 should-fix (S3 rig --json kept ids), 1 optional (O6 rules wording); deferred: 2 (O4, O5).
Round 2, review-change 91c32f9c..fe8fb752: 0 blocking; taken: 0; deferred: 2 (O1, O2).

## Fold-in

- [x] docs/commands.md — updated: `jig roadmap` lists entries by their item's name, `--json` gives id and `name`; `item show` prints each item's name and id   (1 file)
- [x] docs/data.md — no change because it describes no roadmap or item output   (1 file)
- [x] docs/hooks.md — no change because the hook's behaviour is unchanged (END_SUBJECT reads the old split/join line as before)   (1 file)
- [x] docs/jobs.md — no change because it says nothing of how take, next or the gate name a scope's entries   (1 file)
- [x] docs/metarepos.md — no change because it describes holds and recorded ends by id, which stay   (1 file)
- [x] docs/records.md — no change because it describes the roadmap file and its holds by id, which stays ids-only   (2 files)
- [x] docs/workflows.md — no change because it names no item output   (1 file)

## Shared files changed

- plugin/templates/jig/jig.py: the reader and every printer named in the spec's Touches.
- tests/smoke.sh: the cases above, and cases that read ids from `jig roadmap`/rig text moved to names or `--json`.
- plugin/templates/jig/process/rules/rules-roadmap.md: Items says how an item is named; split/join's body line.
- marketing/FEATURES.md: gitignored, trunk checkout only; the Items row's new text was sent to the hubnode, who landed it there.
- docs/commands.md, docs/glossary.md, CHANGELOG.md (common): the fold-in and an Unreleased Changed line.

## Test by hand

In a repo with a held spec, hand it off and `jig rig --close`: `jig roadmap` and `jig roadmap show` print the spec's name, done, with no ULID; `jig item show <id>` leads with the name.

## Left

Nothing on this job. Deferred findings are in the deferred file.
