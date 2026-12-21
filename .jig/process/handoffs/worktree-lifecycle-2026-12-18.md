# Handoff: worktree-lifecycle

Commit: 6bc8ef8ca21f1b373697960923b691a242eb13d8
Date: 2026-12-18
Spec: .jig/project/specs/worktree-lifecycle.md
Id: 01MA26XHW5T1HXE4G4W4HC8C3K
Deferred: .jig/process/deferred/worktree-lifecycle.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-5 at medium

## Built
Every worktree jig uses is now made by a jig command and removed by the command that records its step, through one safety check (`checkout_problem`: no branch checked out, no merge in progress, nothing that no commit carries; ignored files go with it, named).
`jig checkout review|check|publish` makes `review-<job>`, `check-<name>` and `publisher-<tag>`. `jig reviewed` records the review checkout's commit and removes it; `jig checked`, a `--needs check` answer and a passing `jig pair check` remove theirs. The gate's failure paths, `jig mark` and `jig update --apply` use the same check.
`jig open --draft` opens a job that writes a spec and builds nothing: a Draft flow (`spec | group | bug ⇢ read → merge`) in `jig flows` and `jig next`. A draft lands by `jig merge` with no note, gate or check, refused with no read at its tip, a read that left blocking findings, or a change outside the specs, staging and its owns. `jig merge --done` ends a merge finished by hand after conflicts, removing the job's worktree and branch.
`jig open` refuses `review-`/`check-`/`publisher-` names; `jig status` lists every other worktree with what it is for and its porcelain. The reviewer gains `## A draft` (the five questions) and `/jig:stage` points there. Eleven skills, six rules and three docs name jig's commands in place of hand `git worktree add`/`remove`; the roles-and-flows drawings are redrawn.

## Done-when evidence
- One maker, Review, Check, Draft jobs, A draft's read, Safety, Names, Visibility, Update, Publish: `python3 .jig/jig.py queue -- bash tests/smoke.sh worktrees workflow check_levels inbox pairs next update stubnode` at 6bc8ef8c → 457 PASS, 0 FAIL, exit 0
- Text: `grep -rn "worktree add\|worktree remove" plugin/skills plugin/templates/jig/process docs` prints three lines: adopt/SKILL.md 232 and 234 (adopt's own removal of an adopted repo's worktree, left a hand step: the spec's Interpreted line) and update/SKILL.md 32 (what update's refusal names for a worktree outside jig's folder).
- FEATURES rows: sent to the hubnode, who added them to `marketing/FEATURES.md` in the trunk checkout (gitignored there), including `--done` and the blocking-read refusal.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at 6bc8ef8c → exit 0. `claude plugin validate ./plugin` → ✔ Validation passed.
- Sections run: worktrees, workflow, check_levels, inbox, pairs, next, update, stubnode (and, in earlier rounds, metarepo, merge_after_sync, slash_names, release, decisions, roadmap, decide).

## Review
Round 1, review-work dfbcd4ea..0967800b: 2 blocking (B1, the FEATURES rows not yet in the trunk checkout, landed by the hubnode; B2, no jig step ended a merge finished by hand) — fixed; taken: 2 should-fix (S3, a draft merging over a blocking read; S4, the reviewer's text for reads with no job), 1 optional (O7, the check checkout's line); deferred: 2 (O5, O6)
Round 2, review-change 0967800b..787cc77b: 1 blocking (N1, rules-handoff still ended the hand merge at the commit) — fixed; taken: 1 should-fix (N2), 2 optional (N4, N5); N3 the hubnode's; deferred: 0
Round 3, review-change 787cc77b..010f8f7c (the fix and the sync): 0 blocking, 0 should-fix; taken: 1 optional (O-a, the hubnode skill's close-the-sessions line); deferred: 0
Round 4, review-change 010f8f7c..6bc8ef8c (light: skill text, tier 2, effort 3): 0 blocking; taken: 0; deferred: 2 (a, b)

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
- [x] docs/commands.md — updated: `jig open --draft`, `jig checkout`, `jig merge --done` and `jig status`'s other-worktrees lines   (12 files)
- [x] docs/data.md — no change because it names no worktree, review, check or draft record (grep for worktree, reviewed, checked, draft: none)   (1 file)
- [x] docs/hooks.md — no change because its worktree lines (40, post-checkout's setup run; 77, a stubnode's merged-scope cleanup) describe hooks this job didn't change   (1 file)
- [x] docs/jobs.md — updated: worktrees made and removed by jig, the draft job, the handoff's review checkout   (6 files)
- [x] docs/metarepos.md — no change because its draft mentions (93, 119) are `roadmap --draft` and a designer's drafts, not draft jobs; M5's sentence lives in rules-metarepo.md, updated   (3 files)
- [x] docs/records.md — no change because its only draft line (128) is `roadmap --draft`; reviewed.log's shape is unchanged   (3 files)
- [x] docs/workflows.md — updated: the reviewer's read step, the Draft row and the drawing's alt text   (10 files)

## Shared files changed
- plugin/templates/jig/jig.py: the checkout commands, the one removal check, draft jobs, `merge --done`, the status listing, update's scratch kinds.
- tests/smoke.sh: new section `sec_worktrees` (in UNITS after worktree_setup); update, merge_after_sync, pairs and stubnode cases for the new removals and messages; the sync kept main's `decide` beside it.
- plugin/skills/{hubnode,subnode,drafter,reviewer,update,checker,fix,investigator,publisher,release,stage}/SKILL.md: name jig's checkouts and draft jobs in place of hand worktree steps.
- plugin/templates/jig/process/rules/rules-{jobs,workflow,inbox,pairs,metarepo,handoff}.md: the same in the rules; rules-handoff for `merge --done`.
- docs/{jobs,workflows,commands}.md (common): the pages for the commands changed.
- assets/roles-and-flows-{light,dark}.svg: redrawn for the reviewer's read and the Draft flow (derived on trunk since dfc84de6; derive.sh redraws them at merge).
- marketing/FEATURES.md: rows added by the hubnode in the trunk checkout.

## Test by hand
In a scratch repo: `jig open j`, commit on it, `jig checkout review j`, then `jig reviewed` in j's worktree; `.git/jig/worktrees/review-j` is gone and reviewed.log holds its commit. `jig checkout check`, then `jig checked …` there: check-main is removed and the shell is told where to cd. `jig open d --draft`, commit a spec, `jig merge d` refuses with no read; `jig reviewed` in d's worktree, then `jig merge d` lands it. `jig status` lists a leftover worktree as nobody's.

## Left
Nothing on the spec. Deferred, in the deferred file: O5, O6 (round 1) and the two light-review optionals (round 4).
