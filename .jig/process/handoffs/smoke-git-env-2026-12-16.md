# Handoff: smoke-git-env

Commit: aa9c206e21a0c747d1cf6c846bdaab1b25f11166
Date: 2026-12-16
Spec: .jig/project/specs/smoke-git-env.md
Deferred: .jig/process/deferred/smoke-git-env.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high

## Built
tests/smoke.sh clears every `git rev-parse --local-env-vars` variable before any case, so a caller's GIT_DIR (git bisect run, a hook) can't write into its repo. A new section, git_env, runs versioning with GIT_DIR/GIT_WORK_TREE set to a scratch repo and shows that repo unchanged. The `next` case "the line removed later in the part counts for nothing" deletes only the Bug-for: line, so the spec keeps its id.

## Done-when evidence
- unset at the top with its why: tests/smoke.sh:11-13.
- git_env case: `jig queue -- bash tests/smoke.sh next git_env` printed PASS for both git env cases. With the unset line removed (a scratch copy of smoke.sh), both FAIL: the scratch repo's config gained a [user] block.
- next case: same run, `PASS  next and reviewed: the line removed later in the part counts for nothing`.
- `jig queue -- .jig/process/scripts/check.sh`: exit 0, no output; `jig queue -- bash tests/smoke.sh next git_env`: exit 0, 56 PASS, 0 FAIL.
- Sections run: next, git_env (versioning runs inside git_env). The complete check is the checker's, on trunk before the release.

## Review
Round 1, review-work aa9c206: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1

## Fold-in
Only tests/smoke.sh changed; no documentation page covers the smoke suite's setup, so nothing went stale.
- [x] no code changed — nothing to fold in

## Shared files changed
tests/smoke.sh (shared): both fixes live there. The new section is appended before UNITS, and git_env is added to the end of the UNITS line.

## Test by hand
Nothing to click. Optionally run `GIT_DIR=<scratch>/.git GIT_WORK_TREE=<scratch> bash tests/smoke.sh versioning` and see <scratch>/.git/config unchanged.

## Left
Nothing on this job.
