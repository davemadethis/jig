# retire-consolidate: no overlap gate between specs; a drafter merges specs by what they build

Source: the owner, 2026-12-14, in jig's hubnode session: "To me the correct time to ask consolidate, why it was added, was right before jobs start. How many of these can we run at once? It never seems to run so it hasn't been very useful... what if multiple workers did multiple jobs and instead of consolidating into one we just batched full checks to run at once. Once each job's review passes, the likelihood of a failure goes down and running the suite fewer times saves time... maybe some of our staged specs already solve what consolidate was meant to help with anyway."
Source: the owner, 2026-12-14, in jig's hubnode session: "agreed, drafters can merge based on what's getting built. often two specs describe changes to the same thing or feedback items address multiple reports of one problem or two specs cover different changes and one needs to win out... those are all better resolved by other means we have or have planned than by consolidate. draft the spec to retire consolidate now and the kept separate lines, etc."
Scope: 1.0.0/release-0-21-1

## Intent
No command refuses or asks because two specs' Touches overlap. Consolidate was added for fewer gates and test runs ("a command to consolidate specs to run as one job: fewer gates, tests, etc"). Batched complete checks give that today (`jig mark gated --batch`), and check-records makes it the rule. Two jobs on one file are `owns`/`shares` and `jig sync`'s. Merging specs stays a drafter's judgment of what is being built, not a reply to a file-overlap list.

## Done when
- [ ] `jig consolidate` is gone: no subcommand, no `overlap_groups`, `group_of`, `group_refusal` or `kept_separate`, and `python3 .jig/jig.py consolidate` exits non-zero as an unknown command (smoke).
- [ ] `jig open` opens a spec whose Touches meet another waiting spec's, with no refusal and no overlap warning. Its warning on Touches paths the job's `owns` and `shares` leave out stays (smoke).
- [ ] `jig staging resolve` resolves a story, request or report whose spec's Touches meet another waiting spec's (smoke). On this repo, after the merge, `jig staging resolve` of each of the 33 reports carried by a spec on trunk prints `carried by <spec>`.
- [ ] `jig rig` groups items only by dependency (`after:`, `Build after`, an open job): no item's `opens` is `answer`, and its output has no overlap pairs. Its "in <release>, and no handoff note names it" label stays on a spec the newest release holds (smoke).
- [ ] No `Kept separate from` line is left in `.jig/project/specs/` on trunk, except in the specs of jobs open when this merges (their merge deletes them). `grep -rn 'Kept separate' plugin/ docs/ tests/` prints nothing.
- [ ] The drafter skill's Consolidate section becomes Merge: a drafter writes one spec from several when they change the same thing, when several reports are one problem, or when two specs conflict and one must win. It carries every input's `Source:` lines, unchanged, and `## Proposals` when an input names a metarepo proposal branch. The hubnode commits it on trunk with the `git rm` of the inputs, as now. It names no command and no overlap list.
- [ ] The rig skill drops "One job for a group" and "Keep an item apart". The stage skill drops resolve's overlap refusal. The hubnode skill drops "run `jig consolidate` first" from opening a job. The fix skill's grouping by root cause stays the drafter's judgment, and its closing consolidate is gone.
- [ ] `rules-jobs.md` (The board: "Overlapping specs are answered before they open" and its paragraph), `rules-workflow.md` (the drafter row's steps, the Feedback flow, the rig paragraph on overlapping ready items), `docs/commands.md` and `docs/workflows.md` describe the above, and say nothing of consolidate or `Kept separate`.
- [ ] `tests/smoke.sh`'s `sec_consolidate` section and the rig cases that assert overlap groups are removed or rewritten to the above. `tests/queue-experiment.sh` no longer names the section. `bash tests/smoke.sh rig rules` passes.
- [ ] `marketing/FEATURES.md`'s `jig consolidate` row says it was retired, why (batched complete checks and check-records give fewer test runs, `owns`/`shares` and sync handle collisions), and that the drafter's Merge keeps merging by meaning. Rows that name consolidate or `Kept separate` are updated.
- [ ] `CHANGELOG.md` under `## Unreleased`: `jig consolidate` is removed; `Kept separate from` lines are no longer read and can be deleted.

## Out of scope
- How many full suites a batch runs, and when: check-records' job.
- Collision between two open jobs on one file: already `owns`/`shares`, R3 and `jig sync`.
- Grouping a staged decisions file's entries by Touches for one rig question (FEATURES "Rig asks once per batch"): that groups entries within one file for one question, not specs into jobs, and stays.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_consolidate`, the overlap helpers, `jig open`, `jig staging resolve`, `rig_items` and the rig grouping, the subcommand table)
- `plugin/skills/drafter/SKILL.md`, `plugin/skills/rig/SKILL.md`, `plugin/skills/stage/SKILL.md`, `plugin/skills/hubnode/SKILL.md`, `plugin/skills/fix/SKILL.md`
- `plugin/templates/jig/process/rules/rules-jobs.md`, `plugin/templates/jig/process/rules/rules-workflow.md`
- `docs/commands.md`, `docs/workflows.md`
- `tests/smoke.sh`, `tests/queue-experiment.sh`
- `marketing/FEATURES.md`, `CHANGELOG.md`
- `.jig/project/specs/` (the `Kept separate` lines in check-records, empty-check, handoff-review-flow, jig-modules, release-and-rollout, standards-rulesets, tests-by-module, trim, update-1-0 and worker-chain)
- Process work: rules (`rules-jobs.md`, `rules-workflow.md`) and skills, by the Homes test in `rules-docs.md`.

## Alternatives considered
- Count overlap only for files outside `common` and `append_files`: rejected. The owner agreed to it, but it only moved jig's own count from 380 pairs to 367, since every spec touches `jig.py`. [seen]
- Ask only about specs the roadmap lets open together: rejected. It cleared 39 of 333 pairs on trunk, because most pairs involve specs no scope holds yet or scopes that run in parallel. The owner: "Resolving 33 of 380 is hardly a win for consolidate." [seen]
- Wait for jig-modules to split `jig.py`, then count overlap by module: rejected. It sharpens a check whose purpose batching already serves, and leaves resolve blocked until then. [assumed]

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-wrapped-invariants: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cards-every-turn: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from check-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from coordinator-subnode: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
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
- Kept separate from release-and-rollout: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from requirement-sources: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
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
- Interpreted: rig's overlap grouping ("One job for a group", "Keep an item apart", `opens: answer`) is retired with consolidate. It is the same check, the same `Kept separate` lines, and the same refusal `jig open` made, so the owner's "the kept separate lines, etc." covers it.
- Interpreted: the drafter's step is named `group` (drafter: spec, group; Feedback: `group ⇢ bug + spec ⇢ Job`) because `merge` is the hubnode's step. The hubnode accepted it, 2026-12-14.
- Interpreted: the specs of open jobs (pairs, scrub-public-history) keep their `Kept separate` lines. Editing them on trunk would only conflict with their branches, and their merge deletes them.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
