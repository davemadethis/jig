---
id: 01MANGKA4AVQ01Y89VKYW1ZH1V
target: jig
kind: spec
change: new
destination: .jig/project/specs/system-check.md
source: the owner / 2026-12-22
---
# system-check: a repo says where its tests are and how to run them, and `jig check` runs the ones a change touches

Source:
- The owner, 2026-12-24: "add pinned text to the hash, so moving a pin re-runs the check".
- The owner, 2026-12-22: approved a per-system verification command for projects whose systems use different toolchains, run by `jig` through `jig queue`, with a hash of its inputs, and recorded in `checked.log`.

- The owner, 2026-12-30, on bringing this forward so other repos can run only what changed: "yes, so not just jig but every repo would catch up on their test organization, right?"
- The owner, 2026-12-30, told that a shorter complete check needs jig to know every test: "I do not want to give up on shorter complete checks. It doesn't seem that hard for a repo to know where it's tests are and for jig to track what has run... surely it's doable."
- The owner, 2026-12-30, asked "Shorten complete checks by running tests in parallel instead of skipping them?": "Yes, in parallel".
- The owner, 2026-12-30, on how much runs again after a failure, a fix or a sync: "Full run for a release, everything else should be minimized thats the whole point of this work. DO NOT try to add that back in again."
- The owner, 2026-12-31, on how much a job tests before it can merge, shown that counting what depends on the change averages 68 of this repo's 92 test groups and the changed parts alone 28: "test only the parts a job changed before it merges".

Build after `check-records`

## Intent

A repo says once where its test files are and the command that runs them. `jig check --changed` hands that command the files on a change's list, in one start, with the cores to use, so a gate runs exactly those and jig knows which ran. That list becomes the parts the job changed; what depends on them is left to the complete check on trunk. A system whose check isn't a test file (a firmware build, a simulator) names a command of its own. The complete check stays the repo's own `check.sh --full`.

## Givens

- `[seen]` Each system lists `tests`, "the tests that guard it" (`rules-systems.md`, What follows from it). `check.sh` has a quick level and a `--full` level (`rules-workflow.md`, Two levels of check).
- `[seen]` "jig holds slots and tokens; it never chooses what runs" (`rules-workflow.md`, The queue): `jig queue -- <command>` waits for a slot and returns the command's exit code, with `JIG_QUEUE_RUN` and `JIG_QUEUE_WIDTH` set.
- `[seen]` Built just before this: `check-records.md` (one log, a gate's list from the systems map and the tests' imports, and a pass kept until something touches the test). There a person or an agent types the command for each part.
- `[seen]` The contract page lists `check [--full]` among the commands every flavor has, and jig has none (`docs/interoperability.md`, Differences in jig).
- `[seen]` Read across the registered repos, 2026-12-30: the largest has 423 test files in its complete check, 402 of them named by a system and 21 by none.
- `[seen]` The systems map allows only keys jig knows (`rules-systems.md`; `SYSTEMS_KEYS`).

## Decisions

