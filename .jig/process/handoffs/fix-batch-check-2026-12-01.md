# Handoff: fix-batch-check

Commit: 9917ebeb1e3dfa57ba186748792bd8bb021cf4f6
Date: 2026-12-01
Spec: .jig/specs/fix-batch-check.md
Id: 01MA26XHYHMZ9071SDTTDBRN2N
Scope: 1.0.0/release-0-19
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
Eight cases the batch's complete check failed at 5ceefdc pass again. Every one was a test left stale by a merge; `jig.py` is unchanged. Each case, its cause and the commit that moved it:
- one-config (a42b31e, a77058f):
  - init (board_split, smoke ~880): `jig init` writes `kind` and the four family keys (a42b31e); the expected key set adds them.
  - removals: after the conversion commit, update lists "AGENTS.md's header waits" until the header is regenerated (a77058f); the test runs `jig init --para` and commits AGENTS.md before expecting "up to date".
  - homes: the proposal names `.jig/process/config.json contract_paths`, not para.json (a42b31e); expectation updated.
  - consolidate's "metarepo: after the release, the pararepo's sync reports both proposals released" (smoke ~9617, in sec_consolidate): `is_entry` made every page under docs/ an entry file (a42b31e), so M3 refused propose/pa-two's page commit with no line and the branch stayed empty. Each proposal adds its change line; the job's second merge stops on CHANGELOG.md, and the test asserts that, keeps both lines and commits; the README glossary commit, for the old entry_files, is gone.
- records-and-ledgers (65d8f44):
  - R6 ints: the counter watched `.jig/product/decisions.md` for `### D-(\d+)`, gone since decisions became records (faac8e1); it reads `^# (\d+)\. ` in `.jig/product/decisions/*.md`, and expects "takes decision 0003". E's after-review commit named the gone file (a pathspec error, so it never committed) and now commits CHANGELOG.md.
  - slash: `jig handoff` also writes `deferred/<job>.md` and names it (b6b2cb5); the -qx expectation includes it.
  - glossary form: `decision --page` says "no decision record in force names …" (faac8e1); grep updated.
- bug-board-name-follows-registry (b3f9f35):
  - inbox: `jig repos add --name` writes and stages the board's name on trunk (`board_follows`, 2175ee2, on that branch: in b3f9f35^2, not in 47e877d), so `git status` wasn't empty; the test commits it after the add.

## Done-when evidence
- Each case traced: the failing sections run from `git archive` copies of tests/ and plugin/ at main's commits: at 0b7b44c (before one-config) r6_ints, slash, glossary_form and inbox failed; at 47e877d (before board-name) inbox passed and the other three failed; at 6b67564 (before records-and-ledgers) all four passed. The commits are in Built.
- Each passes: `python3 .jig/jig.py queue -- bash tests/smoke.sh board_split r6_ints removals slash_names homes glossary_form metarepo inbox` at 2f2bbf2 → rc=0, PASS 320, FAIL 0. `… consolidate` at 9917ebe → rc=0, PASS 27, FAIL 0, with `PASS  metarepo: the job's second proposal merge conflicts in CHANGELOG.md alone, …`, `PASS  metarepo: with both lines kept, the merge commits`, `PASS  metarepo: after the release, the pararepo's sync reports both proposals released`. Only smoke.sh's consolidate section changed after 2f2bbf2.
- `python3 .jig/jig.py queue -- .jig/scripts/check.sh` at 9917ebe → rc=0.

## Review
- review-work of b475eab (tier 2, effort 2): 0 blocking, 1 should-fix, 1 optional; seven of the eight confirmed stale tests.
  - S1: the union merge driver the test wrote into .git/info/attributes hid a real friction: two proposals that each add a line at the top of ## Unreleased conflict in CHANGELOG.md on the plain `git merge` the kickoff names, and jig resolves append conflicts only in a sync of trunk (resolve_appends). Option (b), taken in 9917ebe: no driver; the test asserts the conflict is in CHANGELOG.md alone, keeps both lines and commits, as a worker would. Whether jig should resolve that conflict itself goes to the owner as a follow-up; jig.py is unchanged.
  - O1: name each case's cause and commit in this note. Taken, under Built.
- review-change of 9917ebe (tier 2, effort 2): 0 blocking, 0 should-fix, 1 optional: smoke :9614's message says each proposal's line sits at the top of ## Unreleased, but :9615 checks only which file conflicts. Deferred on the hubnode's word, a row in `.jig/ledgers/deferred.md`: :9618 still asserts both lines after the merge. [seen]

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] no code changed — nothing to fold in

## Shared files changed
- `tests/smoke.sh` (shared): the eight cases' sections (board_split, r6_ints, removals, slash_names, homes, glossary_form, consolidate, inbox), as Built says.

## Test by hand
- None: every change is a smoke case, and each reruns with `python3 .jig/jig.py queue -- bash tests/smoke.sh <section>`.

## Left
- Nothing on this job. The owner's question from S1 (should jig resolve two proposals' CHANGELOG.md lines on a job's merge of them, as a sync of trunk does) is the hubnode's follow-up.
