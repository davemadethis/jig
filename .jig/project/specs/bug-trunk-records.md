# bug-trunk-records: a decisions file resolved on trunk writes numbered records, so trunk's hook takes them

Source: a repo on jig, 2026-12-14 (jig-?feedback-2026-12-14-trunk-records-gated-board-wrapped-invariants), issue 1: "Resolving a decisions file on trunk writes records trunk's hook refuses". The owner, 2026-12-14, there: "it's possible unnumbered is correct, but then hook should not refuse, so jig needs to determine which is the case here"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-trunk-records-gated-board-wrapped-invariants.md)
Scope: 1.0.0/release-0-21-1

## Why
1. Why is the commit refused? M2 refuses a record whose id holds `?` on trunk: "isn't numbered, and main takes numbers only".
2. Why unnumbered? `jig staging resolve` of a `kind: decisions` file always writes `new-<slug>.md`, in whatever checkout it runs.
3. Why can't trunk number it? Only `jig merge` (and `jig merge --number` mid-merge) numbers records; `jig item id`, which numbers a spec or staged file on trunk, refuses a record: "is no item".

## Givens
- [seen] Reproduced here on trunk's `jig.py` (v0.21.0's, the report's `b4b470a4e01a`), in a throwaway repo: a staged decisions file holding one record, `jig staging resolve r.md` printed "`.jig/product/decisions/new-one.md` written"; `git add -A && git commit` was refused: "M2 .jig/product/decisions/new-one.md isn't numbered, and main takes numbers only: `jig merge --number` numbers what a merge in progress brings in". The refusal names a command that refuses outside a merge.
- [seen] `jig item id .jig/product/decisions/new-one.md` refused: "is no item: an item is a file in .jig/project/staging/ or .jig/project/specs/".
- [seen] `rules-decisions.md` (Numbers): a job writes `new-`, and trunk holds numbers only. `rules-staging.md` says a decisions file's resolve "writes its records under their own checks", and nothing of where.
- [seen] Items already take the other road: a spec written on trunk is numbered there (`jig item id`), "numbered on trunk" (d748065).
- [seen] `number_placeholders` numbers each staged `new-` record against the index, past the highest number the folder's history held, and rewrites every citation in the staged files; it reads `HEAD` and the merging commits.

## One layer up
- Two parts of jig disagree on what a record written on trunk is. The rule (trunk holds numbers only) is the one the rest of jig keeps, M2 and items alike, so `resolve` is the part to change.
- Sibling: items written on trunk get their number there; records should too, by the same numbering `jig merge` uses.

## Correction
A correction: `jig staging resolve` of a decisions file, run on trunk, numbers the records it wrote as `jig merge` would, rewriting every citation, then commits them as it commits other resolves. In a job's worktree it writes `new-` as today, for `jig merge` to number.

## Intent
A decisions file resolved on trunk lands numbered records the hook takes, with no hand step.

## Done when
- [ ] In a throwaway repo: stage a decisions file holding one record, `jig staging resolve` it on trunk: it prints the number given, commits `0001-<slug>.md` (or the next number), and the hook takes the commit (smoke).
- [ ] With two records where the second's `## Replaces` names the first by its placeholder, both are numbered and the citation reads the first's number (smoke).
- [ ] In a job's worktree the same resolve writes `new-<slug>.md`, and `jig merge` numbers it, as today (smoke).
- [ ] M2's refusal for an unnumbered record on trunk names `jig staging resolve` on trunk or a job, never `jig merge --number` outside a merge.
- [ ] `rules-staging.md` (resolve of a decisions file) and `rules-decisions.md` (Numbers) say a resolve on trunk numbers its records.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `staging` and `decisions` smoke sections pass while building.

## Out of scope
- Numbering ideas or workarounds written by hand on trunk: nothing reported it; the same helper would take them if a report does.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_staging` resolve of a decisions file, `number_placeholders` or a helper it shares, M2's refusal text)
- `plugin/templates/jig/process/rules/rules-staging.md`, `rules-decisions.md`
- `tests/smoke.sh` (`staging`, `decisions`)

## Alternatives considered
- (b) M2 accepts a `new-` record on trunk in a resolve's commit and a later merge numbers it — rejected because trunk would then hold unnumbered ids that citations and `jig decision` read, breaking the one rule every other reader keeps — this reason is [seen].
- (c) `resolve` refuses a decisions file on trunk and says to land it through a job — rejected because it costs a job, a review and a gate for records the owner already ruled — this reason is [seen]: the owner chose (a) for this job, 2026-12-14.

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-wrapped-invariants: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cards-every-turn: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from check-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-system-guides: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-variant-staging: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from empty-check: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from handoff-review-flow: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from hubnode-guardrails: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from jig-modules: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from lighter-pinning: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from links: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from meta-para-shape: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from one-header-reader: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from per-repo-mcp: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from privacy-job-branches: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from promises: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from record-and-handoff: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from reported-fixes: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from retire-consolidate: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from roadmap-waits: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from setup-config-access: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from skills-point-only: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from source-provenance: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from standards-rulesets: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from superseded-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from survey-page-paths: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from tests-by-module: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from trim: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from update-1-0: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from worker-chain: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Interpreted: of the report's three options the owner asked jig to choose; (a) is chosen because items are already numbered on trunk the same way.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
