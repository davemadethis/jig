# Handoff: item-name-tests

Commit: 2e506168d493c8f3d3ce7d96f5eb8a323c3cc6aa
Date: 2026-12-21
Spec: Trunk's batch check at fef44915 fails two smoke asserts that bug-items-by-name's merge (88d06e24) made stale: labels (--label Teleport, tests/smoke.sh ~6433) and filters (--state open, ~7242) expect an entry's id where jig roadmap now prints its name. Expect the name in both. Done when: smoke labels, filters and roadmap pass, and no other assert expects a roadmap entry to lead with its id.
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high

## Built
Two asserts in `tests/smoke.sh` expect a roadmap entry's name, as `jig roadmap` prints it since
bug-items-by-name merged (88d06e24): `labels` (`--label Teleport`) expects `1. s1  specced`, and
`filters` (`--state open`) expects `1. roadmap-familiar-app-no-phase-idea  staged`. Both had
expected the id. `jig.py` is unchanged.

## Done-when evidence
- Expect the name in both: `jig queue -- bash tests/smoke.sh labels roadmap phase_types` at cc16d6ce exits 0, 233 PASS, 0 FAIL. It prints `PASS  labels: jig roadmap --label Teleport lists pairing, host and beta's q, with their states, and nothing else` and `PASS  filters: --state open drops every taken and done scope, and every phase left empty`.
- Smoke `labels`, `filters` and `roadmap` pass: the same run. `filters` has no section of its own; its asserts are in `phase_types`.
- No other assert expects an entry to lead with its id: `tests/smoke.sh` was searched for asserts on an entry's line in `jig roadmap`. One expects an id and is right to: the split's `oz` (`alpha/x`, line 15630 at cc16d6ce, 15845 after the sync), an ended item with no record to name it.
- `jig queue -- .jig/process/scripts/check.sh` at cc16d6ce exits 0.
- After the sync (2e506168) nothing was rerun. The sync was clean and changed neither assert, but it brought bug-declared-not-guessed's and worktree-lifecycle's `jig.py` changes, so the batch's complete check is the first run of these asserts on them.
- Test sections run: labels, roadmap, phase_types.

## Review
Round 1, review-work 0932a61d..cc16d6ce: 0 blocking, 0 should-fix, 0 optional; taken: 0; deferred: 0

## Fold-in
- [x] no code changed — nothing to fold in

## Shared files changed
- `tests/smoke.sh`: the two stale asserts are in it.

## Test by hand
Nothing: the change is two test asserts.

## Left
Nothing.
