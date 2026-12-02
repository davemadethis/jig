# fix-close-smoke: the `close` smoke section follows the decisions log's path

Source: jig hubnode session / 2026-12-02: windows-native's sync worker found `close` failing on main ("fails the same two cases … on `.jig/product/decisions.md: No such file`"), and the check role traced it at 85c3873: 45 PASS, 2 FAIL, broken by records-and-ledgers (2a5f638), which moved `LOG` and left the two cases naming the old path.
Scope: 1.0.0/release-0-18

## Intent
The `close` smoke section passes on main, so the complete check before 0.18.0 can.

## Done when
- [ ] The two `close` cases ("jig rig --close resolves the request, leaves the decisions file staged, and the log holds the entry once" and "by hand, the title-only match isn't taken for the log's entry: resolve adds the new one, a proposal, as an idea") name the paths jig uses now for the decisions log and the ideas file, not `.jig/product/decisions.md` and `.jig/product/ideas.md`.
- [ ] `python3 .jig/jig.py queue -- bash tests/smoke.sh close` passes: 47 PASS, 0 FAIL.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` passes.

## Out of scope
- Any change to `jig.py`: the code is right and the tests are stale.
- Other sections: only `close` was found failing.

## Touches
- `tests/smoke.sh` (the `close` section)

## Alternatives considered
- Fix it inside windows-native, whose worker found it: rejected, since that job is being cut back to what Windows needs, and this break is main's own. [seen]

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
