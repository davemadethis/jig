# fix-stale-smoke: entry_globs and rig_batch follow the decision records

Source: jig hubnode session / 2026-12-02: one-config's worker found `entry_globs` (11 failures) and `rig_batch` (3) failing the same way on main ("its fixtures stage `.jig/product/decisions.md`, gone since records"), as fix-close-smoke found for `close`: records-and-ledgers (2a5f638) moved the log, and these cases still name the old path.
Scope: 1.0.0/release-0-18

## Intent
The `entry_globs` and `rig_batch` smoke sections pass on main, and so does the `folders` guard, so the complete check before the release can. `rig` reads a staged decisions file in the records shape, the one `staging resolve` takes: its records' Touches pages and `.jig/product/decisions/`, as `rules-workflow.md` says.

## Done when
- [ ] Each failing case in `entry_globs` and `rig_batch` names the paths jig uses now for decision records and ideas (`.jig/product/decisions/`, `.jig/product/ideas/`), not the old single files, and still tests what its message says. A fixture that only exists to stand for an old layout keeps the old path.
- [ ] `decisions_touches` gives a record-shape staged body (`- **Touches:** …`) its pages, and the file's own touch is `.jig/product/decisions/`. `rig_batch`'s `sdec` stages records (`srec`), and a new case shows two record-shape staged decisions files touching one page meet on that page in rig, not only in the records folder.
- [ ] The `folders` guard ("no git call in jig.py reads a path at a revision…") passes: `board_follows`' `git diff` of the working tree carries the guard's `# jig-path:` mark with its reason.
- [ ] `python3 .jig/jig.py queue -- bash tests/smoke.sh entry_globs rig_batch folders` passes with 0 FAIL.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` passes.

## Out of scope
- Any other `jig.py` change: beyond `decisions_touches` (and rig's append-only flag counting the records folder it now names) and the guard's mark in `board_follows`, the code is right and the tests are stale.
- Sections not found failing: the complete check before the release finds any others.

## Touches
- `tests/smoke.sh` (the `entry_globs` and `rig_batch` sections)
- `plugin/templates/jig/jig.py` (`decisions_touches` and rig's `append_only` flag; `board_follows`, the guard's mark only)

## Alternatives considered
- Fix them inside one-config, whose worker found them: rejected, since the break is main's own and one-config's diff doesn't touch them. [seen]

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