- `Interpreted:` **A gate's list is the parts the job changed.** The owner, 2026-12-31: "test only the parts a job changed before it merges". It holds the tests of each system whose code, or a page or fixture its `tests` list, the job changes (a subsystem's parent included), each test file it changes, and each test file that imports a changed file directly. It no longer holds the tests of a system only because its `depends` names a changed one. `check-records` put those on the list; this takes them off. `jig gate` names those systems in one line, as left to the complete check on trunk. Built first, as a commit of its own.
- `Interpreted:` **What still counts `depends`:** whether an earlier pass can be trusted, and what a complete check on trunk carries after one that failed. So after a sync, a gate reruns those of the job's own tests the incoming code reaches, never more than its list.
- `Interpreted:` **The cost:** a break in a system that depends on the change shows on trunk, after the merge, where `jig checked --trace` finds the merge that caused it. A release still runs everything.
- `Interpreted:` **Where the tests are.** `.jig/product/systems.json` may carry `test_files` beside `systems`: a list, one entry per runner, each `{"files": ["<glob>", …], "run": "<command with {files}>"}`, with an optional `timeout` in seconds. jig puts the paths due, quoted, where `{files}` stands and runs the command from the repository root. It knows no runner and guesses no name: the globs are the repo's, and match the files git would commit from this checkout, untracked ones included. A runner that can't be handed files isn't declared.
- `Interpreted:` **A system's own command.** A system may carry `"check": "<command>"` or `"check": {"cmd": "<command>", "timeout": <seconds>}`, for what isn't a test file. It runs beside the system's test files, never in place of them.
- `Interpreted:` **What the hook refuses:** a value of another shape, an empty command, a `run` without `{files}`, a timeout that is not a positive whole number, and either key in a repo with no `check.sh`, saying to add one from the template with a command in its quick part.
- `Interpreted:` **The command.** `jig check --changed` runs the list `jig next` and `jig gate` name (`check-records`): its test files, and the `check` of each system whose tests are on that list by its own change. A test file `test_files` matches that no system names is on that list too, where the job changed it or it imports a changed file directly. `jig check --system <name>…` runs the named systems' test files and `check`s, less what has passed and isn't touched, unless `--again`. A runner is started once with all its files due. jig runs everything due, then exits non-zero if any runner or command failed, timed out, was killed or couldn't start. What has passed and isn't touched since is left out (`check-records`). Inside `jig queue --full` it leaves out only what that run's `JIG_PASSED` file holds, and adds to that file each test file and `check` that passes, a `check` by the name `<system> check`. So a complete check that calls it runs everything the first time, and goes on from what passed after a failure. With nothing left to run it says so, starts nothing and exits 0. `jig check` alone runs the repo's `check.sh`, the quick part, through `jig queue`; `jig check --full` is `jig queue --full` under the contract's name.
- `Interpreted:` **Cores.** `jig check` takes its slot through `jig queue`, so each runner has `$JIG_QUEUE_WIDTH` for its own option (`pytest -n "$JIG_QUEUE_WIDTH" {files}`). Inside a queued run it takes no second slot. jig splits no files over cores itself.
- `Interpreted:` **What is recorded:** the files handed over, the commands, the result, and the tree at the start and the end. The runner has `check-records`' `JIG_PASSED` file here too, and names each test file in it as it passes. It starts empty, since jig hands over only what is due. When a runner fails, the files it named passed and the rest did not; a runner that names none fails every file it was handed. When one passes, a file it was handed and didn't name, having named others, has no result. A file touched by a change made while it ran isn't recorded as passed.
- `Interpreted:` **What isn't run again:** a test file or `check` whose newest run that counts is a pass, by `check-records`' rule: nothing since touches it. jig prints `passed at <commit>, not run`. A system's `check` is touched by a change to the system's code, to a system its `depends` names, or to the command itself. `--again` runs it all the same. A hand run (`jig queue --part`) counts the same, and a newer failure of either kind ends the pass.
- `Interpreted:` **A pinned text:** moving a pin touches the files its row guards, as `check-records` has it, so their tests and their systems' `check`s run again. A cited text that changes at a tag that didn't move is `jig cites`' to report.
- `Interpreted:` **Bounded runs.** This job writes the one bounded-run helper, and `flake-and-hermetic-guard.md`, built later, calls it: a timeout (the declared one, else two hours), on expiry the whole process group ended and `timeout` recorded as a failure, and the output in a temporary file, not a pipe.
- `Interpreted:` **The gate** prints `jig check --changed` for the checker to run on the merged checkout, and reads the records. It prints it only where it has a file or a command to run. A `tests` entry on the list that `test_files` matches nowhere (a named section of a larger suite) is printed as `check-records` has it, to run by hand; for one it matches in part, the files left over are named, and owe nothing: the tests that import a helper are on the list already. A page is never printed. No gate owes the complete check, whatever the map lacks.
- `Interpreted:` **A release counts only `check.sh --full`.** So `rules-systems.md` says that `check.sh --full` runs every file `test_files` matches and every `check`, by the repo's own command. `jig check --system` alone isn't enough there: it misses the files no system names. The skills say so where they draft either key.
- `Interpreted:` **The limits, stated in `rules-systems.md`:** a test outside the globs is left to a later complete check, as is one that neither the map nor its imports tie to the change. jig trusts a runner to run each file it is handed: one that reads its arguments as patterns needs its by-path option in `run` (`jest --runTestsByPath`).
- The owner, 2026-12-30, on a wave of the work that speeds up checks, ahead of the build wave: "it's goal is to build everything that could speed up checks". It comes forward from the quality scope, right after `check-records`, on the owner's "agreed" the same day.
- The owner, 2026-12-30, on "Each system can name its own test command": "yes".
- `Interpreted:` that yes is carried by `test_files` for test files, named once for the repo and run per system, and by a system's own `check` for the rest.
- The owner, 2026-12-30, shown that a complete check which skips tests safely still reruns nearly all of them, and asked "Shorten complete checks by running tests in parallel instead of skipping them?": "Yes, in parallel". So `jig check` has no `--all`, and a batch's first `check.sh --full` leaves nothing out.
- Interpreted: with no `--all`, two items approved on 2026-12-30 have nothing left to do and are gone: a glob that matches no file failed the run, and is now a line in the survey; and after a failed start each system in it was started alone the next time, so that those that passed could be left out.
- Interpreted: jig can show each repo which systems name no tests and which check seems to use one core, but only the repo knows which test guards what and whether its tests can run side by side, so each repo settles both in a job of its own.

