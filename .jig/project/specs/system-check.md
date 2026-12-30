---
id: 01MANGKA4AVQ01Y89VKYW1ZH1V
target: jig
kind: spec
change: new
destination: .jig/project/specs/system-check.md
source: the owner / 2026-12-22
---
# system-check: a system declares its own `check` command, and `jig check` runs what changed, or everything, through the queue

Source:
- The owner, 2026-12-24: "add pinned text to the hash, so moving a pin re-runs the check".
- The owner, 2026-12-22: approved a per-system verification command for projects whose systems use different toolchains, run by `jig` through `jig queue`, with a hash of its inputs, and recorded in `checked.log`.

- The owner, 2026-12-30, on bringing this forward so other repos can run only what changed: "yes, so not just jig but every repo would catch up on their test organization, right?"

Build after `check-records`

## Intent

`tests` names the tests that guard a system, and `check.sh` runs whatever the repo wires in. A repo whose systems build and test in different ways (a unit runner for one, a firmware build for another, a netlist simulator for a third) has no one place that says how to verify each system alone. Let a system declare that command (`check`), and let `jig check` run it through `jig queue` and record it as that system's part, so `check-records` reuses the result while its inputs are unchanged. The same command runs a repo's quick or complete check, so every repo starts its checks one way.

## Givens

- `[seen]` Each system lists `tests`, "the tests that guard it", and `jig next` names the changed systems' tests, then their dependents' (`rules-systems.md:37–40`, What follows from it). `check.sh` has a quick level and a `--full` level (`rules-workflow.md:243`).
- `[seen]` "jig holds slots and tokens; it never chooses what runs" (`rules-workflow.md`, The queue): `jig queue -- <command>` waits for a slot and returns the command's exit code, with `JIG_QUEUE_RUN` and `JIG_QUEUE_WIDTH` set (`jig.py:3169`).
- `[seen]` Built just before this: `check-records.md` (one log, one hash of a part's inputs, and a gate that runs the touched systems' tests on the merged checkout).
- `[seen]` The contract page lists `check [--full]` among the commands every flavor has, and jig has none (`docs/interoperability.md`, Differences in jig).
- `[seen]` The systems map allows only keys jig knows (`rules-systems.md:52`; `SYSTEMS_KEYS`, `jig.py:237`).

## Decisions

- `Interpreted:` **The declaration.** A system in `.jig/product/systems.json` may carry `"check": "<command>"` or `"check": {"cmd": "<command>", "timeout": <seconds>}`. The hook refuses a value of another shape, an empty command and a timeout that is not a positive whole number. It refuses a `check` in a repo with no `check.sh` too, and says to add one from the template, with a command in its quick part and `jig check --all` in its `--full` part. `jig` knows no toolchain: the command is the repo's, run as given from the repository root.
- `Interpreted:` **The command.** `jig check --system <name>…` runs each named system's check through `jig queue`, in order. `jig check --changed` names the systems `jig next` would (the changed systems, then those that depend on them). A system with no check is said so, with the `tests` it lists: `tests` and `check.sh` stay as they are, and `jig next` is unchanged. `jig check` alone runs the repo's `check.sh`, and `jig check --full` its complete level, the first through `jig queue`; the second is `jig queue --full` under the contract's name, refused where that is.
- `Interpreted:` **The input hash** is `check-records`' one function, which this job gives one more input for a system that declares a check: for each row of `.jig/product/cites.json` whose `guards` globs cover any of the system's `code` files, the cited text as `jig cites path <cite>` materializes it. The command's own text and a row's `hold` are in `systems.json` and `cites.json`, which count already, so changing a command or moving a pin re-runs the check.
- `Interpreted:` **Records and skipping** are `check-records`' too: a run is that system's part in `.git/jig/checks.log`, with the command beside it. For a system that declares a check, only a run of that command counts: `jig queue --part` refuses any other, and a record with another command is never reused or accepted at the gate (smoke). A pass on the same inputs makes `jig check --system` print `unchanged since <commit>, not run` and exit 0; `--again` runs it anyway. A failing or timed-out record never skips a run.
- `Interpreted:` **Bounded runs.** This job writes the one bounded-run helper, and `flake-and-hermetic-guard.md`, built later, calls it. A check runs through it: a timeout (the declared one, else a documented default); on expiry `jig` ends the whole process group and records `timeout` as a failure. The run's output goes to a temporary file, not a pipe.
- `Interpreted:` **The gate.** Where a touched system declares a check, `jig gate` prints `jig check --system <name>` for the checker to run on the merged checkout, in place of that system's `tests`, and reads its result. A declared check counts as naming tests, so a system with a `check` and no `tests` owes no complete check for that.
- `Interpreted:` **What does not change.** `check.sh`, its two levels, and who runs `--full`.
- `Interpreted:` **The complete check reuses parts from inside.** A repo's `check.sh --full` may call `jig check --all`, which runs each system's check or reads its pass on the same inputs. Every other step of `check.sh --full` (a build, a lint, a test no system names) runs every time. So the complete check is still one command that passed at one commit, nothing is dropped while the repo keeps its whole-suite line, and a repo that adds no such line runs everything, as today.
- The owner, 2026-12-30, on a wave of the work that speeds up checks, ahead of the build wave: "it's goal is to build everything that could speed up checks". It comes forward from the quality scope, right after `check-records`, on the owner's "agreed" the same day.
- The owner, 2026-12-30, on "Each system can name its own test command": "yes".
- Interpreted: jig can show each repo which systems name no tests, but only the repo knows which test guards what, so each repo sorts its own in a job of its own.

