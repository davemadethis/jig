---
id: 01MANGK7R9HBYVC9ZAM6YA4M9Y
target: jig
kind: spec
change: new
destination: .jig/project/specs/ruleset-budget-and-trim.md
source: the owner / 2026-12-19
---
# ruleset-budget-and-trim: enforce `RULES_CAP` (200 lines) in `check.sh` and refuse any change that raises it

Source:
- The owner, 2026-12-19: "What specs would you stage to the repo to improve its score (and it's quality as a tool)" — selected `ruleset-budget-and-trim` from the proposed specs.
- The owner, 2026-12-24: "skills-point-only trims, the set 1 spec keeps only the enforcing check".

Build after `skills-point-only`

## Intent

Hold `jig`'s own 200-line ruleset budget (`RULES_CAP = 200`) in `.jig/process/scripts/check.sh`, so a ruleset that grows past it is refused at the quick check, and refuse any change that raises the cap to fit an oversized ruleset. Trimming the rulesets is not this spec's work.

## Givens

- `[seen]` `plugin/templates/jig/jig.py` defines `RULES_CAP = 200` because roles load each ruleset whole, but reports breaches only as a soft `jig survey` notice (`jig.py:108`).
- `[seen]` `skills-point-only.md` (in `.jig/project/specs/`) already requires "each ruleset is 200 lines or under, or carries a one-line reason for staying over". It runs right after `tests-by-module`, so jobs after it may have made a ruleset longer. This job checks first (`wc -l`), and shortens or gives a reason for any over the cap before it turns the check on.
- `[seen]` `AGENTS.md` defines `jig`'s quick check as `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` (exit 2 on failure) and complete check as `tests/smoke.sh`.

## Decisions

- `Interpreted:` Build after `skills-point-only` (a `Build after` line, since it is in the specs folder, not staging), so the check lands on rulesets that job already shortened. This replaces the earlier ordering behind the Second Trim.
- `Interpreted:` Add a quick-level check in `.jig/process/scripts/check.sh`, with a hard smoke-test refusal, that fails (exit 2), naming the file and its line count, when any `plugin/templates/jig/process/rules/rules-*.md` exceeds `RULES_CAP` unless line 2 of that file carries the exact marker `<!-- rules-cap: <reason> -->`.
- `Interpreted:` **Anti-budget-ratchet rule:** refuse any change that raises `RULES_CAP` above 200, instead of trimming, to fit an oversized ruleset. Raising it takes an explicit owner decision record, never a silent cap change in a feature diff.
- `Interpreted:` This job changes no ruleset's prose and no hook or command rule.

## Done when

- [ ] `.jig/process/scripts/check.sh` (quick check) enforces the 200-line `RULES_CAP` on `plugin/templates/jig/process/rules/rules-*.md`, exiting 2 and naming the offending file and line count when exceeded without the line-2 marker, with a smoke test proving the refusal on an over-cap ruleset and one that a change setting `RULES_CAP` above 200 is refused (the anti-ratchet invariant).
- [ ] A ruleset over 200 lines with a valid `<!-- rules-cap: <reason> -->` line 2 passes; one with an empty reason does not (smoke).
- [ ] All existing `tests/smoke.sh` checks pass unchanged.

## Out of scope

- Trimming `rules-docs.md`, `rules-roadmap.md`, `rules-workflow.md`, `rules-decisions.md`, `rules-jobs.md` or any other ruleset: `skills-point-only.md`.
- Authoring `rules-code.md`, `rules-tests.md` or `rules-formats.md` (owned by `.jig/project/specs/standards-rulesets.md`).
- Changing `jig.py`'s enforced rules or git hooks.

## Touches

- `.jig/process/scripts/check.sh`
- `tests/smoke.sh`

## Alternatives considered

- `Interpreted:` **Raise `RULES_CAP` from 200 to 450 lines.** Rejected: it normalizes context bloat on every role session instead of keeping rulesets concise like `rules-data.md` (`[seen]`, 68 lines).
- `Interpreted:` **Keep `RULES_CAP` as a `jig survey` notice only.** Rejected: rulesets drifted far past 200 lines because passive notices do not block commits (`[seen]`).
- `Interpreted:` **Trim the five rulesets in this spec too.** Rejected. The owner, 2026-12-24: "skills-point-only trims, the set 1 spec keeps only the enforcing check".

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
