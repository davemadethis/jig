# Handoff: cross-flavor-interop

Commit: 9aedfe648eae8b0bd4c00a7ce47aaa8db3c06e04
Date: 2026-12-31
Spec: .jig/project/specs/cross-flavor-interop.md
Id: 01MANGK4ECZQZ76Q1HKEY4V10M
Partial: yes
Replaces: .jig/process/handoffs/cross-flavor-interop-2026-12-31.md
Deferred: .jig/process/deferred/cross-flavor-interop.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Part 2 of the spec's four, the reads, and the family rule that replaces part 1's. Parts 3 (the writes) and 4 (the docs guard) are not in it.

- A repo on another flavor is asked through its own launcher, trunk's copy, with `roadmap --json`: once in a command, for 30 seconds at most. A launcher asked by another (`JIG_ASKED=1`) asks no other. On any failure its items read `not reached`, with the reason.
- So a wait on its item ends when that repo says the item is done, `jig links` lists its waits, cites and moves, a family's roadmap shows its items' states, and `jig staging check` accepts a file moved from it.
- `rig`, `status`, `roadmap` and `next` with `--json` carry the shared envelope and commit nothing. `roadmap --json` adds `items`, `waits` and `cites`. `next --json` also lists each job's owed tests, and trunk's own check as a step under the trunk's name.
- `jig rig` and `jig status` ask only the repos that something read here ties to this one, and their count says how many weren't asked. `jig links` asks every one.
- The family rule. The owner, 2026-12-31: "is there a .jig, .fjig, or .cjig"? if yes=can have a family if no=cannot, not in jig". Another repo's family is what the config in its checkout's one flavor folder says. With no folder, or two, it is in no family and its name is refused. This repo's own config is still read on its trunk.
- The privacy search alone still reads every branch of another repo, for the names its configs give: in three listed repos an older branch gives a name the repo no longer uses. A family's former name is refused while a branch still gives it.

## Done-when evidence
- Envelope, waits, cites and family entries: `bash tests/smoke.sh interop`.
- Families in the privacy search: `bash tests/smoke.sh privacy repos`.
- The rest of the spec's Done when is parts 3 and 4.

Every smoke run on the synced code, each with the quick check (`.jig/process/scripts/check.sh`, rc 0):
- 317f8cfd (the sync with main; run on its files before the commit): interop privacy family families repos owed next check_levels rig rig_batch links cites no_check close wave roadmap staging modules: 1,054 passed, 0 failed.
- e936aa4f: privacy repos: 191 passed, 0 failed. The code it tested for the family rule is since deleted.
- bda28522 (the fix session): privacy repos family families cites links interop: 308 passed, 0 failed.
- ad1f8104 (the fix session): repos data: 121 passed, 0 failed.
- b61df40d (the second sync, by hand in one page): next cheaper_rounds check_levels report_fixes no_check owed check check_gate interop modules: 398 passed, 0 failed.
- 9aedfe64: python merge_after_sync merge_derived: 63 passed, 0 failed. `python` failed at the first gate, on a line of main's that only Python 3.12 and newer read.
No run is claimed from before 317f8cfd. Every section not named here is left to the complete check on main.

Existing tests changed, all in `tests/smoke.sh`:
- § repos: the member on another flavor no longer also sits on a side branch with an empty config ← the owner's family rule, 2026-12-31
- § repos, § data: the schema refusal's text no longer says "on its trunk" ← the same
- § privacy: the case of another family's name over a repo's branches and second flavors is replaced by five cases of the folder rule ← the same
- § designer: one stale comment corrected (sync commit)

The sentences settled by hand in the second sync, in docs/interoperability.md, Differences in jig. Each is one side's own text, but for the first of Command surface, which joins main's "`check` exists" with this branch's "no `drop` in the surface":
- "`waves` lists the roadmap scopes whose specs could start on one yes." ← `src/jig/rig/envelope.py:17`, `rig_waves` at `src/jig/rig/rig.py:463`
- "`jig roadmap --json --id <id>` prints the records named and nothing else." ← `src/jig/roadmap/show.py:367`
- "A member that jig itself runs is read on its trunk, not asked." ← `src/jig/roadmap/states.py:308`
- "jig has no `delegate`." ← `src/jig/commands/main.py`: `check` is a command there, at line 336, and `delegate` is not
- "`jig staging` with no action word is the list" ← `cmd_staging`, `src/jig/staging/staging.py`

