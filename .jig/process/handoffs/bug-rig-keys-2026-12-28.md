# Handoff: bug-rig-keys

Commit: 5f0c369f8fe49fa3a02135ff236191e302560ab2
Date: 2026-12-28
Spec: .jig/project/specs/bug-rig-keys.md
Id: 01MARFJDQMN5F575VC8P26S1CZ
Deferred: .jig/process/deferred/bug-rig-keys.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-6 at medium

## Built
`jig rig` keeps a stored judgment until something it was made from changes. `rig_key` keys a staged file
or a report on its own text; a No phase entry on the entry, its file's text and the roadmap this repo
plans from; the next step on those and the open jobs' names and specs. The workflow rules give those
three keys, and the rig skill checks a stored call again before its question is drawn or its spec
written. An `open` call with no question is never stored, so a file that only waits on other work is
read again each run: the owner's exception, in the spec's Decisions.

## Done-when evidence
Smoke lines are cases of `python3 .jig/jig.py queue -- bash tests/smoke.sh rig staging help decide` on
5f0c369f: `grep -c ^PASS` on its output gives 173, no FAIL line, exit 0.

- A share, a ready mark, an unrelated job opening and leaving keep a staged file's judgment: PASS "a job's new share and its ready mark leave every stored judgment", "an unrelated job opening voids the next step's judgment alone", "that job leaving the board voids the next step's judgment alone".
- A share and a mark keep the next step's and a No phase entry's; a job opening voids the next step's alone: the same first two cases.
- A new scope voids both; a No phase doc's changed text voids that entry's alone: PASS "a scope added to the roadmap voids the next step's and the No phase entry's judgments, and no staged file's", "a No phase doc's changed text voids its entry's judgment alone".
- A changed staged file and a changed report still void their own: PASS "a changed item's stored judgment no longer holds, and what waits on it waits again" (5f0c369f); "rig feedback: a change to the report voids its judgment", in `rig_batch` on a638f6d8. Neither case changed.
- `rules-workflow.md` gives the three keys, and the "(keyed on the report alone, …)" words are gone: read in the diff.
- The rig skill has no more words and says what the spec lists: `wc -w plugin/skills/rig/SKILL.md` gives 2608, 2613 before; read in the diff.
- `smoke.sh rig` and `check` pass: above, and `.jig/process/scripts/check.sh` in the same queued run, exit 0.

Sections run: `rig staging help decide` on 5f0c369f; `rig_batch rig_speed wave close` on a638f6d8, `grep -c ^PASS` 109, no FAIL, not rerun since the syncs. No other section, and not the full suite.

tests/smoke.sh § rig: "a changed board voids a stored judgment" and its lead-in "the judgment stored before the board changes reads back" replaced by five new cases; the `delta` commit and job A's opening stay, on separate lines ← the spec's first Done when line

## Review
- Round 1, review-work main...cdfbd4fd: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0. One scope question, on reading a file that only waits again each run against the owner's words of 2026-12-26.
- Round 2, review-change cdfbd4fd..731b5772: 0 blocking; taken: 1 should-fix, 0 optional; deferred: 0. That change called such a file `ready`, and jig then showed it as able to start.
- Round 3, review-change 731b5772..47e6b670: 1 blocking; taken: 1 should-fix, 0 optional; deferred: 0. The wait written in the file's `after:` header by id was read as no wait. The owner then allowed the re-read, so all the text of rounds 2 and 3 came out, and both findings with it.
- Round 4, review-change 47e6b670..5f0c369f: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 optional.

## Fold-in
- [x] docs/commands.md — no change because its three `rig` flag rows (`--fresh`, `--store-get`, `--store-put`) say only that a judgment is stored, read while it holds and forgotten, still true; it states no key   (2 files)
- [x] docs/data.md — no change because it says nothing of rig judgments or what they are keyed on   (1 file)
- [x] docs/hooks.md — no change because it says nothing of rig judgments or what they are keyed on   (1 file)
- [x] docs/interoperability.md — no change because it says nothing of rig judgments or what they are keyed on   (1 file)
- [x] docs/jobs.md — no change because it says nothing of rig judgments or what they are keyed on   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of rig judgments or what they are keyed on   (1 file)
- [x] docs/records.md — no change because it says nothing of rig judgments or what they are keyed on   (1 file)
- [x] docs/workflows.md — no change because it says nothing of rig judgments or what they are keyed on   (3 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `rig_key` and its one caller, `rig_state`.
- `plugin/templates/jig/process/rules/rules-workflow.md`: the `jig rig` paragraph, the three keys.
- `tests/smoke.sh`: `sec_rig` only.
- `CHANGELOG.md`: one line under Unreleased, Fixed.

## Test by hand
In a repo with a staged file judged by `/jig:rig`, run `jig share <job> <path>` and commit, then
`jig rig --json`: the file's `judged` is still set. Edit the file, and it is null. The first run after
updating judges everything once.

## Left
Nothing on this job's spec.

A fault in `jig.py` the third review met, there before this job and untouched by it: a wait on an
untracked staged file, named by its id in another file's `after:`, is dropped. `rig_state` reads an id's
state at trunk's commit, where an untracked file is absent; `entry_states` calls that `cancelled`, and
`waits_left` frees the wait. Reproduced in a throwaway repo: `s2.md` staged, untracked and judged
`open`; `s3.md` judged `ready` with `after: <s2's id>`. `jig rig` lists s3 under Can start now, with
`opens: now` and `waits_on: []`. With `after: s2.md` it waits on s2 as it should. Once s3 was resolved
into a spec, its commit was refused: it "waits on <id>, which the roadmap has no phase or scope for".
