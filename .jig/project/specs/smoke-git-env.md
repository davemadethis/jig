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

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
