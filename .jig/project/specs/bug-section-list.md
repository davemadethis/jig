---
id: 01MAREX6126XHCMCBJ8C54C65V
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-section-list.md
source: /jig:fix, 2026-12-25, from a report by a repo on jig
joined-from: 01MARJ6XB7CC02PZJRSXQZ39WW
---
# bug-section-list: smoke lists its sections one a line, so two jobs that add one don't meet

Source: a repo on jig, 2026-12-25: "Every job that adds a test section edits the same line, and syncs stop on it"
Rests on: none

Build after `walkthrough`
Build after `roadmap-entries`

## Why
1. Why do syncs stop on `tests/smoke.sh`? In most of them the conflict is `UNITS="…"`, the one line naming all 87 sections.
2. Why does every job edit it? A section runs only if that line names it, so adding, removing or renaming one changes the line.
3. Why does that conflict when the jobs change different names? git merges by line, and all the names are on one.

## Givens
- [seen] Every job-side sync merged from 2026-12-18 to 2026-12-25, replayed with the append files left out: 131 syncs, 37 needing a hand, 27 of them in `tests/smoke.sh`, 22 on `UNITS`. In 12 it was the only conflict in any file.
- [seen] The same merges of `tests/smoke.sh` with the names one a line, in file order: 9 conflict instead of 27, and those 12 syncs need no hand. With no list at all, 9 too. Over the repo's whole history: 65 today, 34 one a line, 34 with no list.
- [seen] So the report's reason against one a line, that "neighbouring additions still conflict", doesn't hold here: two jobs whose names meet in the list mostly added their sections at one spot in the file too, and conflict there with or without it.
- [seen] A sync resolved by hand needs a review-change (`rules-workflow.md`, Workflow); a clean one needs no review.
- [seen] Nothing outside `tests/smoke.sh` reads `UNITS` or its order. Inside, one reader needs it on one line: `pick=$UNITS`.
- [seen] The order sets no result: each unit runs in its own process, folder and home. It sets the print order, which the file's header already calls "file order" and is not.
- [seen] For time, `SLOW` starts the slow units first and stays. After it, the last ten units to start are, on trunk today, the same ten in both orders.
- [assumed] So a full run takes no longer. Per-unit times aren't recorded.
- [seen] The last ten complete checks `jig checked` recorded (2026-12-16 to 2026-12-24) took 4,305 to 15,818 seconds. [assumed] Most of that spread is the machine's load, so one run can show only a large slowdown.
- [seen] `walkthrough` and `roadmap-entries` have already changed the line on their branches. No other open job has.

## One layer up
- `CHANGELOG.md` has the same shape, and `jig sync` keeps both sides of it. `tests/smoke.sh` can't be an append file: its other conflicts are real edits, and two lists would be left.

## Correction
A correction: the names stop sharing a line. The list stays, with what it catches today: a section it doesn't name fails the run, and so does a name with no section.

## Intent
Two jobs that each add a section of `tests/smoke.sh`, at different places in the file, sync with no conflict.

## Done when
- [ ] `UNITS` holds one unit a line, in file order, joined pairs as they are. `bash tests/smoke.sh --list`, sorted, prints the same names before and after.
- [ ] A comment above it says where a new section goes: beside the one nearest its subject, not last, since two jobs adding at one spot still conflict.
- [ ] In a throwaway clone, two branches that each add a section and its name, at different places, merge with no conflict in `tests/smoke.sh`.
- [ ] A section left out of the list still fails the run, by name (shown on a copy).
- [ ] The complete suite passes at the gate, in no more seconds than the longest of the ten complete checks recorded before it. The note gives its seconds and that range.

## Out of scope
- A section defined twice, where bash silently keeps the last: no version of the file on trunk ever had one.
- `systems.json`'s tests, which name 15 sections that are gone and miss 17 that exist: `tests-by-module` rewrites every system's list.
- Splitting the file, and the report's item that the split keeps no shared list: `tests-by-module`. The line for that spec is with the hubnode: "No one list names the sections of more than one test file: each file lists its own, one a line, and `--list` reads them all."

## Touches
- `tests/smoke.sh` (the list, and `pick`)

## Alternatives considered
- No list, each section found from its `sec_` definition, as the report asks — rejected because it stops no sync the lines don't, adds a small parser and a mark for the joined pairs, and loses two catches: a misspelt `sec_`, and a section lost in a merge — this reason is [seen]
- A line in `tests-by-module` and nothing now — rejected because that spec waits on `jig-modules`, which waits on four open jobs, and about one sync in eleven until then stops on this line alone — this reason is [seen]
- Alphabetical order — rejected because it conflicts as often, and the header promises file order — this reason is [seen]

## Decisions
- It starts once `walkthrough` and `roadmap-entries` are merged, since each would conflict with it on the line, and before `moves-by-hand` removes its sections. Then it costs no open job a sync.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
