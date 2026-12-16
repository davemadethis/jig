# Handoff: random-ids

Commit: 06043cd4fb2c983aacebc6214688b80b1cc1c1ba
Date: 2026-12-16
Spec: .jig/project/specs/random-ids.md
Deferred: .jig/process/deferred/random-ids.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-5 at medium

## Built
An item's id is a ULID (26 letters and digits, Crockford base32), written where the item is
written, naming no repo. `new_item_id()` makes one; `ITEM_ID` reads a ULID or, until `trim`, the old
`<name>-<digits>` form. Trunk numbering, the `<name>-?<slug>` placeholder and its rewriting are gone.
`jig item id` gives an id-less item its ULID on any branch, and the hook checks ids on any branch.
"This repo's item" is one its trunk knows, not one with a matching prefix. `jig update`'s dry run
lists old-form items with the hand step; in a pararepo the step follows the metarepo's commit, which
a metarepo allowance lets pass. `jig roadmap show` names items by file name.

## Done-when evidence
- ULID writer and reader: smoke `items` (two ids differ, match, name no repo). PASS.
- Every writer writes a ULID: `sweep`, `roadmap_edit` (staged label), `roadmap` (held_doc conversion), `move` (step 1, down and a page down), plus hook refusal of id-less commits in `pin_bump`, `labels`, `sync_buffer`. PASS.
- Hook on any branch (no id, bad id with its fix, new old-form, duplicate, id change, old→ULID passes): `items`. PASS.
- Merge numbers no item: `items` (two jobs merged keep ids, no "Numbered:"). PASS.
- Hold and resolve give an id-less staged file a ULID: `items`, `feedback` (id-less report). PASS.
- This repo's item / item show: `holds`, `family_items` (unknown id "found in no repo reachable here"; metarepo names pa). PASS.
- Old-form ends read from history: `close` (drop subject → cancelled, note `Id:` → done), `family_items` (pararepo end recorded → cancelled). PASS.
- Existing ids by hand: `items`, `update`, `family_items` (pararepo step after the metarepo's commit). PASS.
- Metarepo allowance: `family_items` (refused with no ULID, refused with meta's own, passes with pa's ULID). PASS.
- Deleted names: `grep -nE "placeholder_id|item_prefix|HELD_PLACEHOLDER|give_item_ids|is_numbered" plugin/templates/jig/jig.py` printed nothing.
- roadmap show by name: fixture `tests/fixtures/roadmap-show/`, smoke `roadmap`. PASS.
- Names to the owner: `grep -n "by its name"` printed hubnode SKILL.md and subnode SKILL.md, one line each.
- Sections run, after the last code edit: items family_items stubnode holds holders family close inbox move pin_bump labels sweep roadmap_edit sync_buffer update staging r6_ints feedback page_contract roadmap staging_batches waiting rig_batch folders removals: 1149 PASS, 0 FAIL. check.sh exit 0 at 06043cd (text-only edits after the run).

## Review
Round 1, review-work 3634cda: 2 blocking; taken: 4 should-fix, 3 optional; deferred: 0
Round 2, review-change 3634cda..8c24863: 1 blocking; taken: 1 should-fix, 1 optional; deferred: 1
Round 3, review-change 8c24863..06043cd: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0

## Fold-in
- [x] docs/commands.md — updated: hold and `item id` say what gives ids   (6 files)
- [x] docs/data.md — no change because it names no item id or numbering   (1 file)
- [x] docs/hooks.md — no change because it describes the commit-msg end subjects, which read either id form   (1 file)
- [x] docs/jobs.md — no change because its merge numbers only decisions and names the spec's id on the note, both still true   (3 files)
- [x] docs/metarepos.md — updated: hold gives the id if there is none   (2 files)
- [x] docs/records.md — updated: example id and hold wording   (5 files)
- [x] docs/workflows.md — no change because it names no ids   (5 files)
- [ ] docs/commands.md — updated / no change because ___   (6 files)
- [ ] docs/data.md — updated / no change because ___   (1 file)
- [ ] docs/hooks.md — updated / no change because ___   (1 file)
- [ ] docs/jobs.md — updated / no change because ___   (3 files)
- [ ] docs/metarepos.md — updated / no change because ___   (2 files)
- [ ] docs/records.md — updated / no change because ___   (5 files)
- [ ] docs/workflows.md — updated / no change because ___   (5 files)

## Shared files changed
The job owns nothing; every file is a share. jig.py (the ids), tests/smoke.sh, tests/roadmap.py
and the roadmap-show fixtures (tests follow the ids), CHANGELOG.md (breaking line and hand step), the
rules (staging, roadmap, pararepo), the spec template, skills drafter, hubnode, investigator, stage
and subnode (id steps and naming items), docs commands, glossary, metarepos, records (the text says
what gives ids).

## Test by hand
In a scratch repo: `jig item id x.md` on a hand-written spec prints a 26-character id; commit it on
a branch; `jig roadmap show` names it by file name.

## Left
Nothing on this job. marketing/FEATURES.md's Items row is the hubnode's, on trunk, per the spec.