## Done when

- [ ] `jig next` and `jig gate <job>` leave off a test tied to the change only by a system's `depends`, and `jig gate` names each such system in one line as left to the check on trunk. `jig mark <job> gated` accepts the job without them (smoke).
- [ ] A pass still ends when a system its system's `depends` names changes: after a sync that brings such a change, the gate reruns that test where it is on the job's list, and a complete check after a failed one doesn't carry it (smoke, one case each).
- [ ] The handoff note gives the count over the same recent merges, this repo's average before (68 of 92) and after, by the built code.
- [ ] `rules-workflow.md`, `rules-systems.md`, `docs/reviews.md`, the worker skill and `CHANGELOG.md` say what a gate's list holds in the new form, and none still says a gate runs what depends on the change.
- [ ] `systems.json` accepts `test_files`, and `check` (string or object) on a system or a subsystem. The hook refuses each bad form naming the key, and either key in a repo with no `check.sh` (smoke).
- [ ] `jig check --system <name>` hands the runner that system's test files and no others, runs its `check`, records both, and fails when either does. A path with a space arrives whole, and the runner is given `JIG_QUEUE_WIDTH` (smoke, with a stub runner that writes down its arguments and its width).
- [ ] `jig check --changed` hands over exactly the test files on the list `jig next` names, one start per runner, and says which entries it can't run (smoke, with one test on the list by its system and one by an import, and one tied to the change only by `depends`, which it does not run).
- [ ] A test file no system names is run at the gate of a job that changes it, or that changes a file it imports, and one that fails there is refused at the gate (smoke, one case each).
- [ ] A second `jig check` starts nothing for a test nothing has touched, and names the commit it passed at. A change that touches it, a moved `hold` in `cites.json` on a row that guards its code, a failed or timed-out run and `--again` each run it again (smoke, one case each). When a runner fails one file of three and names the other two, the next `jig check` hands it only the one (smoke, with the stub runner).
- [ ] A newer failure ends a pass, whichever kind of run it came from. A test file touched by an edit made while `jig check` runs isn't recorded as passed, and the others are (smoke, one case each).
- [ ] Inside a queued run it takes no second slot. A `check.sh --full` that calls `jig check` runs every test there though each has a pass that counts, and after a failed complete check only what isn't carried (smoke, each).
- [ ] `jig check` and `jig check --full` run the repo's `check.sh` at its two levels and exit with its code. They record what `jig queue` saves and no more: `jig checked` records the complete check, as now. In a repo with no `check.sh` they say so, start nothing and exit 0. The line for them, and the one on the `check` key, leave Differences in jig, and one takes their place: in jig a system's `check` runs beside its test files, not in place of them (smoke).
- [ ] `/jig:init` offers both keys to a new repo, and `/jig:update` offers to draft `test_files` from the commands the repo's `check.sh --full` runs now, on one yes. Neither changes `check.sh --full` (the skills' text reviewed).
- [ ] `jig survey`, and `/jig:update` after an update, show the repo's own list: each system that names no `tests` and no `check`; each file `test_files` matches that no system names; each glob that matches no file; and each `tests` entry that `test_files` matches nowhere or in part. For an entry matched nowhere it names both answers and picks neither: a helper goes under a glob in the system's `tests`, where it owes nothing, and a test run by hand stays listed. The skill offers to stage one spec in that repo to sort them, and to give the test runner its cores where `check-records`' line says jig saw about one in use, and does neither itself (smoke for the list; the skill's text reviewed).
- [ ] A command past its timeout is ended with its whole process group and recorded as `timeout` (smoke, a command that sleeps and starts a child).
- [ ] `jig gate` prints `jig check --changed`, and beside it each `tests` entry on the list that `test_files` matches nowhere, pages aside, and reads the records of both; no job is sent to the complete check, one that deletes a test file no system names among them; a repo with nothing to run has neither printed (smoke).
- [ ] `rules-systems.md` and `rules-workflow.md` state the keys and the rule and end no longer than they began (`rules-workflow.md` is over `RULES_CAP`; `ruleset-budget-and-trim.md` trims it).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `systems`, `queue` and `gate` smoke sections pass while building.

