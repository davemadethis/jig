# Handoff: coordinator-reads-heads

Commit: cceedeb2d16a9f39b91b8f8ff67b0546b54e8e66
Date: 2026-12-28
Spec: .jig/project/specs/coordinator-reads-heads.md
Id: 01MAK94J72464ZXFS9RVWDACD5
Deferred: none
Review: tier 2, effort 3
Ran: claude-opus-5-6 at medium
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
The coordinator skill reads its family from `jig repos`: the head, and each repo on this machine whose config
names it. A member not on the machine is unknown to it, and with the head missing it names that repo and settles
nothing. The head and each member gets a subnode that reads its repo fresh, gives its position and talks with its
hubnode, and writes nothing. Facts start from `jig links --all`, run in the head. The coordinator's standing duty
is stated once: which blocker is first, whether a wait is still real, and which wait is missing.

The spec's first two Givens and its Done-when lines on family types were already true of the text before this job:
no family type was left in the coordinator skill or the rules and skills listed. This job kept them true.

Interpreted: the head gets a subnode too, as the spec counts it in the family (accepted by the hubnode).
Interpreted: the family's coordinator puts the session id of the member's hubnode in the subnode's brief, and sends
the new one when that hubnode is introduced again; the subnode looks none up (accepted by the hubnode).
Interpreted: where no subnode runs for a member, the coordinator talks with that hubnode itself (accepted by the hubnode).
Interpreted: the coordinator keeps each subnode's id in the introductions file, under its own place. The file's home
and shape are as they were, the entry is no introduction, and a subnode that is gone is replaced by a start card
(accepted by the hubnode).

## Done-when evidence
All on cceedeb2, the synced commit.
- No `jig family`, `mono`, `poly`, `meso`, `type` or `kind`:
  `grep -nE "jig family|\b(mono|poly|meso)\b|\b(type|kind)\b" plugin/skills/coordinator/SKILL.md` prints nothing, rc=1.
- The family from `jig repos` and each `head`, and a missing head or member: Your family, step 1.
- Member subnodes, one per member here, what each reads, its hubnode, building nothing: the section Member subnodes.
- Settling chosen by whether the head is docs-only: How you work, by the family's head. A change crossing families is
  the hubnode's: the opening's first bullet.
- The standing duty in one place: Your standing duty.
- "Facts first" names `jig links --all`: Settling a change, step 2.
- No family type in the rules and skills listed: `grep -nEi "\b(mono|poly|meso)\b"` over `rules-repos.md`,
  `rules-jobs.md`, `rules-workflow.md` and the hubnode, subnode, introduce and help skills prints nothing, rc=1.
- At most 20 lines longer than 149: `wc -l plugin/skills/coordinator/SKILL.md` prints 169.

Sections run through `jig queue`: `help`, `slash_names`, `decide`, `rules` (88 PASS, 0 FAIL); `grant`, `feedback`,
`glossary` (58 PASS, 0 FAIL). `check.sh` rc=0.
Not run: the full suite, every other section, and a live coordinator session: the behavior was reviewed as text only.
Changed tests: none.

## Review
Round 1, review-work 2285a808..a5e0c391: 0 blocking. taken: 2 should-fix (a replaced hubnode left its member's subnode
on the old session id; two docs still called every subnode a family's coordinator), 1 optional (the subnode skill's
description left out the member's case), and 1 scope question, answered by the hubnode (the introductions file); deferred: 0.
Round 2, review-change a5e0c391..d874d342: 0 blocking, no findings. taken: 0 should-fix, 0 optional; deferred: 0.

cceedeb2, the sync with main, was not reviewed: its review was waived, under the owner's standing rule for docs-only
changes. Only `CHANGELOG.md` was resolved by hand: it is main's file plus this job's line under Unreleased, Added, its
words unchanged. What the line states:
- "keeps a subnode for a family's head and for each member …, started on your yes, which reads that repo fresh, gives its
  position and talks with its hubnode": the coordinator skill, Member subnodes, and Messages for the yes.
- "starts from what `jig links --all` prints": the same skill, Settling a change, step 2.
- "settles nothing for a family whose head isn't on this machine": the same skill, Your family, step 1.

## Fold-in
- [x] docs/commands.md — updated: what `/jig:coordinator` runs, and the subnode skill's row   (4 files)
- [x] docs/jobs.md — updated: who works or reads in the trunk checkout   (2 files)
- [x] docs/workflows.md — updated: Coordinators, and the lead of Roles   (3 files)

## Shared files changed
- `plugin/skills/coordinator/SKILL.md`: the job's own subject.
- `plugin/skills/subnode/SKILL.md`, `hubnode/SKILL.md`, `help/SKILL.md`: a member's subnode, where each speaks of a coordinator.
- `rules-jobs.md`, `rules-workflow.md`: the same, where they say what a subnode is.
- `docs/commands.md`, `docs/jobs.md`, `docs/metarepos.md`, `docs/workflows.md`: the pages that describe the coordinator.
- `CHANGELOG.md`: a line under Unreleased, Added.

## Test by hand
In a coordinator repo, start a family's coordinator. It should name the head and the members on this machine, and offer a
card for each one's subnode. Take the head out of `jig repos` and start it again: it should name the missing head and
settle nothing.

## Left
Nothing on this job.
