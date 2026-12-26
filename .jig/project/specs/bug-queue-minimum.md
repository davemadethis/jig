---
id: 01MAREZ2YTDA649X54YTGHVJRZ
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-queue-minimum.md
source: /jig:fix, 2026-12-25, from one report by a repo on jig
joined-from: 01MARJ6XB9CX3VE2W5F9QRWWMC
---
# bug-queue-minimum: a block never holds back a run below its minimum

Source: a repo on jig, 2026-12-25: "The queue promises every run a minimum of cores, and a long run that starts on an idle line keeps them all"
Rests on: none

## Why
1. Why does a run listed as running hold 0 tokens? A command starts only on its first token, and an earlier run holds every one.
2. Why does none come back? A command that never asks for tokens holds a block until it ends, sized when nothing waited behind it.
3. Why was that accepted? The queue's spec took such commands to be short. They aren't any more.

## Givens
`jig.py` and `rules-workflow.md` are the ones in `plugin/templates/jig/`, at 237162b7.
- [seen] A run with 0 tokens is held back: `cmd_queue` waits in `take_token` before it starts the command (`jig.py:3088`). It keeps its slot, is listed under `running`, and prints nothing. At 10 tokens and width 3, a `sleep 24` held 10, the next two started only when it ended (+26 s), and a fourth waited behind their idle slots. One long block makes the width 1.
- [seen] A run made of sections is held back too, which the report had not found: behind a block of every token, its first section started when the block ended (+28 s), where the change below starts it at +4 s.
- [seen] Then the commands are told too much. The sizing counts runs waiting for a slot, not those in a slot waiting for a token (`jig.py:2945`), so the three that followed were told 10, 7 and 4: 21 cores of 10.
- [seen] "Short" is not true. One repo's complete check has a recorded median of 872 s over 53 runs in November and 1,590 s over 46 in December, the longest 3,242 s (as `jig checked` has them, any wait for a slot perhaps included). It is a single-process `pytest`, so it holds up to 10 tokens and uses about one core. Of 22 repos' `check.sh` on this machine, one passes `JIG_QUEUE_WIDTH` to its tests.
- [seen] The report's 47-minute section is not shown to be this fault. `tests/smoke.sh` takes one token per unit, so a one-section run never holds more than 1. And the listing's `for Ns` counts from when a run joined the line (`jig.py:3055`): one listed at 2,428 s had waited 29 minutes of that for its slot.
- [seen] The queue's experiment (2026-11-30, 10 cores): one suite alone took 334 s at 4 jobs and 159 s at 10. Three at once, 30 jobs, left `git status` at 0.060 s, 0.146 s at worst, against 0.039 s at worst when idle.

## One layer up
`next_token_to` already puts a run below its minimum first, but only for a free token. A section's token comes back in minutes, so a run behind sections reaches its minimum. A block's comes back only when its command ends, and it can't shrink: the command read `JIG_QUEUE_WIDTH` when it started.

## Correction
What a block holds past its minimum no longer counts against a run below its own: that run gets its tokens at once, over the budget until the block ends. The excess is at most one minimum for each other run: 16 tokens on 10 cores at width 3. Nothing else passes the budget. Behind sections a run still waits for one to end, and a run alone still takes every core.

A block's size, read when its first token is granted: its minimum when a run waits behind it, for a slot or for a token; otherwise every free token, and never less than its minimum. With 4 of 10 free it is 4; with 2 free it is 3.

## Intent
A long command that took every core on an idle machine no longer stops the runs that arrive after it: each starts at once, at the queue's minimum.

