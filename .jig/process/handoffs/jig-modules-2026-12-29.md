# Handoff: jig-modules

Commit: e39f1949dc9f097fe104613c40c0daa53979ea66
Date: 2026-12-29
Spec: .jig/project/specs/jig-modules.md
Id: 01MA26XHVTS4F4PH0YPF5JGAK0
Id: 01MB1X6AYSFQXCVFH3G5P7HJMC
Id: 01MB1BPJTZQM0T50QYNJ9TT8T3
Source: the owner, 2026-12-24 (staged as jig-modules-after-second-trim.md, `01MAMFJBWA2T5A51DKXF8WSTVG`), on this spec and `tests-by-module`: "could we already update it for what we've done so far?" Then: "Sounds like we can stage those, get the hubnode to settle them, so that thread can settle".
Deferred: .jig/process/deferred/jig-modules.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`jig.py` is now built. Its source is 65 modules in `src/jig/`, one folder for each system that has
code, and `scripts/build_jig.py` joins them into the same single file every repo keeps. `check.sh` refuses
a `jig.py` that isn't their build, an import outside a system's `depends`, a ring, and a call to a listed
fact's helper from outside its owner's file. Each of the 29 systems has its page, and `docs/metarepos.md`
and `docs/records.md` are gone. One promise covers the list of facts. No behaviour changed.

The text of the row for the features table:

| Piece | Does | From | Why | Is not |
|---|---|---|---|---|
| Systems, modules and the build | `jig.py` is built from modules, a folder for each system, by `scripts/build_jig.py`; `check.sh` refuses an import outside `depends`, a ring, or a call round a fact's owner. Each system has its page. | the owner, 2026-11-30 ("splitting jig.py and compiling for install is a smart move"), 2026-12-16 (one owner per fact) and 2026-12-29 (systems by first principles) | One file of 20,800 lines let any function call any other, so no system could be read or changed alone. | A package: what ships is one plain file, because the hooks run trunk's copy of it. |

## Done-when evidence
Checks at e39f1949, in one queued run: `.jig/process/scripts/check.sh` exit 0; `bash tests/smoke.sh modules grant decide help glossary glossary_form page_contract` exit 0, 121 `PASS`, 0 `FAIL` (`grep -c`).

The code
- Modules: each piece is where the map puts it (a script compared all 1,321 names of `systems-map.json` with the modules: none elsewhere, none unmapped), so none moved to another system. The largest module is 881 lines. Lines in each:
  - base: files 235, git 437, locks 62, markdown 209, paths 159
  - board: board 233, map 208
  - cites: cites 309, links 305
  - commands: main 499
  - data: data 498
  - decisions: ledgers 206, numbers 161, reading 305, records 881, touches 433
  - designers: designers 329
  - export: export 479
  - family: family 237, names 123
  - grants: grants 364
  - hooks: install 113, rules 281, run 156, text 166
  - items: attachments 126, items 200, specs 80
  - jobs: docs_only 67, merge 452, numbers 131, open 314
  - messages: inbox 240
  - pages: checks 507, findings 307, glossary 451, homes 492, levels 293, pages 197
  - privacy: search 756
  - queue: queue 324
  - registry: names 59, registry 330
  - release: release 346
  - reviews: checkouts 235, checks 121, gate 371, handoff 310, steps 467, sync 217
  - rig: rig 686, wave 293
  - roadmap: edit 408, held 335, plan 876, show 385, states 553
  - staging: items 296, staging 704
  - survey: survey 670
  - systems: forms 95, owners 376
  - update: review 753, update 445
  - workflows: roles 325
