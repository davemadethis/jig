# fix-0-18-batch: the three smoke sections the batch check of 0.18 failed

Source: the batch check of trunk 983583b, 2026-11-28, after roles-help-holds and jig-folders merged: exit 2, 2548 PASS and 19 FAIL, in `derive` (17), `entry globs` (1) and `agents lines` (1) (`.git/jig/gate-check-main.out`). The owner, on fixing it in a job before the release: "Yes, go ahead".

Kept separate from .jig/specs/review-cost.md: this fixes trunk before 0.18.0 and ships first; review-cost waits for its own job (the owner's "Yes, go ahead" to one small fix job, then the release).

## Intent
The complete suite passes on trunk with both 0.18 jobs merged, so 0.18.0 can be released.

## Done when
- [ ] `derive`: every case passes. The fixture's own `derive.sh` finds the repo's root after the folder move, by asking git as jig's scripts now do, not by counting folders up from `.jig/process/scripts/` (`tests/smoke.sh` ~8452).
- [ ] `entry globs`: "with '**/*.md', a pararepo's cache holds no .jig/ file but the decision log and the ideas file" passes. The cause is found first, by running the section, and named in the handoff note: a test still on 0.17's paths, or `jig.py`.
- [ ] `agents lines`: "a mention of .jig/process/rules/ with an aside after it counts as the Rulebook line" passes, with its cause found and named the same way.
- [ ] Any fix in `jig.py` (not a test) gets a smoke case that fails without it.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and `derive`, `entry_globs` and `agents_lines` (by their `--list` names) pass, each run once, output shown. The complete suite runs at this job's gate, before its merge, and nowhere else.

## Out of scope
- The deferred findings of either job: their rows are in `.jig/ledgers/deferred.md`.
- The two feedback reports staged 2026-11-28: they are `/jig:fix`'s.

## Touches
- `tests/smoke.sh`
- `plugin/templates/jig/jig.py`, only if a failure's cause is there

## Alternatives considered
- Reopen jig-folders: rejected because it is merged and its branch removed; a job of its own is the board's way to fix trunk. [seen]
- Fix on trunk directly: rejected because a change to `tests/` or `jig.py` is a job (AGENTS.md: a task bigger than a one-sentence diff gets a spec). [seen]

## Decisions
- The owner, 2026-11-28, answered "Yes, go ahead" to the hubnode's plan, in which this job's complete check runs at its own gate, before its merge, and not in a batch afterwards. That applies the day's feedback 2 by hand.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
