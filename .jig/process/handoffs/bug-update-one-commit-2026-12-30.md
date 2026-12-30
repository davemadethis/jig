# Handoff: bug-update-one-commit

Commit: bb7e5003552eb41d4badd96c1d61af200930ee9c
Date: 2026-12-30
Spec: .jig/project/specs/bug-update-one-commit.md
Id: 01MB00YEEDNJP6T5GA2BCC0BSW
Deferred: .jig/process/deferred/bug-update-one-commit.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
- `jig update` and the hook's refusals say the config's removed keys and the roadmap's rename of `holds` to `entries` are one commit, and in a pararepo that the config follows its head's rename. Neither suggests untracking a file the roadmap holds.
- The commit that makes a repo docs-only is judged by the config it leaves in `entries_rules` and `roadmap_rules`, so a head holding its members' items and products can make it. That reading is built for the one commit and never kept in `_FAMILIES`.
- `jig update` doesn't judge the glossary's form while the config holds a removed family key.

## Done-when evidence
Every line: `python3 .jig/jig.py queue -- bash tests/smoke.sh update entries families` on bb7e5003: exit 0, 103 PASS (`grep -c '^PASS'`), 0 FAIL.
1. One commit in both places, and followed: PASS `update: with a removed key and a scope's holds, both places it lists them say the keys and the rename are one commit`; PASS `update: followed as printed, the keys and the rename in one commit, the hook takes it, and update lists neither`.
2. `unmoved_family`: PASS `update: there, the hook's refusal of any other commit says one commit with the rename, not one of its own`; PASS `update: with a removed key and no holds left, the refusal says a commit of its own`.
3. `entries_rules`: PASS `entries hook: while the roadmap says holds, a tracked staged doc's refusal says to rename it in this commit, and not to untrack the doc`.
4. Pararepo: PASS `families: while a docs-only head's roadmap says holds, the member's refusal says to commit after the head's rename, and not to untrack the doc`.
5. The family's order, followed on a full head: PASS `families: followed as printed, a full head's config and rename in one commit, then the member's config, no hook refuses`, and the two cases on what the head's and the member's runs print.
6. Glossary: PASS `families: a head on the old keys, its glossary holding a Binds: term, is told nothing about its glossary`; PASS `families: once that head's config is moved, update still says nothing of its glossary, and reports one really out of form`.
7. `CHANGELOG.md`, Unreleased, Fixed: the line starting "An update's hand steps can be followed as printed".
8. `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` on bb7e5003: exit 0.

Test sections run: `update`, `entries`, `families`. Existing tests changed: none (`git diff main...bb7e5003 -- tests/smoke.sh` removes no line).
Not run: committing the update itself under the older hook. Its evidence is the spec's Givens, [seen], 0.23.0 to 0.24.0, every commit passed. The other sections `jig next` may name for these systems weren't run: the complete check is the checker's.

Where the commit hook asks what kind of repo this is, on the head's one commit (config and roadmap only), from a trace of `jig rules --staged` on the smoke's full head at 206fc315:
- `src/jig/roadmap/held.py` (`entries_rules`) and `src/jig/roadmap/edit.py` (`roadmap_rules`): refused it; changed.
- `src/jig/hooks/rules.py:72`: runs, reads trunk's config, refuses nothing there; left, and deferred for a commit carrying more.
- `src/jig/decisions/records.py:559`: not reached, no record in the commit; left.
- `src/jig/decisions/touches.py:190`, `:277`, `:414`: not reached, no record or idea in it; left.
- `src/jig/decisions/ledgers.py:143`: not reached, the ideas listing's; left.
- `src/jig/pages/homes.py:263`, `:490`: not reached; left.
- `src/jig/hooks/text.py:151`: not reached, neither file is a product file; left.
- `needs_merge` (M4): judges by the commit before, on purpose; left.

## Review
Round 1, review-work main...588ba2b1: 1 blocking (the head's one commit refused when its roadmap names a product), fixed in 206fc315. taken: 0 should-fix, 0 optional; deferred: 0
Round 2, review-change 87c10fbe..206fc315: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1. Its scope question, the false glossary step, was ruled a fix and built in bb7e5003.
Round 3, review-change 02b7d00c..bb7e5003: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 2, one of them a scope question put to the hubnode.

## Fold-in
- [x] docs/commands.md — no change because it lists what each command is for, and none was added, renamed or given a new use   (1 file)
- [x] docs/family.md — no change because it says what the keys mean and that they are written by hand, the head's first, which still holds   (1 file)
- [x] docs/roadmaps.md — no change because it gives the roadmap's present form and names neither `holds` nor which config the hook reads   (3 files)
- [x] docs/update.md — no change because it says update lists what the repo's files need by hand, not the order or the wording of a step   (2 files)

## Shared files changed
All are the job's shares, each for the work above: `src/jig/family/family.py`, `src/jig/roadmap/held.py`, `src/jig/roadmap/edit.py`, `src/jig/roadmap/states.py`, `src/jig/update/review.py`, `src/jig/update/update.py`, the built `plugin/templates/jig/jig.py`, `tests/smoke.sh` and `CHANGELOG.md`.

## Test by hand
Nothing needs a hand: the smoke follows the printed steps with the real hooks. On a head still on the old keys, `jig update` alone is a dry run and shows the new order under Warnings.

## Left
Nothing on this job's Done when. The hubnode has one scope question to rule on: the false page move in the deferred file.
