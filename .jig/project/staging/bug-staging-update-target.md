---
staged: true
target: jig
kind: spec
change: new
destination: .jig/project/specs/bug-staging-update-target.md
source: jig hubnode session / 2026-12-05 / the owner, at the 0.20.0 retro: "take the triage's recommendations"
status: staged
---

# A `change: update` story or report resolves only once the spec it names carries its mark

Source: jig hubnode session / 2026-12-05 / the owner, at the 0.20.0 retro: "take the triage's recommendations" (a deferred should-fix from the feature-request job, 2026-11: "user-story/feedback update resolves on any spec carrying the mark").
Scope: 1.0.0/build-any-order

## Intent
`jig staging resolve` of a `user-story` or `feedback` file with `change: update` checks that the spec its `destination` names is the one carrying the mark, as it already does for a `feature-request`.

## Done when
- [ ] `cmd_staging`'s check that the named spec landed covers `user-story` and `feedback` as well as `feature-request`: a mark on any other spec is refused, naming the spec the file names (smoke, one case per kind; each fails with jig.py from before the change).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `staging` smoke section pass.

## Touches
- `plugin/templates/jig/jig.py`: `cmd_staging`
- `tests/smoke.sh`: the `staging` section
- `CHANGELOG.md`