## Review
Round 4, review-work of 5ca8c826: 1 blocking; fixed in 81598da1
Round 5, review-work of 81598da1: 1 blocking; fixed in 2542f059
Round 6, review-change of 2542f059: 1 blocking, the third strike: the first Bug, `bug-names-and-trunk.md`; fixed in 99c66184
Round 7, review-change of 99c66184: 1 blocking: the second Bug, on the owner's go, `bug-no-branch-left.md`; fixed in f1f0201d
Round 8, review-change of f1f0201d: 0 blocking, 1 optional; deferred: 1, void now that its code is deleted
Round 9, review-change of e936aa4f and the first sync: 1 blocking: a repo with no jig on its trunk passed where that trunk was `master`. The owner's folder rule replaced the code, in 9ff78d07
Round 10, review-change of bda28522: 1 blocking: shipped wording still said another repo's config is read on its trunk; fixed in ad1f8104
Round 11, review-change of ad1f8104: 0 blocking
No review of b61df40d: its changes by hand are the page above and one comment in `tests/smoke.sh`, recorded as waived (the owner, 2026-12-01: "Skip the review for a docs change. Just make the change.").
Round 12, review-change of 9aedfe64: 0 blocking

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
- [x] docs/base.md — no change because the one new function reads files as the old one did, in one call, and the page doesn't list them   (1 file)
- [x] docs/board.md — no change because it doesn't say what a `trunk` that isn't text does; `jig repos add` names it   (1 file)
- [x] docs/cites.md — updated   (2 files)
- [x] docs/commands.md — updated   (3 files)
- [x] docs/data.md — updated   (1 file)
- [x] docs/family.md — no change because its three keys and what they give are as it says; whose config is read is in registry.md, updated   (3 files)
- [x] docs/interoperability.md — updated   (1 file)
- [x] docs/jobs.md — no change because the merge's refusal prints the same words   (1 file)
- [x] docs/pages.md — no change because the added function only lists the reports `documents/` holds   (1 file)
- [x] docs/privacy.md — no change because it says what is searched and how to answer a find, and both stand; whose names are refused is in registry.md, updated   (1 file)
- [x] docs/reviews.md — no change because it doesn't describe `jig next`'s output forms; `--json` is in commands.md, updated   (1 file)
- [x] docs/rig.md — no change because the picture is as it says; `--json`'s fields are in commands.md and interoperability.md, updated   (2 files)
- [x] docs/roadmaps.md — updated   (4 files)
- [x] docs/staging.md — no change because its steps for a move stand, now for any flavor; how the sender is asked is in interoperability.md, updated   (2 files)

## Shared files changed
- `src/jig/family/ask.py`, `src/jig/rig/envelope.py` (new, with their lines in `scripts/build_jig.py`): asking a launcher, and the shared fields.
- `src/jig/family/family.py`, `src/jig/privacy/search.py`, `src/jig/base/git.py`: the folder rule, and every branch's names read in one git call.
- `src/jig/cites/cites.py`, `src/jig/cites/links.py`, `src/jig/roadmap/plan.py`, `show.py`, `states.py`, `src/jig/staging/items.py`, `staging.py`: waits, links, cites, moves and family entries of a repo on another flavor.
- `src/jig/commands/main.py`, `src/jig/reviews/steps.py`, `src/jig/rig/rig.py`, `src/jig/pages/homes.py`: `--json` on the four commands, and the list of reports.
- `src/jig/jobs/merge.py`: one f-string, so it reads on every Python from 3.9.
- `src/jig/board/board.py`, `src/jig/data/data.py`: a trunk that isn't text, and one refusal's wording.
- `docs/interoperability.md`, `registry.md`, `roadmaps.md`, `cites.md`, `commands.md`, `data.md`, `rules-repos.md`, `rules-roadmap.md`, `CHANGELOG.md`: they said how these worked before.
- `plugin/templates/jig/jig.py`: the build. `tests/smoke.sh`: the new `interop` section and the cases above.

## Test by hand
Nothing needs a person. To see it: `jig repos` says a listed repo with no flavor's folder is in no family; `jig status --json` opens with `interop_version`.

## Left
- Parts 3 and 4, in one handoff: `stage --to`, `delegate`, the skills' dispatch, and the docs guard. `staging list`, `staging forward` and jig's own `staging intake` aren't built, as ruled: second names, or a word no flavor needs.
- cjig's launchers print no `items` yet, so those repos' items read `not reached` until they do.
- `jig links` can't list a move left half done into a repo on another flavor.
- A member whose head runs another flavor plans from its own roadmap.
- `status --json` and `next --json` take about 11 seconds where the text takes 2 to 3 (on a busy machine): `waves` needs the whole rig picture.
- `interop` is in no system's `tests` in `.jig/product/systems.json`, so no gate picks it: the hubnode adds it after the merge.
