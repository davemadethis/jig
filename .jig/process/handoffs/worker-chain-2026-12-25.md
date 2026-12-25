# Handoff: worker-chain

Commit: 4f3d5b85d2e0d591258a9f6751d053473365ad42
Date: 2026-12-25
Spec: .jig/project/specs/worker-chain.md
Id: 01MA26XHW00PF09JAVG5FT39Y0
Deferred: .jig/process/deferred/worker-chain.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
A worker starts its own reviewer as a subagent and records the review, so one start can take a job
from build to handoff. At a worker's third strike the investigator finds the cause in a new session
and, once the owner has ruled, makes one fix itself; blocked, it writes a fix brief and a new worker
takes the job with three strikes of its own. `builder` in jig.py replays the job's commits to say who
holds the build, and `jig next`, `jig reviewed` and `jig handoff` read it. Every review is said to run in a "fresh context".
The investigator's step is named `investigate` everywhere jig prints it.

## Done-when evidence
Command, at 4f3d5b85: `jig queue -- bash -c '.jig/process/scripts/check.sh & …; bash tests/smoke.sh next workflow svg help worktrees worktree_setup cheaper_rounds close slash_names'` printed 239 PASS, 0 FAIL, `smoke rc 0`, `check rc 0`.
- A worker's three strikes: section `next`, jobs k and k5 (strikes 1 to 3, a clean review resetting nothing); `rules-workflow.md`, Contracts.
- The investigator's one fix round: `next`, job k (clean: handoff in its session) and k6 (blocked: the brief's path and `k6 work 2`); `investigator/SKILL.md`, step 6.
- Counting: `next`, k6: the fourth blocking review after a bug spec is recorded, the fifth refused; k7 for a bug spec in its own part only.
- `jig next` names step and session: `next` (investigate, bug fix, work 2, fix continue work 2, both review starters) and `worktrees` (a draft's read).
- A worker is a session, other roles may be subagents: `worker/SKILL.md`, Review; `hubnode/SKILL.md`, **review**. Read, not run: this job's own two review-changes were started this way by the worker.
- "Fresh context": `git grep -niE "fresh session" -- plugin README.md docs assets scripts tests` printed nothing at 9f993970, and the scripts/roles_svg.py check exits 0 (section `svg`).
- The fixed rule: section `workflow`, a config setting the reviewer's `fresh` or `session` is refused in the new words.
- Skills and rules: hubnode, subnode, worker, investigator, reviewer and `rules-workflow.md`, read by the reviewers.
- FEATURES row: in the trunk checkout's untracked `marketing/FEATURES.md`, sent before the code.
Sections run: next, workflow, svg, help, worktrees, worktree_setup, cheaper_rounds, close, slash_names. The full suite was not run: it is the gate's.

## Review
- Round 1, review-work to 9f993970: 0 blocking, 6 should-fix, 3 optional. Taken: 6 should-fix, 2 optional; deferred: 1.
- Round 2, review-change 9f993970..ac368666 with the hand-resolved sync ff414732: 1 blocking (`fix_brief` deleted but still called), 1 should-fix, 3 optional. Taken: the blocking one, 1 should-fix, 1 optional and half of another; deferred: 2.
- Round 3, review-change ac368666..4f3d5b85: 0 blocking, 1 should-fix, 1 optional (the two rows of round 2). Deferred: 1.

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
- [x] docs/commands.md — updated: `next`, `checkout`, `reviewed` and `open --draft`   (7 files)
- [x] docs/data.md — no change because it says nothing of roles, reviews or steps   (1 file)
- [x] docs/hooks.md — no change because no hook changed   (1 file)
- [x] docs/jobs.md — updated: the draft's read, Handoff and the third strike   (7 files)
- [x] docs/metarepos.md — no change because it says nothing of who reviews or what follows a strike   (1 file)
- [x] docs/records.md — no change because its two lines on review findings still hold   (1 file)
- [x] docs/workflows.md — updated: the roles and workflow tables, what is fixed, Next step and the drawing   (10 files)

## Shared files changed
- `jig.py`: the count, `next`, `reviewed`, `handoff`, ROLES and FLOWS. `tests/smoke.sh`: their cases.
- `rules-workflow.md`, `rules-handoff.md`, `rules-jobs.md`: who starts and records a review, the chain, the step's name.
- `hubnode`, `subnode`, `worker`, `investigator`, `reviewer`, `drafter` SKILL.md: the same for each role.
- `README.md`, `CHANGELOG.md`, `docs/commands.md`, `docs/jobs.md`, `docs/workflows.md`, `docs/glossary.md`: the pages that said the old way.

## Test by hand
Once this is installed, start one worker on a small job: it should start its reviewer, record it and hand off with no message in between.

## Left
Nothing of the spec. The deferred file holds four findings.
