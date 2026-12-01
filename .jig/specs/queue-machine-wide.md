# queue-machine-wide: one queue per machine, a token per section, the earliest run fastest

Source: jig hubnode session / 2026-11-30 / the owner (owner), from a Claude chat draft of 2026-11-24 (staged as queue-machine-wide.md)

Source: The owner, 2026-11-24: "This served a purpose originally because jobs were filling up my mac's processing capability and slowing it down. However, not jobs are simply taking too long and too many are running in github, and most of those fail anyway." And, asked whether the queue's lock folder should move out of each clone: "what about jig config?"
Source: The owner, 2026-11-30, in jig's hubnode session, reviewing this spec: "I only introduced this because I had a bunch running at once and my machine started crawling slowly... the goal was just to cap what was running at once so the whole machine didn't slow down. Regardless of how many jobs or clones are running at once, I'm fine within racing right up to that cap because I want everything to be as fast as possible. But if I have a ton of jobs at once, I'd rather sequence them a bit so one finishes and gives me something else to do while the next one(s) start."
Source: The owner, 2026-11-30, proposing the shape: "width is how many repos can have a job running, say 3 or 4; each run gets the full machine minus the reserve, default to 1 core; on a wait, only a job from a different repo can join and it takes only half the cores, so there's some left for the job ahead of it to pick up again". Then, on the hubnode's answer (count runs, not repos; a token per section; a guaranteed minimum; returned tokens to the earliest run): "Youre right, drop 3, it fights my design. I like the token pool since it enables speeding up. So in this design any job is guaranteed a minimum and a job started by itself uses all but one core." And: "Thanks for the example, I get it now. I like it. Spec it."

Kept separate from .jig/specs/systems-map.md: the owner keeps the queue a spec of its own, the machine's and not a job's ("Batch 1: agreed, settled"), and runs the two at once on two machines (2026-11-30: "Start the queue-machine-wide experiment now. Let's start systems-map on my PC"). They share only `jig.py`, `tests/smoke.sh` and docs, in different functions and sections.

## Intent
Every jig run on a machine shares one queue: at most `width` runs at once, the rest waiting in arrival order. The runs share a pool of tokens, one per core (less a reserve, if the machine sets one), and each section takes a token while it runs. A run alone uses the whole pool, every run is guaranteed a minimum, and returned tokens go to the earliest run, so jobs finish in the order they started.

## Done when
- [ ] **First, the experiment: is a queue worth it?** Before any other box, the job runs the same three reruns of nine smoke sections, from three throwaway clones of trunk's tip, twice:
  - **(a) no queue:** all three start together, each at `JIG_SMOKE_JOBS` = every core, and the OS shares the machine;
  - **(b) a line:** the three run one after another, each with every core, as a first-come line would run them.

  For each, it records when the first and the last run finish. It also records how the Mac responds while they run: every 5 seconds, it times `git -C <jig> status` and `python3 -c pass`, and reports the worst and median times. The table goes to the owner, who decides:
  - **drop the queue**, if (a)'s last finish is about (b)'s and the Mac stays usable. Then this spec is rewritten to remove `jig queue`, before anything else is built;
  - **build the rest of this spec** otherwise.

  The same step times one rerun at 2, 4 and 10 tokens' worth of `JIG_SMOKE_JOBS`. If the queue stays, the default width is whichever of 3 or 4 those timings favour. All of it goes in the handoff note.
- [ ] **One queue per machine.** Its lock files live in `~/.local/state/jig/queue/` (`XDG_STATE_HOME` honored), outside `~/.config/jig/`, which smoke checks is unchanged. With runs from repo A holding every slot, `jig queue -- <cmd>` in repo B waits. `jig queue` with no command lists every run, holding or waiting, with its repo's path and its tokens (smoke).
- [ ] **The machine's settings** come from `~/.config/jig/queue.json`, `{"reserve": R, "width": W}`, both optional:
  - the **budget** is the cores but the reserve, at least 1 (default reserve 0: every core);
  - the **width** is the most runs at once (default 3, from the experiment);
  - the **minimum** each run is guaranteed is the budget ÷ width, rounded down, at least 1.

  `jig queue` with no command prints all three (smoke).
