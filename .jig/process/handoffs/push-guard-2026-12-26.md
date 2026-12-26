# Handoff: push-guard

Commit: de2f94188d2629e794de6ce3b0b009a4084a5606
Date: 2026-12-26
Spec: .jig/project/specs/push-guard.md
Id: 01MAR94DW7RTDJDG8GGNM8NBV1
Deferred: .jig/process/deferred/push-guard.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
jig's pre-push hook refuses every push made from a linked worktree, whatever it sends, before it reads anything in `.jig/`. The refusal names the trunk checkout and the command to run there; with nothing to send it names no command, as a bare `git push` there would send trunk. `is_main_worktree` now compares git's own folders, so a main checkout whose `.git` lives elsewhere (a submodule) still pushes, and a push through a worktree's `GIT_DIR` from another folder is refused.

## Done-when evidence
- Items 1 to 4: `python3 .jig/jig.py queue -- bash tests/smoke.sh worktrees merge_after_sync report_fixes release` at de2f9418 → 152 PASS, 0 FAIL, exit 0. Its `push guard:` cases cover main, the job's branch, HEAD, a tag, a deletion, a detached worktree, `GIT_DIR` from outside, nothing to send, an empty `HOME`, a config, map and board that don't load, no `.jig/`, and the trunk checkout's own pushes (main, a job's branch, a tag, `--follow-tags`, a deletion).
- The one changed existing case: `mjob` in `merge_after_sync` pushes the job's branch from the trunk checkout; its source is the spec's Touches.
- Item 5: `plugin/templates/jig/process/rules/rules-jobs.md`, Nodes: a subnode "never pushes, never merges; the pre-push hook refuses every push from a worktree".
- Item 6: `docs/hooks.md` and `CHANGELOG.md` (Unreleased, Changed) in the diff; the `marketing/FEATURES.md` row's text goes to the hubnode with this note.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at de2f9418 → exit 0, no output beyond the queue line
- Sections run: worktrees, merge_after_sync, report_fixes, release. Not run: the complete suite (the checker's), and the other sections `jig next` lists because `jig.py` belongs to every system.

## Review
Round 1, review-work b4bd31d2..691c0f15: 2 blocking (the deletion case expected another command than the refusal names; a push through a worktree's `GIT_DIR` from outside the repo was allowed) — fixed; taken: 2 should-fix (no command named with nothing to send; `docs/hooks.md` says a chained `pre-push.local` runs first), 1 optional (`ls-remote --heads --tags`); deferred: 2
Round 2, review-change 691c0f15..de2f9418: 0 blocking, 0 should-fix; taken: 0; deferred: 2

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because no command changed; its lines on a refused push are the privacy search's   (1 file)
- [x] docs/data.md — no change because it says nothing about pushes   (1 file)
- [x] docs/hooks.md — updated   (1 file)
- [x] docs/interoperability.md — no change because its push lines are the privacy scan and the removed config keys, both as before   (1 file)
- [x] docs/jobs.md — no change because it says nothing about pushes   (2 files)
- [x] docs/metarepos.md — no change because it says nothing about pushes   (1 file)
- [x] docs/records.md — no change because it says nothing about pushes   (1 file)
- [x] docs/workflows.md — no change because it already gives every push to the hubnode   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: the refusal in `cmd_hook`, `push_command`, and `is_main_worktree`.
- `plugin/templates/jig/process/rules/rules-jobs.md`: the subnode's line.
- `docs/hooks.md`: the pre-push line and the chained hook's limit.
- `CHANGELOG.md`: one line under Unreleased, Changed.
- `tests/smoke.sh`: cases at the end of `worktrees`, and `mjob` in `merge_after_sync`.

## Test by hand
Nothing: the smoke cases run real pushes to a local bare remote. It takes effect in a repo once trunk holds this `jig.py`.

## Left
Nothing on this job.
