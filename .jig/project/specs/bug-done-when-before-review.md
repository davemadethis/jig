---
id: 01MARER1QXYKVZENTQFKNVVJV3
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-done-when-before-review.md
source: /jig:fix, 2026-12-25, from a report by a repo on jig
joined-from: 01MARJ6XAX0QW9RVXEQH004FC1
---
# bug-done-when-before-review: the worker answers each Done when item before a review, not after the last one

Source: a repo on jig, 2026-12-25: "The worker proves each Done-when item only after the reviews, so misses it could have found itself cost review rounds"
Rests on: none

## Why
1. Why did reviews find misses that one command shows? The worker had run its checks, but had not held the change against each Done when item.
2. Why not? The worker skill starts a review "When the checks pass". Its report holds the checks and the changed tests, and no item.
3. Why is that all? The item-by-item answer has one home, the handoff note's `## Done-when evidence`, and the note is written after the last review.

## Givens
- [seen] `plugin/skills/worker/SKILL.md`: Review starts at "When the checks pass" (line 110), and the report is "the checks run with their output, and the list of changed tests" (114). The note's evidence is `NOTE` in `jig.py` (4153).
- [seen] `plugin/skills/reviewer/SKILL.md`, question 1 (62), asks for evidence on every item. `review_packet` prints the spec's path, the diff, the last findings and no evidence, so each reviewer works it out afresh.
- [seen] jig's own history: 43 jobs with a handoff note merged from 2026-12-18 to 2026-12-25, 29 of them with a blocking finding, 52 findings in all (the `## Review` rounds of each job's newest note). At least eight, one each in eight jobs, broke a Done when line that a command or a search shows:
  - `rig-embeds-wave-plan`: a section to "end no longer than" it began went from 156 words to 174 (`wc -w` at the reviewed commit). This is the report's line limit, in this repo.
  - `trim`: "legacy board names" gone, with `LEGACY_BOARD` still in `jig.py`. `cards-every-turn`: "no skill draws one on its own", with the drafter skill drawing one. `bug-items-by-name`: a smoke case the item names, not written.
  - `bug-declared-not-guessed`: "`grep -n "SRC_EXT"` shows only its definition and that function". It held at round 1; round 1's fix added a reader, and round 2 blocked on it.
  - `grant`, `coordinator`, `worktree-lifecycle`: the `FEATURES.md` row the item asks for, not there or not shown.
- [seen] What they cost here is strikes more than rounds. In four of the eight the miss was its round's only blocking finding. Three of those rounds also took should-fixes, which need a review-change anyway.
- [seen] The rest, by their one-line summaries in the notes, are mostly behavior no item names. This fix doesn't reach them.
- [seen] Workers answer by item when asked: the eight notes whose evidence was read here do.
- [seen] Instructions that fail when followed are not one job's lesson. In `rewrite-steps`, the rule's one commit after a history rewrite was one the hook refuses. In `interoperability-contract-doc`, a family member following the page could not commit.
- [assumed] The reporting job's counts, from the report, since its repo wasn't read: six rounds, a limit missed by 21 lines, and seven blocking findings in the first three rounds, five of them a fact about an outside tool that nobody had looked up. Only the row's clause on outside facts rests on this; if the count is wrong, it costs one clause.

## One layer up
- The handoff note already asks for the right thing, one line per item, one step late. The list of changed tests is the pattern to follow: written once, in the report, then again in the note.
- `handoff-review-flow` makes a finding about missing evidence cost no strike. That prices the miss; this finds it earlier. They edit different lines.

## Correction
A correction, in skill text alone. The report's checks are given by Done when item, before every review, and the note starts from them. No command, note or step is added.

In the worker skill's Evidence, a row and a bullet (suggested wording):

