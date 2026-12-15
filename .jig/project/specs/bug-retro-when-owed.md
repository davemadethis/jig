# bug-retro-when-owed: a release waits on a retro only when there is something for it to settle

Source: a repo on jig, 2026-12-14 (jig-?feedback-2026-12-14-release-asks-empty-retro): "`jig release` requires a retro when there is nothing to retro". The owner, 2026-12-14, there: "dont require retros where there's nothing to retro, write the report. Drop it from the release process in this repo."
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-release-asks-empty-retro.md)
Scope: 1.0.0/release-0-21-1

## Why
1. Why is a release refused with nothing to settle? `retro_problems` returns "no retro for vX.Y.Z" whenever the retro file is absent.
2. Why does absence alone refuse? The file test runs first, before and regardless of whether a deferred file or a workaround record exists.
3. Why was it built so? `rules-release.md` (Retro): "Every release has a retro": the retro is treated as the release's record, not only as the settling of findings.

## Givens
- [seen] `plugin/templates/jig/jig.py` `retro_problems`: with no retro file it returns the refusal even when `.jig/process/deferred/` is empty or absent; a milestone also refuses a retro with no `## Workarounds` section when no workaround record exists.
- [seen] The function's own docstring: "Nothing has to be resolved." Its other tests are per item: a deferred file the retro doesn't name, a workaround record with no line.
- [seen] `rules-release.md` (Retro): "Every release has a retro" and "`jig release` refuses while no retro exists for the version".
- [seen] `tests/jrel.sh` writes a retro before every smoke release, so the smoke never meets the empty case.
- [seen] Trunk's `jig.py` is the report's `b4b470a4e01a` (v0.21.0).
- [assumed] The retro's other work at a release (No phase triage, skill capture) belongs at the end of a task (`/jig:retro`, "at the end of a task") and needs no gate. This is the owner's to confirm: it changes a rule.

## One layer up
- The sibling tests in the same function already ask only for what exists. The two unconditional refusals are the missing file and a milestone's missing `## Workarounds` section.
- Pattern to follow: those per-item loops. Nothing to name, nothing to refuse.

## Correction
A correction: the retro is required when `.jig/process/deferred/` holds a file, or, on a milestone, when a workaround record exists. With neither, `jig release` proceeds with no retro file. A retro already written is still read and held to its checks.

## Intent
A release waits on a retro only when there is something for the retro to settle.

## Done when
- [ ] In a repo with no deferred file and no workaround record, `jig release --version X.Y.Z` with no retro file releases; the same for a milestone (smoke).
- [ ] With one deferred file and no retro, it is refused and names `/jig:retro` (smoke).
- [ ] On a milestone with one workaround record and no retro, it is refused; on a non-milestone with that record and no deferred file, it releases (smoke).
- [ ] A retro written anyway is still checked as today (smoke).
- [ ] `rules-release.md` (Retro), the retro and release skills, and `docs/` say when a retro is required, not that every release has one.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh release` pass while building.

## Out of scope
- What a retro holds when one is required.

## Touches
- `plugin/templates/jig/jig.py` (`retro_problems`)
- `plugin/templates/jig/process/rules/rules-release.md` (Retro)
- `plugin/skills/retro/SKILL.md`, `plugin/skills/release/SKILL.md`
- `docs/workflows.md` or `docs/commands.md`, wherever they say every release has a retro
- `tests/smoke.sh` (`release`), `tests/jrel.sh`

## Alternatives considered
- `/jig:retro` writes an empty retro automatically — rejected because the release still stops for a session step and a file that says nothing — this reason is [seen].
- A per-repo switch that turns retros off — rejected because it would also skip real deferred findings, and the owner's words in the report are "where there's nothing to retro" — this reason is [seen].

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-staged-attachments: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-trunk-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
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
- Interpreted: the reporting repo's owner asked for this in that repo; jig's rule "Every release has a retro" changes only on jig's owner's word, which this spec waits on.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
