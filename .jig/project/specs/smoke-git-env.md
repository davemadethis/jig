---
kind: spec
target: this
change: new
destination: .jig/project/specs/smoke-git-env.md
source: the 0.22.0 batch check / 2026-12-16
---
# smoke-git-env: the tests clear git's variables, and the stale id test keeps its id

Source: the 0.22.0 batch check, 2026-12-16: "next and reviewed: the line removed later in the part counts for nothing" failed after random-ids ("an item keeps its id to its end"); and the `git bisect run` that `jig checked --trace` prints passed its git environment into the tests, whose setup wrote `core.bare=true` and a test user into the real repo's `.git/config`.
Source: the owner, 2026-12-16, asked for one job for both: "Both, and spin out another subnode awaiting my prompt".

## Intent
The tests run with none of the caller's git variables, so a run under `git bisect run` or a hook can't write into the real repo; and the `next` case that removes a `Bug-for:` line removes only that line, keeping the spec's id.

## Done when
- [ ] `tests/smoke.sh` clears every variable `git rev-parse --local-env-vars` lists before any case runs, with a comment saying why (a caller's `GIT_DIR` sent setup commands into the real repo).
- [ ] A smoke case runs a section with `GIT_DIR` and `GIT_WORK_TREE` set to a scratch repo and shows that repo's config unchanged afterwards.
- [ ] The `next` case "the line removed later in the part counts for nothing" (tests/smoke.sh, section `next`) deletes only the `Bug-for:` line, no `inum`, and passes.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh next` pass while building. The complete check runs on trunk before the release.

## Out of scope
- `jig checked --trace`'s printed command itself: once the tests clear the variables, the printed bisect is safe as it is.

## Touches
- `tests/smoke.sh`

## Alternatives considered
- Clearing the variables in `jig checked --trace`'s printed command: it fixes that one caller and leaves a hook or any other wrapper able to do the same; clearing them where the tests start covers every caller.

## Decisions
Kept separate from bug-foldin-unticked: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); bug-foldin-unticked is later work.
Kept separate from bug-mark-gated-board: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); bug-mark-gated-board is later work.
Kept separate from bug-share-owned-path: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); bug-share-owned-path is later work.
Kept separate from bug-wrapped-invariants: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); bug-wrapped-invariants is later work.
Kept separate from cards-every-turn: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); cards-every-turn is later work.
Kept separate from check-records: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); check-records is later work.
Kept separate from coordinator-subnode: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); coordinator-subnode is later work.
Kept separate from cross-system-guides: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); cross-system-guides is later work.
Kept separate from cross-variant-staging: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); cross-variant-staging is later work.
Kept separate from empty-check: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); empty-check is later work.
Kept separate from handoff-review-flow: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); handoff-review-flow is later work.
Kept separate from hubnode-guardrails: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); hubnode-guardrails is later work.
Kept separate from jig-modules: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); jig-modules is later work.
Kept separate from lighter-pinning: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); lighter-pinning is later work.
Kept separate from meta-para-shape: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); meta-para-shape is later work.
Kept separate from one-header-reader: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); one-header-reader is later work.
Kept separate from per-repo-mcp: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); per-repo-mcp is later work.
Kept separate from promises: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); promises is later work.
Kept separate from record-and-handoff: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); record-and-handoff is later work.
Kept separate from requirement-sources: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); requirement-sources is later work.
Kept separate from roadmap-waits: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); roadmap-waits is later work.
Kept separate from setup-config-access: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); setup-config-access is later work.
Kept separate from skills-point-only: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); skills-point-only is later work.
Kept separate from standards-rulesets: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); standards-rulesets is later work.
Kept separate from survey-page-paths: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); survey-page-paths is later work.
Kept separate from tests-by-module: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); tests-by-module is later work.
Kept separate from trim: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); trim is later work.
Kept separate from update-1-0: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); update-1-0 is later work.
Kept separate from worker-chain: this job is the two tests/smoke.sh lines that block the 0.22.0 release's complete check, opened on the owner's word (2026-12-16); worker-chain is later work.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