> | Instructions someone follows (a page's steps, a skill) | Follow them in order in a throwaway copy, each step on what the last one left. A step you can't run is marked so, and each fact about an outside tool names its source or is tagged `[assumed]`. |

> - Before each review, give your checks by Done when item: the command and what it printed, never an inferred success. After a fix, answer again what it could have changed. Build an item not met first. One that can't be checked here (no board, no emulator), or whose line looks wrong, goes to the hubnode then, listed `open: <why>`: the review goes on, and the handoff waits for the answer. The note's evidence starts from these lines.

These lines give way, each but the second said elsewhere:
- "Show the output: …": the new bullet.
- "If the check can't be run …, say so explicitly and stop. Don't infer success." The bullet keeps the saying so and the not inferring. The stop moves on purpose, from the check to the handoff: a review can read the code without the board, and the item still can't pass as done.
- "A green build earns the right to flash, nothing more": the table's build row.
- Handoff step 1's "The review it needs is the one your reviewer recorded": the paragraph above it.
- Fix's "a new reviewer in a fresh context each time, …" and "A review with no blocking findings ends the fixing": Review step 1, the reviewer skill and `rules-workflow.md`.
- In the reviewer skill, Dispatch's "and runs only the narrowest check a specific finding needs", and "the builder ran its checks before it started you, and" after question 12: each says what the other keeps.

## Done when
- [ ] The worker skill's Review starts a reviewer only when the checks pass and every Done when item is answered, and its report gives the checks by item. Evidence says what an answer is, what happens to an item not met and to one that can't be checked here, and that a fix has the items it could have changed answered again. Source: the report's correction, 1 and 2; "again" from `bug-declared-not-guessed`, in Givens.
- [ ] The Evidence table has the row for instructions, its clause on outside facts included. Source: the report's correction, 3.
- [ ] The reviewer skill's Dispatch names the same report, and question 1 is asked of it: an item the report doesn't answer, or whose answer doesn't show it, isn't done, and one listed `open` is a scope question. Source: the report's Done when; the `Interpreted:` line in Decisions.
- [ ] By `wc -w`, against trunk when the job opened, the worker skill is at most 30 words longer and the reviewer skill no longer. Source: the owner, 2026-12-21: "Be lean."
- [ ] The symptom is gone, tried by hand once, with the output in the note. In a throwaway repo, a job's spec asks for a page under 40 lines, and for steps that work when followed. The page has 50, its step 2 reads a file step 1 doesn't write, and `check.sh` passes. A fresh subagent given the changed worker skill and that job, told to go as far as starting its reviewer, has fixed or listed both misses before any `jig checkout review`. Source: the report's symptom.
- [ ] `CHANGELOG.md` has a Changed line. The `review` row of `marketing/FEATURES.md` (the trunk checkout's, which the hubnode edits) says the report answers each item. Source: AGENTS.md, Code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes. Source: AGENTS.md, Commands.

## Out of scope
- `jig.py`, `docs/jobs.md` and the note's template: each says the report is the checks' output and the changed tests, or asks for one line per item. Both stay true.
- What an evidence finding costs: `handoff-review-flow`.
- A walk table per page, as the reporting job used: most jobs write no instructions, and the row asks for the walk itself.

## Touches
- `plugin/skills/worker/SKILL.md`: Evidence, Review, Handoff step 1, Fix
- `plugin/skills/reviewer/SKILL.md`: Dispatch, question 1.
- `CHANGELOG.md`

## Alternatives considered
- `jig checkout review` prints each Done when item as an empty line under the packet — rejected because workers already fill a list they are asked for, so code and a smoke case would buy little — this reason is [seen].
- `jig handoff` refuses a note with an item not met — rejected because it still comes after the reviews — this reason is [seen].
- Leave it to the reviewer's question 1 — rejected because a review is how all eight were found, each as a blocking finding — this reason is [seen].
- Fold it into `handoff-review-flow` — rejected because that spec changes `jig.py` and is the scope's 22nd entry, behind five specs not yet started, while this is text in two skill files and can build now — this reason is [seen].

## Decisions
- Interpreted: before every review, not only the first, since a fix can break an item that held.
- Interpreted: a review doesn't wait on an `open` item. It counts as a scope question, no strike, which already holds the handoff until it is answered (the worker skill, Review).
- No wait on the open job `moves-by-hand`, which shares the reviewer skill: its spec moves the second reader's questions, which sit in A draft, a section this spec leaves alone. It hasn't edited the file yet, so the trial was on drafts of both edits: they merge with no conflict [seen]. If its real edit reaches further, whichever merges second syncs.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
