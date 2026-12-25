---
id: 01MANGJAXKD26V2174ES9DC9A6
target: jig
kind: spec
change: new
destination: .jig/project/specs/queue-slot-env.md
source: the owner / 2026-12-21
---
# queue-slot-env: `jig queue` exports the slot it holds as `JIG_QUEUE_SLOT`, so a repo's own check script can derive a per-slot cache

Source:
- The owner, 2026-12-21: approved adopting the useful part of a multi-model wave design in which each parallel check or build reuses a cache tied to the slot it runs in, kept language-agnostic so each repo derives its own cache directory.

## Intent

`jig queue` runs a command only once it holds one of the machine's numbered slots. It tells the command how many cores it may use (`JIG_QUEUE_WIDTH`) and which run it is (`JIG_QUEUE_RUN`), but not which slot it holds. Export the slot's number too, as `JIG_QUEUE_SLOT`, so a repo's `.jig/process/scripts/check.sh` (or a section of `.jig/process/process.md`) can derive a build-cache directory that is stable per slot, reused by whichever run next holds that slot, and never shared by two runs at once.

## Givens

- `[seen]` `jig queue` takes a slot by locking the first free `slot-<i>.lock` for `i` in `range(width)` under `~/.local/state/jig/queue/` (`plugin/templates/jig/jig.py:3139–3142`), and `pool_state` lists the held slots (`:2968`). Slot numbers therefore start at 0 and end at `width - 1`.
- `[seen]` It starts the command with `JIG_QUEUE_RUN` and `JIG_QUEUE_WIDTH` added to its environment (`jig.py:3169`). A `jig queue --token` section started inside that run inherits the run's environment.
- `[seen]` The queue is the machine's, not a repo's: every run from every repo and worktree shares one line (`rules-workflow.md`, The queue). So a slot number alone does not name a repo.
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row for each feature before the code lands, and defines `check.sh` and `tests/smoke.sh` as `jig`'s quick and complete checks.

## Decisions

- `Interpreted:` Export `JIG_QUEUE_SLOT` as the decimal slot index, `0` to `width - 1`, the number in the `slot-<i>.lock` name the run holds. It is set in the same `dict(os.environ, …)` as the other two variables, so every section a run starts under `--token` sees it.
- `Interpreted:` A slot is exclusive while held, so two runs that overlap never share a number. The same number is reused by later runs, which is what makes a per-slot cache worth having.
- `Interpreted:` The number is machine-wide, so the contract tells a repo to include its own identity in any directory it derives (for example a short hash of its shared git dir, `git rev-parse --path-format=absolute --git-common-dir`, the same in every worktree, next to the slot number). `jig` derives no directory and knows no build tool.
- `Interpreted:` Trunk's own checks keep their own cache. A repo's script chooses what to do when `JIG_QUEUE_SLOT` is unset, which is always the case outside `jig queue`. The variable is advice for scripts that want it, never a requirement.
- `Interpreted:` Nothing here changes how many runs may hold slots, the order they arrive in, or the tokens they take.

## Done when

- [ ] A command started by `jig queue -- <command…>` finds `JIG_QUEUE_SLOT` in its environment, equal to the index of the `slot-<i>.lock` its run holds (smoke: a width-2 queue with two overlapping runs prints two different numbers, both in `0..1`).
- [ ] A command run inside `jig queue --token -- <command…>` within that run sees the same value (smoke).
- [ ] The number is unset outside `jig queue` (smoke).
- [ ] `rules-workflow.md` (The queue) lists the three variables the queue sets, says the slot number is machine-wide and names what a script should add to make a cache directory its repo's own, and ends no longer than it began (that ruleset is already over `RULES_CAP`, which the trim work addresses).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `queue` smoke section pass while building.

## Out of scope

- Choosing, creating or cleaning any cache directory, or naming any build tool's variables: each repo's own `check.sh` and `process.md` do that.
- Assigning a slot to a job rather than to a run, which is the wave plan's job (`wave-plan.md`) and only reads this variable's meaning.
- Changing the machine's queue settings.

## Touches

- `plugin/templates/jig/jig.py` (`cmd_queue`, where the environment is built)
- `plugin/templates/jig/process/rules/rules-workflow.md` (The queue)
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`queue`)

## Alternatives considered

- `Interpreted:` **Have `jig` create the per-slot directory and export a path.** Rejected: `jig` is language-agnostic, and a directory's contents and lifetime belong to the repo's own build.
- `Interpreted:` **Number slots from 1, as the design this came from does.** Rejected: the lock files are already numbered from 0, and a second numbering would leave one to translate.
- `Interpreted:` **Assign a slot per job at `jig open`.** Rejected: slots belong to runs, not jobs, and a job holds none while it is idle.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