## Done when
- [ ] **The symptom.** At a budget of 5 and width 3, three commands that never ask for a token: the first holds 5, the other two start while it runs, each is told `JIG_QUEUE_WIDTH` 1, and `jig queue` lists 5, 1 and 1, not 5, 0 and 0 (smoke). Source: the report
- [ ] **The whole minimum.** At width 2, a second command behind a block of 5 starts at once, told 2 and listed with 2 (smoke). Source: Correction
- [ ] **Sections behind a block.** In that state a run of sections starts two of them before the block ends (smoke). Source: Givens
- [ ] **The cap elsewhere.** The smoke cases for two runs of sections pass unchanged: the second waits for the first's sections to end. Source: the owner's goal, under Open questions
- [ ] **A block's size.** A command alone is told every token, and one with a run waiting for a slot its minimum: those two smoke cases pass unchanged. Of two commands waiting for a first token behind a run of sections, the earlier is told its minimum (smoke). Source: Correction
- [ ] **The listing's time** for a running run counts from its slot: the slot's stamp has a `since` no earlier than the end of the run it waited for (smoke). Source: Givens, the 47 minutes
- [ ] **The rule.** `rules-workflow.md` (The queue) says a block's size as Correction does, and that a run below its minimum passes the budget behind a block, and by how much. "It starts on the first, the rest arriving as the pool hands them over" goes to make room. Source: Correction
- [ ] **The feature row.** The worker sends the hubnode the new text of the queue's row in `marketing/FEATURES.md`, which git ignores and no branch carries. Source: `AGENTS.md`, Code
- [ ] `python3 .jig/jig.py queue -- bash tests/smoke.sh queue` and `check` pass.

## Open questions
Answered. The owner, 2026-12-26: "queue: go over the cap briefly, only behind a run that took every core". Option 1, which this spec builds.

**What gives when a run arrives behind a block that holds everything?** The owner's to settle: three things they said on 2026-11-30 can't all hold then.
- The cap, their stated goal: "the goal was just to cap what was running at once so the whole machine didn't slow down. Regardless of how many jobs or clones are running at once, I'm fine within racing right up to that cap because I want everything to be as fast as possible."
- The guarantee: "any job is guaranteed a minimum and a job started by itself uses all but one core."
- The lone run, of these commands: "What if it takes it's minimum only when there's a job behind it in the queue, otherwise it takes all it can at that time?" The spec, not the owner, recorded the cost as accepted: a later run waits for the block to end, "which is short for these commands".

The options:
1. **Bend the cap, only behind a block (recommended, and built here).** Up to 16 tokens on 10 cores until the block ends, and the long run slows while it shares. The experiment's 0.146 s shows that this Mac still answered `git status` quickly with 30 smoke jobs and little else running. It doesn't show a Mac already busy outside the queue (its load average was 36 to 46 on 2026-12-25), or heavier commands than smoke.
2. **Leave room** (the report's proposal): a block leaves a minimum for each empty slot, so the tokens never pass the cap. A command alone on an idle machine gets 4 cores of 10, always. Correction changes, and in Done when: the first run's count in the first two lines, "told every token" in A block's size, and The rule and The feature row, which say the new size and no excess.
3. **Drop the guarantee:** a run behind a block waits for it to end, in a slot it isn't using, most of an hour at worst. The first three Done when lines go. The rule and The feature row can't stay as written: they say the wait instead. The rest stay.

Why 1 still, against the cap's words: option 2 keeps the number but takes back what the owner said of exactly these commands, on every lone run, and "as fast as possible" with it. Option 1 passes the number only during an overlap, and only by what a block that passes its width on really uses. A command that ignores its width uses the same cores under both. If the Mac slowing at all is what matters most, option 2 is the one to pick.

## Out of scope
- Making a repo's `check.sh` pass `JIG_QUEUE_WIDTH` on, or wrap a serial suite in `jig queue --token` so it holds the one core it uses: each repo's own edit, and the rule already says both.
- The width, and work on the machine that never goes through the queue: the owner's settings, and nothing the queue sees.

## Touches
- `plugin/templates/jig/jig.py`: `pool_state`, `next_token_to`, `take_token`, `cmd_queue`. Nothing else grants a token or sizes a block (`grep -n "take_token\|next_token_to\|block-" plugin/templates/jig/jig.py`).
- `plugin/templates/jig/process/rules/rules-workflow.md` (The queue)
- `tests/smoke.sh`, `sec_queue`: the case where a command waits behind a block for its first token becomes The whole minimum's, and the comment that a run "would wait until s2 ends" goes
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- Take tokens back from a running block: rejected because the command has already started that many workers. This reason is [seen].
- Pass the budget behind sections too, one rule for every run: rejected because it bends the owner's cap where tokens come back anyway. This reason is [seen].
- Have a long `check.sh` ask for tokens itself: rejected because `cargo` and `pytest -n` can't ask per test, and every repo would have to change before any run was safe behind another. This reason is [seen].

## Decisions
- `Interpreted:` The listing's time is fixed here because it is what made a run that had mostly waited look like one that ran for 47 minutes.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
