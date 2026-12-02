# fix-stale-smoke: entry_globs and rig_batch follow the decision records

Source: jig hubnode session / 2026-12-02: one-config's worker found `entry_globs` (11 failures) and `rig_batch` (3) failing the same way on main ("its fixtures stage `.jig/product/decisions.md`, gone since records"), as fix-close-smoke found for `close`: records-and-ledgers (2a5f638) moved the log, and these cases still name the old path.
Scope: 1.0.0/release-0-18

## Intent
The `entry_globs` and `rig_batch` smoke sections pass on main, so the complete check before the release can.

## Done when
- [ ] Each failing case in `entry_globs` and `rig_batch` names the paths jig uses now for decision records and ideas (`.jig/product/decisions/`, `.jig/product/ideas/`), not the old single files, and still tests what its message says. A fixture that only exists to stand for an old layout keeps the old path.
- [ ] `python3 .jig/jig.py queue -- bash tests/smoke.sh entry_globs rig_batch` passes with 0 FAIL.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` passes.

## Out of scope
- Any change to `jig.py`: the code is right and the tests are stale.
- Sections not found failing: the complete check before the release finds any others.

## Touches
- `tests/smoke.sh` (the `entry_globs` and `rig_batch` sections)

## Alternatives considered
- Fix them inside one-config, whose worker found them: rejected, since the break is main's own and one-config's diff doesn't touch them. [seen]

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
