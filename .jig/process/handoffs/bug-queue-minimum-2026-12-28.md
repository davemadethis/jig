# Handoff: bug-queue-minimum

Commit: 0882e9b02fe428286ff4134de93b4e652351edd9
Date: 2026-12-28
Spec: .jig/project/specs/bug-queue-minimum.md
Id: 01MAREZ2YTDA649X54YTGHVJRZ
Deferred: .jig/process/deferred/bug-queue-minimum.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
A long command that took every core on an idle machine no longer stops the runs that arrive after it.
What its block of tokens holds past its minimum doesn't count against a run below its own minimum:
that run gets its tokens at once, over the budget until the block ends. Nothing else passes the budget.
A block is sized by the runs waiting for a slot or a token, and what is free of it is taken under the
same lock, so two commands are never told the same cores. The listing's time counts from the slot.

Interpreted: "a run waits behind it, for a token" is any other run with an open ask, an earlier one
included. Taking every free token would hold back an earlier run's sections until the block ends.

## Done-when evidence
All at 0882e9b0: `python3 .jig/jig.py queue -- bash tests/smoke.sh queue` exits 0 with every case PASS.
The five new cases, run alone against trunk's `jig.py`, each print FAIL.
- The symptom: `PASS  tokens: behind a block of every token, two more commands start while it runs, each told and holding its minimum` (told 1 and 1, listed 5, 1, 1).
- The whole minimum: `PASS  tokens: behind a block of every token, a second command starts at once with its whole minimum` (told 2, listed 2 beside 5).
- Sections behind a block: `PASS  tokens: behind that block a run of sections runs its minimum of them at once, and no more`.
- The cap elsewhere: the cases for two runs of sections pass, unchanged.
- A block's size: the cases "holds every free token" and "with a run waiting behind it, it holds only its minimum" pass, unchanged; `PASS  tokens: of two commands waiting for a first token behind a run of sections, the earlier is told its minimum`.
- The listing's time: `PASS  queue: a running run's time counts from its slot, not from when it joined the line`.
- The rule: `rules-workflow.md`, The queue, states the size, the pass over the budget and its limit; the sentence on the first token and the rest arriving is gone.
- The feature row: its text goes to the hubnode with this handoff (Left, below).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0.
- Test sections run: queue. Nothing else reads a token or a block.
- `tests/smoke.sh` § sec_queue, the slot a run holds: the comment that s1 "would wait until s2 ends" removed, no check changed ← spec, Touches
- `tests/smoke.sh` § sec_queue, a command that waited for its first token holds every free token: replaced by the whole minimum's case, told 2 rather than 5 ← spec, Touches and Done when (The whole minimum)

## Review
Round 1, review-work main...0882e9b0: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1.
The reviewer also ran 6,000 random sequences over the two functions that grant a token: the total never
passed the budget by more than one minimum for each other run, nor at all without a block past its minimum.

## Fold-in
- [x] docs/commands.md — no change because its `queue` lines say what the command, `--full` and `--token` do, which is the same; it gives no block size   (1 file)
- [x] docs/data.md — no change because it says nothing of the queue's slots or tokens   (1 file)
- [x] docs/hooks.md — no change because it says nothing of the queue's slots or tokens   (1 file)
- [x] docs/interoperability.md — no change because it says nothing of the queue's slots or tokens   (1 file)
- [x] docs/jobs.md — no change because it says nothing of the queue's slots or tokens   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of the queue's slots or tokens   (1 file)
- [x] docs/records.md — no change because it says nothing of the queue's slots or tokens   (1 file)
- [x] docs/workflows.md — no change because it doesn't describe the queue's tokens; the rule in `rules-workflow.md`, which does, is edited   (2 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `pool_state`, `next_token_to`, `take_token`, `cmd_queue`, and a new `free_below_minimum` beside them.
- `plugin/templates/jig/process/rules/rules-workflow.md`: The queue, one paragraph.
- `tests/smoke.sh`: `sec_queue` only.
- `CHANGELOG.md`: one line under Unreleased, a new Fixed heading.

## Test by hand
On an idle machine start `jig queue -- sleep 60` in one shell and `jig queue -- sleep 5` in another: the
second starts at once, and `jig queue` lists the first with every token and the second with its minimum.

## Left
- The hubnode writes the queue's row in `marketing/FEATURES.md`, which git ignores, after the merge.
