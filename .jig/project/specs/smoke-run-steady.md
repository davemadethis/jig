---
id: 01MAHJBZM7ZTY6JG3FFGDPNCCX
kind: spec
target: this
change: new
destination: .jig/project/specs/smoke-run-steady.md
source: the 2026-12-23 /jig:fix round, group D (a repo on jig's report of 2026-12-22)
joined-from: 01MAHHGT0NAVVW45S3XRR25292
---
# smoke-run-steady: a smoke run's result depends only on the files it started with

Source: a repo on jig, 2026-12-22: "Editing tests/smoke.sh during a run breaks the run"
Source: a repo on jig, 2026-12-22: "`grant: an --until grant is live until its time` fails on a busy machine"
Source: a repo on jig, 2026-12-22: "The isolation case fails when another session touches the machine's jig config"

## Why
1. Why did a run fail cases that passed on a rerun with no change? Each unit starts as `bash "$0" --unit` and reads the checkout's files when its slot comes, so an edit made mid-run reaches the later units.
2. Why did the grant case fail once under a busy queue? It needs three commands to finish inside a fixed ten seconds of wall time.
3. Why did the isolation case fail? It compares the owner's real config folder before and after the run, and another session wrote there meanwhile.
Root: three cases read state outside what the run started with: the live checkout, the wall clock against a fixed margin, and the machine's real config.

## Givens
- [seen] `tests/smoke.sh:13575` starts each unit with `xargs … bash "$0" --unit "$RUN" {}`. The units read the checkout through `$P` (`$ROOT/plugin/templates`, 164 uses), `$TESTS`, `$SMOKE_ROOT` (`smoke_run.sh`), `$FX`, `$ROOT/docs`, `$ROOT/plugin/skills` and `$JR/scripts/roles_svg.py`.
- [seen] Reproduced with a two-unit script and `xargs -P 1`: an edit made while unit 1 ran reached unit 2 ("unit 1: version A", "unit 2: version B").
- [seen] An in-place edit (the file rewritten through its open handle) above the line a running bash script has reached garbles the running script itself: "line 3: erted: command not found". The smoke driver is that running script while it waits on its units, and its tail holds the results loop and the isolation case. An edit that replaces the file (`sed -i`) left the running script alone.
- [seen] `tests/smoke.sh:361` reads the checkout's git index (`git -C "$P/.." ls-files -s -- '*.sh'`) to check the hook scripts' executable bit. It's the one case that needs the checkout itself, not a copy of its files.
- [seen] The files a run reads, `plugin/`, `tests/`, `docs/` and `scripts/` (106 tracked files, ~8 MB for the whole tracked tree), copy in well under a second.
- [seen] The grant case (`tests/smoke.sh:4035-4041`) sets `soon` to now + 10 s, truncated to the second. It runs `jig grant --until "$soon"`, `gfield` and `jig grant --status`, and asserts the grant is live. `jig grant --until` refuses a time no longer to come (`jig.py:23454`), and `grant_state` ends a grant once the clock passes its time (`jig.py:23319`). So the case needs all three process starts inside the margin.
- [seen] The case then sleeps until `soon` + 1 s (`tests/smoke.sh:4039`), so a longer margin adds that much wall time to every run.
- [seen] trim's deferred file holds the one failure: "failed once under a busy queue and passed on a rerun with no change".
- [assumed] That the margin, not something else, ran out in that run. The run's output shows only the failure. The correction doesn't depend on which step was slow.
- [seen] A grant's record is trunk's `.jig/project/grant.json`, which `gfield` reads at HEAD and `grant_state` reads for its time (`bound.until`).
- [seen] The isolation case (`tests/smoke.sh:13597-13600`) compares `cfg_state "$HOME/.config/jig"` before and after the whole run.
- [seen] jig writes no `.bak-` file (no such name in `jig.py` or `plugin/scripts/`). The real folder holds four `repos.json.bak-…` files made by sessions by hand, so the writer in the reported failure was outside the run.
- [seen] `repos_file()` resolves `JIG_CONFIG`, else `XDG_CONFIG_HOME`, else the home folder's `.config` (`jig.py:12157-12158`). The queue's settings and state resolve the same way (`jig.py:2506`, `2537`).
- [seen] With `HOME` and `USERPROFILE` pointed at a throwaway folder and `JIG_CONFIG` and `XDG_CONFIG_HOME` unset, `jig repos add` wrote `<that folder>/.config/jig/repos.json`, and the real `repos.json` was unchanged.
- [seen] A copy of `plugin/`, `tests/`, `docs/` and `scripts/` whose `--unit` branch also exports `HOME="$T/home" USERPROFILE="$T/home"` ran `privacy grant queue` through `jig queue`: rc 0, 132 PASS, 0 FAIL. The privacy cases that set `HOME` themselves (`tests/smoke.sh:12368`, `12529-12542`) still pass. `GIT_CONFIG_GLOBAL` already keeps git off the home folder.

## One layer up
- A gate's complete check runs in a scratch checkout nobody edits, so it never meets the first fault. A worker's run in its own worktree does, and the run already has a folder of its own (`$RUN`) for its outputs.
- Every other case reads the run's own folders: `--unit` points `JIG_CONFIG`, `XDG_CONFIG_HOME` and `XDG_STATE_HOME` at the unit's folder before any jig command. The isolation case alone reads outside, and the home folder is the one default left pointing at the machine.
- Other timed cases set a time, then wait for it. Only this one also needs the time still ahead after a fixed margin of process starts.

## Correction
- **The run reads only what it started with.** Before any unit starts, the driver copies `plugin/`, `tests/`, `docs/` and `scripts/` as the working tree holds them (tracked files and untracked ones git doesn't ignore, so an ignored `__pycache__` stays out) into `$RUN`. It then runs itself again from the copy, so `$ROOT`, `$P`, `$TESTS` and `$SMOKE_ROOT` all name the copy, and so does every unit's `$0`. The checkout stays named in one variable, for the case at `tests/smoke.sh:361` alone.
- **The grant case reads no clock.** The live read uses an `--until` a day ahead. The ending is tested on a grant whose committed record has a time already past, as `grant.json` holds one, and `jig grant --status` must end it with reason `time`. No sleep.
- **Isolation is proved from inside.** Each unit sets `HOME` and `USERPROFILE` to a folder of its own, beside its `JIG_CONFIG` and `XDG_*`. The isolation case asserts that no unit's home holds anything jig writes, and it reads nothing outside `$RUN`.

## Intent
A smoke run gives the same result whatever happens to the checkout, the machine's load or the machine's jig config while it runs, and it never reads the owner's real config.

## Done when
- [ ] **The run's own copy.**
  - The driver prints the copy's path first. The driver and every unit run from it: a case asserts the unit's `$0`, `$P`, `$TESTS` and `$SMOKE_ROOT` are under `$RUN`.
  - With a `__pycache__/` folder beside `plugin/templates/jig/jig.py` before the run, the copy holds none.
  - Evidence in the handoff: a run of one section whose `tests/smoke.sh` and `plugin/templates/jig/jig.py` are each edited in the checkout after the copy's line appears (once in place, once by replacing the file) prints the same PASS and FAIL lines as a run left alone, and finishes its results loop.
  - The case at `tests/smoke.sh:361` still reads the checkout's index and passes.
- [ ] **The grant case.**
  - `grant: an --until grant is live until its time, then ends with reason time` asserts a grant set a day ahead is live. It asserts that a grant whose committed `bound.until` is already past is ended by `jig grant --status` with reason `time`, `bound.kind` `until`.
  - The grant section has no `sleep` and no `timedelta(seconds=` margin.
  - Evidence in the handoff: the grant section passes ten times in a row through `jig queue` while four other sections run beside it.
- [ ] **Isolation from inside.**
  - Every unit runs with `HOME` and `USERPROFILE` set to a folder of its own.
  - `isolation: no section wrote jig's user files outside its own folder` passes when nothing leaks. The case reads no path outside `$RUN`: `cfg_state "$HOME/.config/jig"` before the units is gone.
  - In a nested run of a throwaway copy, a section that runs `env -u JIG_CONFIG -u XDG_CONFIG_HOME python3 .jig/jig.py repos add …` makes the isolation case fail, naming that unit's folder.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the smoke sections `grant`, `privacy`, `queue`, `folders` and `git_env` pass. The complete suite runs at the gate only.

## Out of scope
- The report's section 2 (a `__pycache__` in the copy) is fix-2026-12-23's. The copy here leaves ignored files out too, and fix-2026-12-23's observable stays true either way.
- The report's "Also" (the inventory's help texts) was dropped this round.
- Splitting smoke into files by module is `tests-by-module`'s.

## Touches
- `tests/smoke.sh`:
  - the driver: the copy, running again from it, the checkout's variable;
  - the `--unit` branch: `HOME` and `USERPROFILE`;
  - the case at line 361, which reads the checkout's index;
  - the `grant` section's `--until` case;
  - the isolation case and `cfg_state`/`REAL_CFG`.

## Alternatives considered
- Refuse a run whose files changed, by a hash taken at the start — rejected because the run still has to be done again, the cost the report names, and the driver's own file can be garbled before any check runs — this reason is [seen].
- Tell workers not to edit during a run — rejected because a run takes minutes and the edit is the natural next step — this reason is [seen] (the report).
- Raise the grant margin to sixty seconds — rejected because the case sleeps out its margin, so every run gets a minute longer, and the limit only moves — this reason is [seen] (`tests/smoke.sh:4039`).
- A clock override jig reads from the environment — rejected because it adds a path to `jig.py` that only tests take, while the committed record already says the time — this reason is [assumed].
- Point the isolation case at the real folder but ignore files jig doesn't write — rejected because another session's jig command writes `repos.json` itself, so the comparison still fails whoever wrote it — this reason is [seen] (the report's diff showed `repos.json` changed).
- Make the real config folder read-only during the run — rejected because it would block the owner's other sessions while the run lasts — this reason is [assumed].

## Decisions
- One spec for the three sections: each makes a run's result depend on something besides the files it started with, and all three change `tests/smoke.sh` alone.

## Roles
