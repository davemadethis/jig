# fix-batch-check: the complete check on main passes before 0.19.0

Source: jig hubnode session / 2026-12-02: the batch's complete check at 5ceefdc (after windows-native, standard-decision-prefix, bug-board-name-follows-registry, fix-close-smoke, fix-stale-smoke and one-config) gave 2600 PASS, 8 FAIL in 1863s, in `init` (board_split), R6 ints, removals, slash, homes, glossary form, metarepo and inbox. The check role reproduced board_split and inbox, and points first at one-config's merge.
Scope: 1.0.0/release-0-18

## Intent
Each of the 8 failing cases passes on main, fixed where its cause is: a test that went stale with a merge is updated, and a code regression is fixed in the code.

## Done when
- [ ] Each failing case is traced to the merge that broke it, named in the handoff note with its cause.
- [ ] Each passes: `python3 .jig/jig.py queue -- bash tests/smoke.sh <the failing sections>` gives 0 FAIL.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` passes.

## Out of scope
- Anything not among the 8 failures. The complete check runs again at the gate's batch check before the release.

## Touches
- `tests/smoke.sh`, and `plugin/templates/jig/jig.py` where a failure is a code regression

## Alternatives considered
- Rerun the whole suite before fixing: rejected, since the log names the 8 cases and each section reruns alone. [seen]

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
