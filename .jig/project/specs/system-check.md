---
id: 01MANGKA4AVQ01Y89VKYW1ZH1V
target: jig
kind: spec
change: new
destination: .jig/project/specs/system-check.md
source: the owner / 2026-12-22
---
# system-check: a repo says where its tests are and how to run them, and `jig check` runs the ones whose inputs changed

Source:
- The owner, 2026-12-24: "add pinned text to the hash, so moving a pin re-runs the check".
- The owner, 2026-12-22: approved a per-system verification command for projects whose systems use different toolchains, run by `jig` through `jig queue`, with a hash of its inputs, and recorded in `checked.log`.

- The owner, 2026-12-30, on bringing this forward so other repos can run only what changed: "yes, so not just jig but every repo would catch up on their test organization, right?"
- The owner, 2026-12-30, told that a shorter complete check needs jig to know every test: "I do not want to give up on shorter complete checks. It doesn't seem that hard for a repo to know where it's tests are and for jig to track what has run... surely it's doable."

Build after `check-records`

## Intent

A repo says once where its test files are and the command that runs them. jig hands that command the files due, so it knows which ran: the systems whose inputs haven't changed since they passed are left out, and a test no system names runs every time. The complete check gets shorter with nothing hidden. A system whose check isn't a test file (a firmware build, a simulator) names a command of its own.

## Givens

- `[seen]` Each system lists `tests`, "the tests that guard it", and `jig next` names the changed systems' tests, then their dependents' (`rules-systems.md:37–40`, What follows from it). `check.sh` has a quick level and a `--full` level (`rules-workflow.md:243`).
- `[seen]` "jig holds slots and tokens; it never chooses what runs" (`rules-workflow.md`, The queue): `jig queue -- <command>` waits for a slot and returns the command's exit code, with `JIG_QUEUE_RUN` and `JIG_QUEUE_WIDTH` set (`jig.py:3169`).
- `[seen]` Built just before this: `check-records.md` (one log, one hash of a part's inputs, and a gate that runs the touched systems' tests on the merged checkout).
- `[seen]` The contract page lists `check [--full]` among the commands every flavor has, and jig has none (`docs/interoperability.md`, Differences in jig).
- `[seen]` Read across the registered repos, 2026-12-30: the largest has 423 test files in its complete check, 402 of them named by a system and 21 by none. A list that had to be complete before it helped would have refused all 21.
- `[seen]` The systems map allows only keys jig knows (`rules-systems.md:52`; `SYSTEMS_KEYS`, `jig.py:237`).

## Decisions