- One built file, callers unchanged: `plugin/templates/jig/jig.py` is still one plain file at the same path. Sections python, kinds, families, ideas_labels, next, rules, update, staging, roadmap, release, rig, wave, privacy, export and data passed at e8f1aeea, and git_env at e2f7568d; the source and `jig.py` haven't changed since (`git diff --stat e2f7568d HEAD -- plugin/templates/jig/jig.py src` prints nothing).
- A stale `jig.py` fails `check.sh`, naming the build: section `modules`, "a jig.py edited by hand is refused, naming the build".
- Imports outside `depends`, and rings: `modules`, four cases (an import `depends` leaves out, any other form of import, a ring, a name used without its import).
- No behaviour change: a script comparing trunk's `jig.py` with the built one, at e39f1949, printed `pieces 1322 1322 | only old [] | only new [] | text differs []`, `constants 295 295 differ []`, `defaults differ []`, `--help compared for 46 differ []`. The only comments gone are the old banners; 65 module docstrings and 65 banners came in, and one unused import (`unicodedata`) went.
- Facts, each with its owner, its writers and what skips its rule. The owner approved the list on 2026-12-29. Reading each writer in the code since corrected the rows marked *.
  - On the check's list, `FACTS`:
    - the next number of a record or idea* (decisions): `give_numbers` and `decided_new_ideas`; skips it: `highest_in_history`
    - a folder's path in the repos list (registry): `stored_path`; skips it: `swap_prefix`
    - an inbox message's text and place* (messages): `cmd_send`, for a message to this repo's hubnode, while one to another repo is written by hand; skip it: `message_text`, `inbox_dir`
    - the hash of a cited text* (cites): `cites_stamp` writes it, `cite_read` makes it; skip it: `cited_hash`, and `cite_read`, which isn't on the list
    - where the roadmap's draft sits (roadmap): `roadmap_draft`; skips it: `draft_path`
    - the code that lets one push through (privacy): `refuse_push`; skip it: `push_code`, `short_code`
    - a repo's address as jig compares it* (family): `my_entry`; skips it: `remote_address`. The privacy search reads the remote itself, to judge whether it is public
  - Not checked:
    - another repo's name in text (family): `repo_ref`; skip it: `repo_token`, or the plain name, as a grant's record holds the names the owner typed
    - the token for a name (registry): `repo_token`; skips it: none found
    - an item's id (items): `new_item_id`; skips it: one made by hand
    - an item's header (items): `with_item_header`; skips it: editing the text
    - a job's scarce number* (jobs): `next_number`, or the number `--reserve <counter>=<n>` gives; skips it: `highest_on_trunk`
    - the roadmap's text (roadmap): `roadmap_dumps`; skips it: plain JSON
    - this machine's repo list* (registry): `save_repos`, and a designer's session by hand where no shell can run jig; skips it: none found
    - a handoff note's review lines* (reviews): `cmd_handoff`, from the review log; skips it: none found. `review_marker` names a file in the clone, not those lines
    - where a job's worktree goes* (base): `worktrees_dir`; skips it: `worktree_refusals` in update, which builds the path itself
    - a git hook's text (hooks): `hook_text`; skips it: none found
    - a finding's id* (pages): `finding_id`; skip it: `move_entries`, `remap_contradictions` and `unanswered_ending`, which each build one
- The one promise: `.jig/product/promises.md` I1, on the owner's words of 2026-12-29, "one promise is fine", held by the step `scripts/build_jig.py --check`; `docs/commands.md` points to it. Section `modules`, "a call that writes another module's fact is refused, naming the fact and its owner".

The map and the pages
- `systems.json` is trunk's: 29 systems with the map's pages and `depends` (a script found no difference). Its `code` names each folder by a glob where the map lists files, and gives commands the build script.
- Each system has its page: 29 of 29 exist. Statements no page holds now, because another page says them: the leads of metarepos.md and records.md; "A metarepo's roadmap also holds its pararepos' items" and "each item's state is read on its own repo's trunk" (roadmaps.md); "A claim lives in the metarepo when it belongs to no single product" (family.md); the one-line bullets for `checked`, `handoff`, `sync` and `release` in commands.md (their systems' pages); the push search's detail in hooks.md (privacy.md).
- No page restates another: round 3 found four repeats, fixed in 657feed4, and round 4's search for runs of eight words two pages share found only the inventory, glossary definitions, README leads and short phrases.
- Moved names: `git grep -lE '(docs/|\()(metarepos|records)\.md'` lists handoff notes, one retro, this spec, and `equal-designers.md`, which is among the hubnode's lines under Left. A script checked 264 relative links and anchors in docs, README, AGENTS.md and the plugin: 0 broken.
- AGENTS.md: Code says the source is modules and the shipped file is built; Commands has `build`; 39 lines (`wc -l`).
- FEATURES row: its text is under Built.
- The complete suite was not run: it is trunk's, after the merge.

Tests changed, all in tests/smoke.sh:
- tests/smoke.sh § grant: one case reads `docs/grants.md` where it read `docs/workflows.md` ← jig-modules.md, Done when (no test changes but those naming a page that moved): the grant's text moved
- tests/smoke.sh § the runner's copy: it also copies `src` and `.jig/product/systems.json` ← jig-modules.md, Done when (the build's check): section `modules` reads them

