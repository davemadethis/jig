# Handoff: queue-machine-wide

Commit: 2b00e26b51f7d45ceb1999f8fed8aa91c00ac00d
Date: 2026-12-01
Spec: .jig/specs/queue-machine-wide.md
Source: jig hubnode session / 2026-11-30 / the owner (owner), from a Claude chat draft of 2026-11-24 (staged as queue-machine-wide.md)
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
One queue per machine, a token per section, the earliest run fastest; the spec whole.
- The queue's state is in `~/.local/state/jig/queue/` (`XDG_STATE_HOME` honored), its settings in `~/.config/jig/queue.json` (`reserve`, `width`; defaults 0 and 3). `jig queue` with no command prints the budget, width and minimum, and every run, holding or waiting, with its repo and tokens.
- The line: only the earliest waiter looks for a slot, so runs start strictly in arrival order.
- Tokens: `jig queue --token -- <cmd>` inside a run (`JIG_QUEUE_RUN`) holds one token per section. Every pool change is made under one pool lock; a free token goes to the earliest run below its minimum, else the earliest asking.
- A command that takes none holds a block, `JIG_QUEUE_WIDTH` of them, sized when its first token is granted: every free token with no run waiting behind it, else its minimum. It starts on the first token and the rest arrive in the background (the reviewer judged this within the spec); a run's first `--token` gives its block back.
- Smoke's runner starts each unit through `--token` under a run; units get their own `XDG_STATE_HOME`.
- One lock helper, `lock_file()`: fcntl, or msvcrt locking a byte at 1<<30 so the stamp stays readable. Every removal goes through `remove_file()`, closed first, tolerant of Windows' refusal; a block file is emptied before its removal.
- `--full` marks a run and takes no lock. Gone: the GitHub overflow, `jig checked --ci`, both `jig-check.yml` copies, and their rule and skill lines. The repo's `queue` keys are named by `jig queue`, refused when a commit adds them, and removed by `jig update --apply` with the workflow copy, under Removed.
- `tests/queue-experiment.sh` (`ab93556`): the experiment behind the ruling, which gave both machines' tables. It stays as a rerunnable experiment that nothing runs automatically.

## Done-when evidence
- Experiment: `python3 .jig/jig.py queue -- bash tests/queue-experiment.sh` on the Mac, exit 0; the PC ran the same script under WSL. Nine sections: glossary glossary_form update sweep rig rules check_levels consolidate boundary. Times in seconds from each phase's start; git status and `python3 -c pass` sampled every 5s, median/worst.

  Mac, 10 cores, trunk 5df7fba:

  | phase | first done | last done | passed | git status | python3 -c pass |
  |---|---|---|---|---|---|
  | idle | - | - | - | 0.036/0.039 | 0.028/0.034 |
  | (a) together | 418 | 419 | 3/3 | 0.060/0.146 | 0.065/0.111 |
  | (b) a line | 157 | 470 | 3/3 | 0.025/0.050 | 0.033/0.062 |
  | one run, 2 jobs | 543 | 543 | 1/1 | 0.017/0.023 | 0.025/0.029 |
  | one run, 4 jobs | 334 | 334 | 1/1 | 0.018/0.045 | 0.026/0.033 |
  | one run, 10 jobs | 159 | 159 | 1/1 | 0.024/0.031 | 0.033/0.046 |

  PC under WSL, 16 cores, a native-Windows smoke suite running alongside (from the hubnode's record in the spec's Decisions):

  | phase | first done | last done |
  |---|---|---|
  | (a) together | 232 | 236 |
  | (b) a line | 132 | 387 |
  | one run, 2 / 4 / 16 jobs | 439 / 241 / 116 | |

  Three runs at once kept `git status` under 0.25s on both. The owner ruled: "Yes, build the token pool at width = 3".