- [ ] **The line.** A run takes a free slot at once, whatever the tokens. With every slot held, runs wait and take slots strictly in arrival order. A later run never starts before an earlier one that is still waiting (smoke).
- [ ] **Tokens.** Inside a run, `jig queue` exports `JIG_QUEUE_RUN`. `jig queue --token -- <cmd>` run under it takes one token, runs `<cmd>`, and returns the token when `<cmd>` ends, however it ends. Running sections are never paused or killed. Each returned or free token goes:
  1. first to the earliest run holding fewer than its minimum that is waiting for a token;
  2. otherwise to the earliest run waiting for one.

  A run holds a token only while one of its sections runs (smoke, with a small budget and sleeping sections):
  - a run alone runs `budget` sections at once;
  - a second run's first section starts when one of the first run's sections ends, before the first run finishes;
  - each run reaches its minimum and keeps it;
  - once every run has its minimum, tokens go back to the first run;
  - when the first run ends, its tokens go to the next earliest.
- [ ] **Smoke takes tokens.** Under `jig queue`, smoke's runner starts each section through `jig queue --token`, so a complete run alone uses the whole budget and shrinks as other runs arrive. Outside `jig queue`, it runs as today, `JIG_SMOKE_JOBS` wide.
- [ ] **Commands that don't take tokens.** Some runs' commands never ask for a token: `check.sh`, `cargo`, `npm test`, `pytest -n`. Such a run takes its tokens once, when its command starts, and holds them until the end:
  - with no run waiting behind it, it takes every free token;
  - with a run waiting, it takes only its minimum.

  `JIG_QUEUE_WIDTH` tells the command how many it holds. The `check.sh` template and `rules-tests` guidance pass it to a repo's parallel tests (`cargo -j`, `--maxWorkers`, `pytest -n`), since a command that ignores it still uses every core. Smoke covers the export and both cases.
- [ ] **The complete check is a run like any other.** `jig queue --full` keeps its flag for the record and for what `check-records` builds on it, and takes no lock of its own. Two complete checks in different repos queue like any two runs.
- [ ] **The GitHub overflow is gone:**
  - `queue.overflow` and the route it prints (exit 3);
  - `jig checked --ci`;
  - `CHECK_BRANCH` and `CHECK_WORKFLOW`;
  - the `jig-check.yml` template, and jig's own `.github/workflows/jig-check.yml`;
  - every rule and skill line about them: `rules-workflow.md` (The queue), `rules-staging.md`, and the checker, hubnode and decision-cards skills.

  `grep -rn "overflow\|jig-check" plugin/ .github/` finds only the update step that removes them.
- [ ] **The repo's queue keys retire.** `queue.width`, `queue.slots`, `queue.max_load` and `queue.overflow` in `.jig/process/config.json` are no longer read. `jig queue` prints a note naming each one still set, as jig does for the unread `workflow` key. `jig update --apply` removes them, and the `jig-check.yml` copy beside them, listed under Removed (smoke).
- [ ] **A Windows lock.** The lock helper uses `msvcrt.locking` where `fcntl` is missing. Behaviour is the same: a held lock frees when its holder dies. No Windows machine runs it here, so the reviewer reads that path [assumed]. Smoke runs the `fcntl` path.
- [ ] **Smoke's own queue cases** use a throwaway state folder, so a smoke run started through `jig queue` never waits on the slot or the tokens it holds.
- [ ] `AGENTS.md`'s Commands drop "~2 min" (recorded complete checks took 565 to 1089 seconds) and "the machine's one slot", and say smoke takes the machine's tokens. The hubnode skill's "check runs one at a time on this machine" goes.
- [ ] `marketing/FEATURES.md` has a row for the machine-wide queue and its tokens, before the code: what, where it came from, why, and what it is not.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the queue's smoke sections pass while building. The complete suite runs at this job's own gate.

## Out of scope
- Which checks a gate or release runs, and `jig checked`'s record: the staged `check-records`.
- A run's own command choosing its parallelism beyond `JIG_QUEUE_WIDTH`: jig holds slots and tokens, and never chooses what runs.
- One job per repo: the owner dropped it ("drop 3, it fights my design").

## Touches
- `plugin/templates/jig/jig.py`: `queue_dir`, `queue_slots`, `queue_problems`, `try_lock`, `queue_state`, `over_load`, `overflow_route`, `cmd_queue`, `cmd_checked` (`--ci`), the update step, and the workflow-copy list
- `plugin/templates/jig/process/rules/rules-workflow.md` (The queue), `rules-staging.md`
- `plugin/templates/jig/process/scripts/check.sh` (`JIG_QUEUE_WIDTH`)
- `plugin/templates/github/jig-check.yml` (removed), `.github/workflows/jig-check.yml` (removed)
- `plugin/skills/hubnode`, `checker`, `decision-cards`, `worker` (`SKILL.md`)
- `tests/smoke.sh`: the runner, and the queue and checked sections
- `docs/commands.md`, `AGENTS.md`, `.jig/config.json`, `marketing/FEATURES.md`
- `tests/queue-experiment.sh`: the experiment behind the ruling, which gave both machines' tables; it stays as a rerunnable experiment that nothing runs automatically