## Out of scope

- Parsing any tool's output (counting tests, proving a runner ran at least one): the command's own job, and `code-and-test-holders.md`'s where it reaches `jig`.
- Replacing `tests`, or `check.sh` and its two levels.
- Reading a runner's output to tell which file failed: the runner writes what passed to `JIG_PASSED`.
- Naming toolchains: the archetype templates. A layer's `default_check`: `layers-and-layer-lint.md`, built after this.
- Splitting or rewriting a repo's tests, or making them safe to run side by side: that repo's own job, from the list it is shown.

## Touches

- `plugin/templates/jig/jig.py` (the systems-map validator, `cmd_gate`, survey) and the new `check` command as its own module, with the bounded-run helper
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-workflow.md`
- `src/jig/reviews/touched.py`, `runs.py`, `checks.py` (the list)
- `plugin/skills/update/SKILL.md`, `init/SKILL.md`, `worker/SKILL.md`
- `marketing/FEATURES.md`, `docs/commands.md`, `docs/interoperability.md`, `docs/systems.md`, `docs/reviews.md`, `CHANGELOG.md`
- `tests/smoke.sh` (`systems`, `queue`, `gate`)
- Shared with `check-records.md` and `layers-and-layer-lint.md`.

## Alternatives considered

- **Keep what depends on the change on a gate's list.** Rejected by the owner, 2026-12-31: "test only the parts a job changed before it merges". It finds more before the merge, and here runs over twice the tests. [seen: 14 recent merges]
- `Interpreted:` **`jig` only names the command.** Rejected (stager's reasoning; the coordinator's 2026-12-22 brief locked that `jig` runs it, and no typed owner words were relayed): the list and the record then exist in one place.
- `Interpreted:` **Hash the diff.** Rejected: a diff hash cannot see another job's change to a dependency; the trees each run saw can.
- **`jig check --all`: a complete check that leaves out each system whose inputs haven't changed.** Rejected by the owner, 2026-12-30, "Yes, in parallel". `check-records` gives the replay's numbers. [seen]
- `Interpreted:` **Each system names a command for its tests.** Rejected: one start per system pays the runner's start-up each time, and a test no command names is never seen. `test_files` lets survey list it.
- `Interpreted:` **Replace `tests`.** Rejected: `jig next` and the fold-in still read it, and a system with no command keeps working.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