- One queue per machine, settings, the line, tokens (all five cases), commands that take none (both cases, the export, the block sized at its first grant), `--full` with no lock, the retired keys named and a commit adding them refused, a block file of 0 counting as none: `python3 .jig/jig.py queue -- bash tests/smoke.sh queue` → 32 PASS, 0 FAIL, rc 0 (at b8b74c7).
- Smoke takes tokens: nested in the installed queue's slot, `python3 plugin/templates/jig/jig.py queue -- bash tests/smoke.sh inbox claims repos feedback role_line ideas_fold` listed `tokens 6` with 6 tok locks held, then 100 PASS, 0 FAIL (at 3d131ad).
- The overflow gone, the repo keys retired: `python3 .jig/jig.py queue -- bash tests/smoke.sh check_levels folders update` → no FAIL, rc 0: "checked: --ci is no option, and records nothing", "update: the overflow workflow's copy and the queue keys are removed, each listed under Removed". `grep -rn "overflow\|jig-check" plugin/ .github/` finds the update step's RETIRED_QUEUE_KEYS and OVERFLOW_WORKFLOW, and an unrelated "overflow" in skills/update/SKILL.md:145 (CONTRIBUTING.md text past a page).
- A Windows lock: `lock_file()` and `remove_file()`, read by the reviewer; untested here [assumed]. windows-native's native smoke is the first run of that path.
- Smoke's own queue cases use the unit's `$T/state`.
- AGENTS.md's Commands drop "~2 min" and "the machine's one slot"; the hubnode skill's "check runs one at a time on this machine" is gone.
- `python3 .jig/jig.py queue -- .jig/scripts/check.sh` → rc 0 (at b8b74c7, and at 2b00e26). The complete suite ran at the gate of 54151e0: 2559 of 2560, the one case fixed as Review says.

## Review
- review-work at 3d131ad: 2 blocking, 1 should-fix, all fixed at 3d5f153. A no-token run's block is now sized under the lock that grants its first token (smoke case added). Lock files are closed before removal, through `remove_file()`. `tests/queue-experiment.sh` is in the spec's Touches.
- review-change at 3d5f153: 1 should-fix, fixed at b8b74c7. `--token` writes 0 to the block file before removing it (smoke case added), and remove_file's docstring is corrected.
- review-change at b8b74c7: 1 optional, deferred to `.jig/ledgers/deferred.md`. The smoke case checks pool_state's half; `--token` writing the 0 shows only where a delete fails, i.e. on Windows.
- The gate's complete check of 54151e0 failed 1 case of 2560: `moves` (tests/smoke.sh:11056), "one live read of another repo's trunk: trunk_show, defined once…", which refuses any `def live` in jig.py; 3d131ad's lock-file helper was `live()`. Fixed at 2b00e26: renamed `live_locks()` with its 5 callers, the moves test untouched. `python3 .jig/jig.py queue -- .jig/scripts/check.sh` → rc 0; `python3 .jig/jig.py queue -- bash tests/smoke.sh queue moves` → 80 PASS, 0 FAIL, rc 0, that case included. review-change at 2b00e26: no findings.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: the queue line names the machine-wide queue, `--token` and the settings file   (5 files)
- [x] docs/hooks.md — no change because it names neither the queue, its settings, the overflow nor `checked --ci`   (1 file)
- [x] docs/jobs.md — no change because it names neither the queue, its settings, the overflow nor `checked --ci`   (1 file)
- [x] docs/metarepos.md — no change because it names neither the queue, its settings, the overflow nor `checked --ci`   (1 file)
- [x] docs/records.md — no change because it names neither the queue, its settings, the overflow nor `checked --ci`   (1 file)
- [x] docs/workflows.md — no change because it names neither the queue, its settings, the overflow nor `checked --ci`   (3 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: the queue, `checked`, the update step, the commit hook's config check.
- `plugin/templates/jig/process/rules/rules-workflow.md` (The queue, Fixed, the push line, `checked --ci`), `rules-staging.md` (the overflow exception).
- `plugin/templates/jig/process/scripts/check.sh`: `$jobs` from `JIG_QUEUE_WIDTH` in its examples.
- `plugin/templates/github/jig-check.yml` and `.github/workflows/jig-check.yml`: removed.
- `plugin/skills/checker`, `hubnode`, `decision-cards`: the overflow lines out.
- `tests/smoke.sh`: the runner's `--token` line and unit state, the queue section rewritten, the `checked --ci` and workflow-copy cases replaced. `tests/queue-experiment.sh`: new.
- `docs/commands.md`, `AGENTS.md`: the queue's lines. `.jig/specs/queue-machine-wide.md`: Touches gained the experiment script.

## Test by hand
- `python3 .jig/jig.py queue` after `/jig:update`: the budget, width 3 and minimum, then the runs.
- Start two smoke runs from two worktrees through `jig queue`: the first takes every core, the second starts as the first's sections end, and the first finishes first.

## Left
- This repo's own `queue` keys in `.jig/config.json` stay for `/jig:update`: the installed jig reads them until then, and removing them now would give it ten one-core slots. Update removes them and lists them under Removed.
- `marketing/FEATURES.md` row: gitignored, the hubnode's; the draft went to the hubnode.
- The Windows path (`lock_file`'s msvcrt branch, `remove_file`, the emptied block) is unrun here; windows-native's native smoke runs it.