- `Interpreted:` **Where the tests are.** `.jig/product/systems.json` may carry `test_files` beside `systems`: a list, one entry per runner, each `{"files": ["<glob>", …], "run": "<command with {files}>"}`, with an optional `timeout` in seconds. jig puts the paths due, quoted, where `{files}` stands and runs the command from the repository root. It knows no runner and guesses no name: the globs are the repo's, and match the files git would commit from this checkout, untracked ones included, as the hash reads them. A glob that matches no file fails `jig check --all` before anything runs, naming it, as a suite command fails when its folder is gone. A runner that can't be handed files isn't declared, and keeps its own line in `check.sh`.
- `Interpreted:` **A system's own command.** A system may carry `"check": "<command>"` or `"check": {"cmd": "<command>", "timeout": <seconds>}`, for what isn't a test file. It runs beside the system's test files, never in place of them.
- `Interpreted:` **What the hook refuses:** a value of another shape, an empty command, a `run` without `{files}`, a timeout that is not a positive whole number, and either key in a repo with no `check.sh`, saying to add one from the template with a command in its quick part.
- `Interpreted:` **The command.** `jig check --system <name>…` runs the named systems' test files and `check`s. `--changed` names the systems `jig next` would, and `--all` every system, then every file `test_files` matches that no system names. `--changed` also hands over each changed file of that last kind. A runner is started once with all its files due, so nothing is paid for starting it system by system; but a system that has a record, and whose newest isn't a clean pass, is started on its own, and so are the files no system names. A file two systems name counts for both. jig runs everything due, then exits non-zero if any runner or command failed, timed out, was killed or couldn't start, or the inputs changed while it ran. With everything left out, or nothing to run where a key is declared, it says so, starts nothing and exits 0. `jig check` alone runs the repo's `check.sh`, the quick part, through `jig queue`; `jig check --full` is `jig queue --full` under the contract's name.
- `Interpreted:` **What is left out.** A system whose newest record on the same inputs is a clean pass, by `check-records`' one log and one hash: jig prints `unchanged since <commit>, not run`. `--again` leaves out nothing. Files no system names are never left out. A `jig check` record and a hand run's (`jig queue --part`) never stand for each other: `jig check` leaves a system out, and the gate counts its files and its `check` as passed, only by its newest `jig check` record on those inputs. A hand run counts only for the `tests` entries the gate printed for it. Only passes are kept apart: a newer hand-run failure on the same inputs ends a `jig check` pass too, until `jig check` passes again. A system with no file handed over and no command run gets no record.
- `Interpreted:` **What is recorded.** Per system, the files handed over, the commands, and the result. The files no system names get one record of their own: the files handed over, the result, and a hash of every input. A runner that fails marks every system it was started for as failed, since jig reads no runner's output. Each of those then runs on its own next time, so one bad test holds back the others once. The hash is taken again when the run ends: if it differs, the run is recorded as not clean, and the system is named.
- `Interpreted:` **One more input to the hash:** for each row of `.jig/product/cites.json` whose `guards` globs cover any of the system's `code` files, its `hold` and the cited text as `jig cites path <cite>` materializes it, so moving a pin re-runs the check.
- `Interpreted:` **Bounded runs.** This job writes the one bounded-run helper, and `flake-and-hermetic-guard.md`, built later, calls it: a timeout (the declared one, else a documented default), on expiry the whole process group ended and `timeout` recorded as a failure, and the output in a temporary file, not a pipe.
- `Interpreted:` **The gate** prints `jig check --changed` for the checker to run on the merged checkout, and reads the records. It prints it only where it has a file or a command to run. A touched system's `tests` entry that `test_files` matches nowhere (a named section of a larger suite) is printed as today, to run by hand; for one it matches in part, the files left over are named, and owe nothing; a page is never printed. A system with a `check` and no `tests` owes no complete check for that, nor does a job whose only change is a test file no system names, once that file has a clean pass. A job that changes such a file, alone or with others, is gated only when the newest record naming it, on the same inputs, is a clean pass. A file the job deleted is not one of these: it owes no record.
- `Interpreted:` **The complete check.** The repo puts `python3 .jig/jig.py check --all || fail "tests failed"` in its `check.sh --full`, in place of the commands `test_files` now names. A `jig check --all` that exits non-zero inside a complete run makes that run a failure, whatever `check.sh` exits with. Every other step runs every time. A repo that adds no such line runs everything, as today.
- `Interpreted:` **The limits, stated in `rules-systems.md`:** a test outside the globs is as unseen as one outside the folder a suite command names today, and a pass is reused on the map's word, so a dependency the map leaves out is unseen too. A failure that shows only when systems' tests run together can pass once each starts on its own. jig trusts a runner to run each file it is handed: one that reads its arguments as patterns needs its by-path option in `run` (`jest --runTestsByPath`).
- The owner, 2026-12-30, on a wave of the work that speeds up checks, ahead of the build wave: "it's goal is to build everything that could speed up checks". It comes forward from the quality scope, right after `check-records`, on the owner's "agreed" the same day.
- The owner, 2026-12-30, on "Each system can name its own test command": "yes".
- `Interpreted:` that yes is carried by `test_files` for test files, named once for the repo and run per system, and by a system's own `check` for the rest.
- Interpreted: jig can show each repo which systems name no tests, but only the repo knows which test guards what, so each repo sorts its own in a job of its own.

## Done when

