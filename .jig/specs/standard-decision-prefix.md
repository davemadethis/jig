# standard-decision-prefix: every repo's decision ids are D-####

Source: jig hubnode session / 2026-11-30 / the owner (owner) (staged as standard-decision-prefix.md)

Source: The owner (owner), 2026-11-30, in jig's hubnode session, ruling on records-and-ledgers' review r4 (the pin bump assumed `D-`): "The D prefix should be standard though...", then, asked whether to remove custom prefixes from jig altogether: "yes remove custom and standardize it". And on the id form: "must be D-#### (4 digits)".
Scope: 1.0.0/release-0-18
Kept separate from .jig/specs/windows-native.md: windows-native is building on the owner's PC as its own job (owner, 2026-12-01: "It's already started windows-native"); this one builds here (owner, 2026-12-01: "start standard-decision-prefix").

## Intent
Every jig repo names its decision records `D-####`, four digits. A repo can no longer choose its own prefix.

## Done when
- [ ] `decision_prefix` is gone from `meta.json`, `jig init --meta --prefix` and every reader (`log_prefix` and its callers). Every place that built an id from a prefix uses `D-` (smoke).
- [ ] `jig update --apply` drops `decision_prefix` from a metarepo's `meta.json`, listed under Removed. A repo whose prefix wasn't `D-` gets its ids rewritten to `D-####` in its own text: the records' file names, citations and commit-subject examples. The rewrite is listed under Removed with each old and new id, and is a job's change in a metarepo (M4) (smoke).
- [ ] The M6 commit-subject rule and its example read `D-####` everywhere: the rules, the AGENTS template and jig's messages.
- [ ] The smoke's `E-` prefix cases are removed or turned into the update's conversion case.
- [ ] `marketing/FEATURES.md`: the row that offered a custom prefix says it's retired, and why.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs at this job's own gate.

## Out of scope
- Old ids (`D-001`, three digits) from before records: records-and-ledgers resolves them by number and rewrites them to the new format.

## Touches
- `plugin/templates/jig/jig.py` (`decision_prefix`, `log_prefix`, `init --meta`, M6, update)
- `plugin/templates/jig/process/rules/*.md`, `plugin/templates/AGENTS.md`
- `tests/smoke.sh`
- `docs/**`, `marketing/FEATURES.md`

## Alternatives considered
- Keep custom prefixes, and teach every old-id reader the repo's prefix: rejected by the owner: "remove custom and standardize it". [seen]

## Decisions
- Builds after records-and-ledgers merges, since that job changes every id reader.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
