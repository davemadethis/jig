# Handoff: staged-source-visible

Commit: aea153faeab08084711c1ca767d54498175d25c0
Date: 2026-12-25
Spec: .jig/project/specs/staged-source-visible.md
Id: 01MANGKB0SHCWNFNK3YRQZRYKH
Deferred: .jig/process/deferred/staged-source-visible.md
Review: tier 2, effort 3
Ran: claude-opus-5-6 at medium

## Built
The drafter's skill, the subnode's skill and the staging rules each say, in one sentence, that a staged doc missing from a worktree is in the trunk checkout's `.jig/project/staging/`: ask the hubnode for it, and never write it again from a description. Text only, no code.

## Done-when evidence
- Both skills say it: `plugin/skills/drafter/SKILL.md`, at the end of the paragraph on staged files being context; `plugin/skills/subnode/SKILL.md`, at the end of Check in step 2. `git show aea153fa` shows both.
- `rules-staging.md` says the same: Staging, first paragraph, after the sentence that says a staged doc is untracked until a roadmap entry holds it.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → exit 0. Also `claude plugin validate ./plugin` → `Validation passed`, and `python3 .jig/jig.py rules` → `ok`.
- Test sections run: none. The diff is skill and rules text, and no smoke case was added.

## Review
Round 1, review-work df42f603..aea153fa: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 2.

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
- [x] docs/commands.md — no change because its rows say what the drafter, subnode and staging commands do, and none of that changed   (2 files)
- [x] docs/jobs.md — no change because it says nothing about where a staged doc is, and what a worktree holds is unchanged   (1 file)
- [x] docs/records.md — no change because it says staged docs nobody holds stay untracked, which is still so   (1 file)
- [x] docs/workflows.md — no change because no workflow, role or step changed   (2 files)

## Shared files changed
- `plugin/skills/drafter/SKILL.md`, `plugin/skills/subnode/SKILL.md`: the sentence, on lines of its own, as the spec's Touches names.
- `plugin/templates/jig/process/rules/rules-staging.md`: the same sentence; the line is broken around it, with no other word changed.
- `CHANGELOG.md` is shared but unchanged: a release's reader has nothing to act on.

## Test by hand
Nothing to click. Read the sentence in each of the three files.

## Left
Nothing on this job.
