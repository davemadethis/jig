---
id: 01MANGKA4AVQ01Y89VKYW1ZH1V
target: jig
kind: spec
change: new
destination: .jig/project/specs/system-check.md
source: the owner / 2026-12-22
after: code-hunk-hash-validity.md
---
# system-check: a system or layer declares its own `check` command, and `jig` runs it through the queue and skips it when its inputs have not changed

Source:
- The owner, 2026-12-24: "add pinned text to the hash, so moving a pin re-runs the check".
- The owner, 2026-12-22: approved a per-system verification command for projects whose systems use different toolchains, run by `jig` through `jig queue`, with a hash of its inputs, and recorded in `checked.log`.

Build after `check-records`
Build after `cites-list`

Build after `code-hunk-hash-validity`

## Intent

`tests` names the tests that guard a system, and `check.sh` runs whatever the repo wires in. A repo whose systems build and test in different ways (a unit runner for one, a firmware build for another, a netlist simulator for a third) has no one place that says how to verify each system alone. Let a system declare that command (`check`), or inherit its layer's `default_check`, and let `jig check --system <name>` run it through `jig queue`, record the result with a hash of the files it depends on, and skip a run whose inputs are unchanged since a pass.

## Givens

- `[seen]` Each system lists `tests`, "the tests that guard it", and `jig next` names the changed systems' tests, then their dependents' (`rules-systems.md:37–40`, What follows from it). `check.sh` has a quick level and a `--full` level (`rules-workflow.md:243`).
- `[seen]` `jig checked` records a complete run that passed, at HEAD, with the checker's numbers, seconds and date, in `.git/jig/checked.log`, shared by every worktree and never committed (`rules-workflow.md`, Two levels of check).
- `[seen]` "jig holds slots and tokens; it never chooses what runs" (`rules-workflow.md`, The queue): `jig queue -- <command>` waits for a slot and returns the command's exit code, with `JIG_QUEUE_RUN` and `JIG_QUEUE_WIDTH` set (`jig.py:3169`).
- `[seen]` Queued: `check-records.md` (a check records what ran at which commit, and a gate runs the touched systems' tests on the merged checkout); `code-hunk-hash-validity.md` (a content hash for review validity); `queue-slot-env.md` (`JIG_QUEUE_SLOT`).
- `[seen]` The systems map allows only keys jig knows (`rules-systems.md:52`; `SYSTEMS_KEYS`, `jig.py:237`).

## Decisions

- `Interpreted:` **The declaration.** A system in `.jig/product/systems.json` may carry `"check": "<command>"` or `"check": {"cmd": "<command>", "timeout": <seconds>}`. A layer (`layers-and-layer-lint.md`) may carry `default_check` in the same two forms. A system's own `check` wins over its layer's. The hook refuses a value of another shape, an empty command and a timeout that is not a positive whole number. `jig` knows no toolchain: the command is the repo's, run as given from the repository root.
- `Interpreted:` **The command.** `jig check --system <name>…` runs each named system's resolved check through `jig queue`, in order. `jig check --changed` names the systems `jig next` would (the changed systems, then those that depend on them). A system with no check, or whose layer has none, is skipped and said so: `tests` and `check.sh` stay as they are, and `jig next` is unchanged.
- `Interpreted:` **The input hash.** SHA-256 over the sorted `<path> <blob id>` of every tracked file matching the `code` globs of the system and of every system it depends on, directly or through `depends`, **and every tracked file matching the system's own `tests` entries**, plus, for each row of `.jig/product/cites.json` whose `guards` globs cover any of the system's `code` files, the cited text as `jig cites path <cite>` materializes it (at the held tag for a row with `hold`, else at the cited repo's trunk) and the row's `hold`, so moving a pin re-runs the check, plus the check's text (the layer's `default_check` text when inherited). Only the checked system's own `tests` count: a dependency's tests do not run in this check, so changing them cannot change its result. A `tests` entry that is only a suite section name matches no file and adds nothing; a repo whose tests live in one shared file lists that file's glob in `tests`. It is content-addressed, so a change in a caller another job merged changes the hash and forces a run. It is computed on the checkout the check runs in: the job's tree, the gate's merged checkout, or trunk.
- `Interpreted:` **Records and skipping.** Each run appends one record to `.git/jig/checked.log` of its own kind (`system`), with the system, the hash, the command, the result, the seconds and the commit, never mixing with a complete run's record. A passing record with the same hash makes `jig check --system` print `unchanged since <commit>, not run` and exit 0; `--again` runs it anyway. A failing or timed-out record never skips a run.
- `Interpreted:` **Bounded runs.** A check runs through the one bounded-run helper that the process-group timeout teardown of `flake-and-hermetic-guard.md` and `jig gate` also use, not a copy of it: a timeout (the declared one, else a documented default); on expiry `jig` ends the whole process group and records `timeout` as a failure. The run's output goes to a temporary file, not a pipe.
- `Interpreted:` **The gate.** Where a touched system declares a check, `jig gate` runs it (on the merged checkout, through the queue, using the same skip) in place of naming that system's `tests`. `check-records.md` decides what else a gate owes. The result is the one `jig gate` reads for that system.
- `Interpreted:` **What does not change.** `check.sh`, its two levels, who runs `--full`, and the batch check. A repo's `check.sh` may call `jig check --changed`.

## Done when

- [ ] `systems.json` accepts `check` (string or object) on a system and `default_check` on a layer, and refuses each bad form naming the key (smoke).
- [ ] `jig check --system <name>` runs the resolved command through `jig queue`, records a `system` record with the input hash, and exits with the command's code (smoke).
- [ ] A second run with unchanged inputs after a pass prints `unchanged since <commit>, not run` and exits 0; a change to a file of the system, or of one it depends on, runs it; `--again` always runs it; a failed run is never skipped (smoke).
- [ ] A command past its timeout is ended with its whole process group and recorded as `timeout` (smoke, a command that sleeps and starts a child).
- [ ] Editing a test file the system's `tests` names forces a run, and editing a test file only a dependency's `tests` names does not (smoke).
- [ ] Moving a `hold` on a row whose `guards` cover the system's code, or changing the cited text at the held tag, changes the hash and forces a run; a row whose `guards` cover none of the system's code does not (smoke).
- [ ] `jig check --changed` selects the systems `jig next` selects, and a system with no check is listed as skipped (smoke).
- [ ] `jig gate` runs a touched system's declared check on the merged checkout and reads its result; a system without one keeps its `tests` (smoke).
- [ ] `rules-systems.md` and `rules-workflow.md` state the keys and the rule and end no longer than they began (`rules-workflow.md` is over `RULES_CAP`; `ruleset-budget-and-trim.md` trims it).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `systems`, `queue` and `gate` smoke sections pass while building.

## Out of scope

- Parsing any tool's output (counting tests, proving a runner ran at least one): the command's own job, and `check-records.md`'s where it reaches `jig`.
- Replacing `tests`, `check.sh` or the complete check.
- Naming layers or toolchains: `layers-and-layer-lint.md` and the archetype templates.

## Touches

- `plugin/templates/jig/jig.py` (the systems-map validator, `cmd_gate`, the `checked.log` writer) and the new `check` command as its own module (the file-length ladder in `code-and-test-holders.md`) that calls the shared bounded-run helper
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-workflow.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`systems`, `queue`, `gate`)
- Shared with `check-records.md`, `code-hunk-hash-validity.md` and `layers-and-layer-lint.md`.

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