- [ ] `systems.json` accepts `test_files`, and `check` (string or object) on a system or a subsystem. The hook refuses each bad form naming the key, and either key in a repo with no `check.sh` (smoke).
- [ ] `jig check --system <name>` hands the runner that system's test files and no others, runs its `check`, records both with `check-records`' hash, and fails when either does. A path with a space arrives whole (smoke, with a stub runner that writes down its arguments).
- [ ] `jig check --all` runs every file `test_files` matches but those of the systems it leaves out, naming each one left out and the commit it passed at. So on a tree with no record it hands over every match, in one start per runner, and one more per runner that has files no system names (smoke, over a small map: every match is either handed over or named by a system left out).
- [ ] A new test file runs in the next `--all` wherever it sits: named by a system, under a system's `code` with no `tests` naming it, or in no system at all. While no system names it, it runs every time, and at the gate of a job that changes it, and one that fails there is refused at the gate. A glob that matches nothing fails the run (smoke, one case each).
- [ ] A second `--all` with nothing changed starts a runner only for the files no system names. A change to a file of a system, of one it depends on, or of a test either names runs that system again, as do a failed or timed-out run, a step skipped inside it, and `--again` (smoke, one case each).
- [ ] A failed start marks every system in it, and the next run starts each of those alone, so the ones that pass are left out after that (smoke, two runs with one bad test).
- [ ] A hand run's pass doesn't make `--all` leave the system out, a newer hand-run failure makes `--all` run it again, and neither kind's pass hides the other's failure at the gate. A file edited while `jig check` runs leaves that system with no pass (smoke, one case each).
- [ ] The complete run's record names what it left out and why, and `jig release` accepts it. A step skipped inside `jig check --all` makes that run not complete. Inside a queued run it takes no second slot. With neither key declared `--all` fails, and says to put the repo's test command back in the line's place. A runner that fails inside it makes the complete run a failure even where `check.sh` drops its exit code (smoke, one case each).
- [ ] `jig check` and `jig check --full` run the repo's `check.sh` at its two levels and exit with its code. They record what `jig queue` saves and no more: `jig checked` records the complete check, as now. In a repo with no `check.sh` they say so, start nothing and exit 0. The line for them, and the one on the `check` key, leave Differences in jig, and one takes their place: in jig a system's `check` runs beside its test files, not in place of them (smoke).
- [ ] After an update, `/jig:update` offers to draft `test_files` from the commands the repo's `check.sh --full` runs now, and to put the `--all` line in their place, on one yes. First the skill lists what the old commands run, by the runner's own listing or its count of tests, and compares it with what `jig check --all --again` runs. It shows the owner any difference, and the old lines stay until there is none (the skill's text reviewed). The template `check.sh` carries the `--all` line commented out, and `/jig:init` offers both keys to a new repo and uncomments that line when either is taken.
- [ ] `jig survey`, and `/jig:update` after an update, show the repo's own list: each system that names no `tests` and no `check`, each file `test_files` matches that no system names ("runs every time, and a change to it runs every system"), and each `tests` entry that `test_files` matches nowhere or in part. For the second, and for a helper listed on its own, it suggests a glob in the system's `tests`, so a new test is named the day it is written and a helper beside it owes nothing. The skill offers to stage one spec in that repo to sort them, and sorts none itself (smoke for the list; the skill's text reviewed).
- [ ] A command past its timeout is ended with its whole process group and recorded as `timeout` (smoke, a command that sleeps and starts a child).
- [ ] Moving a `hold` on a row whose `guards` cover the system's code, or changing the cited text at the held tag, changes the hash and forces a run (smoke, one case each).
- [ ] `jig check --changed` selects the systems `jig next` selects, and says which have nothing it can run (smoke).
- [ ] `jig gate` prints `jig check --changed`, and beside it each touched system's `tests` entry `test_files` matches nowhere, pages aside, and reads the records of both; one with a `check` and no `tests` isn't sent to the complete check; a repo with nothing to run has neither printed (smoke).
- [ ] `rules-systems.md` and `rules-workflow.md` state the keys and the rule and end no longer than they began (`rules-workflow.md` is over `RULES_CAP`; `ruleset-budget-and-trim.md` trims it).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `systems`, `queue` and `gate` smoke sections pass while building.

## Out of scope

- Parsing any tool's output (counting tests, proving a runner ran at least one): the command's own job, and `code-and-test-holders.md`'s where it reaches `jig`.
- Replacing `tests`, or `check.sh` and its two levels.
- Telling which file failed inside a runner's run: jig reads no runner's output.
- Naming toolchains: the archetype templates. A layer's `default_check`: `layers-and-layer-lint.md`, built after this.
- Splitting or rewriting a repo's tests: that repo's own job, from the list it is shown.

## Touches

- `plugin/templates/jig/jig.py` (the systems-map validator, `cmd_gate`, survey) and the new `check` command as its own module, with the bounded-run helper
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-workflow.md`
- `plugin/skills/update/SKILL.md`, `init/SKILL.md`, and the template `check.sh`
- `marketing/FEATURES.md`, `docs/commands.md`, `docs/interoperability.md`, `docs/systems.md`
- `tests/smoke.sh` (`systems`, `queue`, `gate`)
- Shared with `check-records.md` and `layers-and-layer-lint.md`.

## Alternatives considered

- `Interpreted:` **`jig` only names the command.** Rejected (stager's reasoning; the coordinator's 2026-12-22 brief locked that `jig` runs it, and no typed owner words were relayed): the hash and the record then exist in one place.
- `Interpreted:` **Hash the diff.** Rejected: a diff hash cannot see another job's change to a dependency; the content of the inputs can.
- `Interpreted:` **Each system names a command, and the complete check runs those.** Rejected after two reads: a test no command ran was never named, so jig had to know every runner's file names in every language, and each miss was silent. Handing over the files turns it round: what isn't known to have passed runs.
- **Leave the complete check whole and reuse only a job's own tests.** Rejected by the owner, 2026-12-30: "I do not want to give up on shorter complete checks."
- `Interpreted:` **Replace `tests`.** Rejected: `jig next` and the fold-in still read it, and a system with no command keeps working.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