## Done when

- [ ] `systems.json` accepts `check` (string or object) on a system or a subsystem, and `--all` covers both, and refuses each bad form naming the key, and any `check` in a repo with no `check.sh` (smoke).
- [ ] `jig check --system <name>` runs the command through `jig queue`, records that system's part with `check-records`' hash, and exits with the command's code (smoke).
- [ ] `jig check` and `jig check --full` run the repo's `check.sh` at its two levels through `jig queue` and exit with its code. They record what `jig queue` saves and no more: `jig checked` records the complete check, as now. In a repo with no `check.sh` they say so, start nothing and exit 0. The line for them, and the one on the `check` key, leave Differences in jig (smoke).
- [ ] After an update, `/jig:update` shows the repo's own list from `jig survey`: each system that names no `tests` and no `check`, and each test file no system names in its `tests`; being under a system's `code` isn't enough. A test file is a code file with a name a runner collects (`test_*`, `*_test.*`, `*.test.*`, `*.spec.*`, `*_spec.*`, `*Test.*`, `*Tests.*`) or in a `__tests__` folder. A repo whose runner finds tests another way keeps its whole-suite line for good, and the skill says so. A shared helper or fixture isn't listed, and stays in no system, so it counts for every part. One whose name matches, such as `test_utils.py`, is renamed or listed in the `tests` of every system that uses it, and the list says so. It offers to stage one spec in that repo to fill them in, which keeps the repo's whole-suite line in `check.sh --full` until every system that names tests has a `check` and no test file is unnamed. It edits no test and sorts none itself (smoke for the list; the skill's text reviewed).
- [ ] `jig check --all` inside `check.sh --full` reruns only the systems whose inputs changed since a pass, and says which it reused and from which commit. The complete run's record names them, and `jig release` accepts it. Inside a queued run it takes no second slot. A system that names `tests` and no `check` fails it, by name; one that names neither is said so and passed over. It also fails, by name, on a test file no system names in its `tests`, one under a system's `code` included, by the same list `jig survey` prints. Where no system has a check it fails and says to take the line out. A step skipped inside a system's check is recorded with that part and with the complete run around it, so that run isn't complete and that part isn't reused (smoke, one case each; for the skip, run twice, and neither complete run is accepted by `jig release`).
- [ ] A second run with unchanged inputs after a pass prints `unchanged since <commit>, not run` and exits 0; a change to a file of the system, or of one it depends on, runs it; `--again` always runs it; a failed run is never skipped (smoke).
- [ ] A command past its timeout is ended with its whole process group and recorded as `timeout` (smoke, a command that sleeps and starts a child).
- [ ] Editing a test file named by the system's `tests`, or by those of a system it depends on, forces a run (smoke).
- [ ] Moving a `hold` on a row whose `guards` cover the system's code, or changing the cited text at the held tag, changes the hash and forces a run (smoke, one case each).
- [ ] `jig check --changed` selects the systems `jig next` selects, and a system with no check is listed as skipped (smoke).
- [ ] `jig gate` prints a touched system's declared check for the checker and reads its result; a system without one keeps its `tests`; one with a `check` and no `tests` isn't sent to the complete check (smoke).
- [ ] `rules-systems.md` and `rules-workflow.md` state the keys and the rule and end no longer than they began (`rules-workflow.md` is over `RULES_CAP`; `ruleset-budget-and-trim.md` trims it).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `systems`, `queue` and `gate` smoke sections pass while building.

## Out of scope

- Parsing any tool's output (counting tests, proving a runner ran at least one): the command's own job, and `code-and-test-holders.md`'s where it reaches `jig`.
- Replacing `tests`, `check.sh` or the complete check.
- Naming toolchains: the archetype templates. A layer's `default_check`: `layers-and-layer-lint.md`, built after this.
- Splitting or rewriting a repo's tests: that repo's own job, from the list it is shown.

## Touches

- `plugin/templates/jig/jig.py` (the systems-map validator, `cmd_gate`, survey) and the new `check` command as its own module, with the bounded-run helper
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-workflow.md`
- `plugin/skills/update/SKILL.md`
- `marketing/FEATURES.md`, `docs/commands.md`, `docs/interoperability.md`, `docs/systems.md`
- `tests/smoke.sh` (`systems`, `queue`, `gate`)
- Shared with `check-records.md` and `layers-and-layer-lint.md`.

## Alternatives considered

- `Interpreted:` **`jig` only names the command.** Rejected (stager's reasoning; the coordinator's 2026-12-22 brief locked that `jig` runs it, and no typed owner words were relayed): the hash and the record then exist in one place.
- `Interpreted:` **Hash the diff.** Rejected: a diff hash cannot see another job's change to a dependency; the content of the inputs can.
- `Interpreted:` **Replace `tests`.** Rejected: `jig next` and the fold-in still read it, and a system with no command keeps working.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
