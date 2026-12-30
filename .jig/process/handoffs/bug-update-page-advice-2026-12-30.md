# Handoff: bug-update-page-advice

Commit: 607e7f57172a7de902cd8729eb9c7424250c4bfb
Date: 2026-12-30
Spec: .jig/project/specs/bug-update-page-advice.md
Id: 01MB2S8YYV1196D1W5RGZKRTYC
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
- While the config holds a removed family key, `jig update` lists nothing from `home_findings`, `project_review` or the glossary's form, and says in one line to run it again after the commit that deletes the keys.
- There, `--apply` carries out no approved page move and drops no recorded answer.
- One test in `cmd_update`, `unsettled`, decides all of it; `glossary_out_of_form` lost its own copy.

## Done-when evidence
Smoke: `python3 .jig/jig.py queue -- bash tests/smoke.sh update families metarepo`, on the working tree before the first commit: exit 0, 174 PASS (`grep -c PASS`), 0 FAIL. After it one test's label, the changelog's text and the spec changed, no code; `families` was rerun after the label: exit 0, 29 PASS, 0 FAIL.
1. Nothing listed, one line instead: PASS `families: there, update lists none of its pages and says to run it again once the keys are gone; --apply moves no page and drops no answer`; PASS `families: a head on the old keys, its glossary holding a Binds: term, is told nothing about its glossary`.
2. `--apply` there, with an approved move and a deferral recorded: the same first case, whose `git status --porcelain` after `--apply` is empty. The unfixed code at 1c803719, run in a throwaway head, moved the page and dropped the deferral (the spec's Givens).
3. Keys gone: PASS `families: and then it lists that head's page in no genre, keeps the deferral, proposes no move, and no longer says to run it again`; PASS `families: once that head's config is moved, update still says nothing of its glossary, and reports one really out of form`. A repo with no removed key: the `update` and `metarepo` sections pass with no line of theirs changed.
4. One test: `grep -n unmoved_family src/jig/update/*.py` gives `update.py` alone, its import and one call.
5. `CHANGELOG.md`, Unreleased, Fixed: the line starting "Until the config's removed keys are gone, `jig update` also lists none".
6. `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` on 607e7f57: exit 0. The smoke: above.

Test sections run: `update`, `families`, `metarepo`, the spec's. Not run: the others `jig next` names (`folders`, `help`, `slash_names`, `walkthrough`, `modules`, `firmware`, `hardware`); the complete suite is the gate's.
`tests/smoke.sh` § families (the old head's setup): it declares genre `eco`, and gains three files under `docs/eco/` and a `findings` entry with two answers ← Done when 1 to 3

## Review
Round 1, review-work main...607e7f57: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0

## Fold-in
- [x] docs/commands.md — no change because it lists what each command is for, and none was added, renamed or given a new use   (1 file)
- [x] docs/update.md — no change because it says what `--apply` does with answers in a repo whose config is current; the wait lasts only until a removed key is deleted, and update prints it   (2 files)

## Shared files changed
All are the job's shares, each for the work above: `src/jig/update/update.py`, `src/jig/update/review.py`, the built `plugin/templates/jig/jig.py`, `tests/smoke.sh` and `CHANGELOG.md`.

## Test by hand
Nothing needs a hand. On a head still on the old keys, `jig update` alone is a dry run and shows the line under Warnings.

## Left
Nothing.