## Review
- Round 1, review-work to e2f7568d: 1 blocking (the import check read one form of import). Taken: 1 should-fix, 1 optional; deferred: 0.
- Round 2, review-change e2f7568d..8f628638: 0 blocking, no findings: the code part's pass.
- Round 3, review-change 8f628638..20336c32: 2 blocking (two pages named a single writer the code doesn't have; four statements stood on two pages each). Taken: 0 should-fix, 0 optional; deferred: 0.
- Round 4, review-change 20336c32..657feed4: 1 blocking (two promises and a page named a single writer). The third strike; the first Bug, `bug-one-writer-claims.md`, answers it. Taken: 0 should-fix, 0 optional; deferred: 0.
- Round 5, review-change 657feed4..e8015fdf: 1 blocking (`docs/reviews.md` on `review_marker`). The second Bug, on the owner's "Go" of 2026-12-29, `bug-claims-last-round.md`, answers it, with seven more sentences of the same kind. Taken: 3 should-fix, 0 optional; deferred: 0.
- Round 6, review-change e8015fdf..e39f1949: 0 blocking. Taken: 0 should-fix, 0 optional; deferred: 1.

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
- [x] docs/base.md — updated: a new page, its text moved from the old pages or written from the code   (5 files)
- [x] docs/board.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/cites.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/commands.md — updated: what moved to the systems' pages, survey's line, and the pointer to the promise   (3 files)
- [x] docs/data.md — updated: its commands are on the page now   (1 file)
- [x] docs/decisions.md — updated: a new page, its text moved from the old pages or written from the code   (5 files)
- [x] docs/designers.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/export.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/family.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/grants.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/hooks.md — updated: six hooks, who writes their text, and the two plugin hooks that need no opt-in   (4 files)
- [x] docs/items.md — updated: a new page, its text moved from the old pages or written from the code   (3 files)
- [x] docs/jobs.md — updated: reviews, the gate and their checkouts moved to reviews.md   (4 files)
- [x] docs/messages.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/pages.md — updated: a new page, its text moved from the old pages or written from the code   (6 files)
- [x] docs/privacy.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/queue.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/registry.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/release.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/reviews.md — updated: a new page, its text moved from the old pages or written from the code   (6 files)
- [x] docs/rig.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/roadmaps.md — updated: a new page, its text moved from the old pages or written from the code   (5 files)
- [x] docs/staging.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/survey.md — updated: a new page, its text moved from the old pages or written from the code   (1 file)
- [x] docs/systems.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/update.md — updated: a new page, its text moved from the old pages or written from the code   (2 files)
- [x] docs/workflows.md — updated: grants, waves and the gate moved to their own pages   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: now the built file, its functions in the modules' order.
- `.jig/process/scripts/check.sh`: runs the build's check, and compiles the build script.
- `tests/smoke.sh`: section `modules`, and the two changes above.
- `AGENTS.md`: the source, the build command and the check. `README.md`: links to the new pages, and the sentences that said what the code doesn't do.
- `CHANGELOG.md`: one line under Unreleased, Changed. `docs/glossary.md`: links, and two sentences on who changes the board and what lists a family.
- `.jig/product/promises.md`: new, one promise.

## Test by hand
- Change one line of a module in `src/jig/` and run `check.sh`: it refuses, naming the build. Run `python3 scripts/build_jig.py`, and it passes.
- Read two or three of the new pages, such as `docs/board.md` and `docs/reviews.md`, as someone new to jig.

## Left
Nothing of the job's own. The spec gives the hubnode two steps on trunk after the merge. One is the complete suite, before another job opens. The other is these lines in open specs, which name a page or section that moved:
- `equal-designers.md` line 95: "The checker (`JIG_PATHS`, `jig sketcher`), " goes; the line keeps "and the three Inventory tables".
- `equal-designers.md` line 97 becomes two: "- `docs/designers.md`: the whole page" and "- `docs/registry.md`: Folders kept somewhere else (`JIG_PATHS`)".
- `equal-designers.md` line 103, where it speaks of the grant's text: `docs/workflows.md` becomes `docs/grants.md`.
- `check-records.md` lines 64 and 82: `docs/reviews.md` and `docs/release.md` go in after `docs/workflows.md`.
- `handoff-review-flow.md` lines 79 and 103: `docs/reviews.md` goes in after `docs/workflows.md`.
- `flake-and-hermetic-guard.md` line 58: `docs/jobs.md` becomes `docs/reviews.md`.