## Alternatives considered
- No queue at all: not rejected yet; the experiment decides. The OS shares every core among every run at once, so the total time is about the same, but every run finishes late, together, and the first result arrives later. Whether contention also slows the total, or makes the Mac crawl, is unmeasured. [assumed: the 2026-11-29 overnight run took 33734s at a load of 19 to 21, but the machine may have slept]
- A fixed share per run, with the same strict line: simpler, and rejected by the owner because a run that starts alone never widens: "I like the token pool since it enables speeding up." [seen]
- At most one job per repo, with joiners taking half the cores: rejected by the owner. Two jobs in one repo would never overlap, which is the case that queued all day this week, and halving starves the later runs (½, ¼, ⅛). [seen]
- A flat slot count with every run using every core (the 2026-11-24 draft): rejected, because 3 slots of 10 cores each ask for 30 cores on a 10-core Mac. [seen: smoke's `JIG_SMOKE_JOBS` defaults to the core count]
- `max_load`: rejected, because it reacts after the machine is already busy, and a browser or a build spikes it. [seen: jig.py's comment on `over_load`]
- The lock files in `~/.config/jig/queue/`: rejected, because smoke hashes that folder before and after a run. [seen]

## Decisions
- The owner, 2026-11-30, on the experiment's tables: "Yes, build the token pool at width = 3". Seen, three reruns of nine sections, `ab93556`:
  - Mac, 10 cores: no queue finished first/last at 418s/419s; a line at 157s/470s. One run took 543s, 334s and 159s at 2, 4 and 10 jobs.
  - PC under WSL, 16 cores (with a native-Windows smoke suite running alongside): no queue 232s/236s; a line 132s/387s. One run took 439s, 241s and 116s at 2, 4 and 16 jobs.
  - Read: a line gives the first result 1.75 to 2.7 times sooner, and no queue finishes the batch 11 to 39% sooner, because a small rerun can't use every core. The token pool hands those idle cores to the next run. Three runs at once kept `git status` under 0.25s on both machines.
- The owner, 2026-11-30, on the hubnode's five picks ("I like your 5 takes"):
  - cores and width set per machine, with `JIG_QUEUE_WIDTH` for commands;
  - the complete check rare under `check-records`, later made a run like any other by the token design;
  - drop the GitHub overflow;
  - measure before choosing the default width;
  - add a Windows lock.
- The owner, 2026-11-30: the token pool over a fixed share, and at most `width` runs, counted by run, not by repo.
- The owner, 2026-11-30, asking "Is this really gonna finish work faster than ditching the whole thing and letting the OS sort it out?", then: "Build the test into the spec please." The experiment comes first, and the owner rules on its table.
- The owner, 2026-11-30, on the reserve: "no reserve by default, all 10 cores available. I think sequencing solves the problem well enough (not slowing my computer). Let's see if we can get away with it." A machine that needs headroom sets `reserve`.
- The owner, 2026-11-30, on commands that don't take tokens: "What if it takes it's minimum only when there's a job behind it in the queue, otherwise it takes all it can at that time?" The cost is accepted: a run arriving while such a command holds every token waits for it to end, which is short for these commands. [seen: the other repos' `check.sh` run cargo, npm, node, shopify and Python checks]
- The owner, 2026-11-30: this stays a spec of its own ("Batch 1: agreed, settled"), independent of the order of the other specs.
- Superseded: the 2026-11-24 items "set `queue.slots: 3`" and "overflow only when another complete check holds the full lock", both agreed then. The repo keys and the overflow are retired here, on the owner's 2026-11-30 picks.
- Interpreted: dropping the overflow also removes `jig checked --ci` and both `jig-check.yml` copies, since nothing else uses them.
- Seen 2026-11-30: the records-and-ledgers worker edited `tests/smoke.sh` while one of its own reruns was reading it, and that run was void. The queue doesn't solve that: the staged `worker-chain` has smoke run from its own copy.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
