---
id: 01MANGK8PME51AYFK7N9Q5CB5J
target: jig
kind: spec
change: new
destination: .jig/project/specs/flake-and-hermetic-guard.md
source: the owner / 2026-12-19
after: code-and-test-holders.md
---
# flake-and-hermetic-guard: add Tier 2 checks for test-flake root causes in `jig lint` and post-test hermeticity in `jig gate`

Source:
- The owner, 2026-12-19: "What specs would you stage to the repo to improve its score (and it's quality as a tool)" — selected `flake-and-hermetic-guard` from the proposed specs.

Build after `code-and-test-holders`

## Intent

Catch high-frequency test flakes and repo-pollution bugs mechanically by adding Tier 2 flake-pattern checks (`sleep`, `pgrep -f`, silent test retries) into `jig lint` and verifying that each run through `jig queue --part`, `jig queue --full` or `jig check` leaves the git working tree clean (hermetic).

## Givens

- `[seen]` `jig` enforces machine-wide test concurrency via `jig queue` (`JIG_QUEUE_WIDTH`), preventing CPU-starvation timeouts across parallel worktrees.
- `[seen]` Neither `jig gate` nor shipped test checks currently verify that running `check.sh --full` leaves `git status --porcelain` clean (no untracked temp files or mutated tracked fixtures leaked into the worktree) or flag flake-prone patterns (`sleep(...)`, `pgrep -f`, silent test retries).
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row per feature and defines `check.sh` / `tests/smoke.sh` as `jig`'s quick and complete checks.

## Decisions

- `Interpreted:` Sequence after `code-and-test-holders.md` (`after: code-and-test-holders.md`, which runs after `jig-modules` and `standards-rulesets`) so flake checks share the single `jig lint` command and `jig <ID>: <reason>` waiver mechanism instead of introducing a second test-scanning CLI.
- `Interpreted:` Add three lightweight, stdlib-only mechanical guards:
  1. **Post-check hermeticity & temp-dir isolation guard:** Before and after each run through `jig queue --part`, `jig queue --full` or `jig check`, which start no run of their own for this, compare `git status --porcelain`. Provide an isolated per-run `mkdtemp` `$TMPDIR` to the child process and fail the run, naming any leaked tracked/untracked paths if the test run wrote into the worktree instead of `$TMPDIR`.
  2. **Subprocess temp-file capture & process-group timeout cleanup:** Run gate/hook check subprocesses with `start_new_session=True`, redirect stdout/stderr to temporary files rather than blocking OS pipes, and terminate the entire process group (`os.killpg` on POSIX / process-tree kill on Windows) on timeout so hung child test runners never orphan background processes or stall pipes. This is the one bounded-run helper that `system-check.md` and `jig gate` also use: whichever of these specs builds first writes it, and the others call it rather than copy it.
  3. **Flake-pattern checks in `jig lint` (Tier 2 with `jig <ID>: <reason>` waiver):**
     - Scan test files claimed in `systems.json` for bare `time.sleep(` / `sleep ` synchronization calls and process-name polling (`pgrep -f`), failing unless waived with a reason (e.g. a genuine hardware/debounce timing window).
     - Scan test-runner configs and scripts (`.jig/process/scripts/check.sh`, `package.json`, `pytest.ini`, `pyproject.toml`, `vitest.config.*`, `jest.config.*`, `playwright.config.*` when present) for silent test-retry masks (`retries:`, `--reruns`), failing unless waived.
- `Interpreted:` Update `rules-tests.md` so both rules carry Tier 2 with `jig queue` / `jig lint` named as their holder.

## Done when

- [ ] A run through `jig queue --part`, `jig queue --full` or `jig check` gets its own `TMPDIR` via `mkdtemp`, and fails when it leaves newly modified or untracked files in the worktree, listing the leaked paths. The tests that passed stay passed, except those the leaked file touches (`check-records`), so nothing runs again for a leak alone: it stays on the record, and the gate or the trunk check refused, until a commit since changes something or the owner accepts it. A release's own full run refuses it again if it is still there (smoke, one case each).
- [ ] (`Interpreted:`) Gate/hook check subprocesses capture stdout/stderr via temp files and clean up timed-out child trees via `start_new_session` + `killpg` (or Windows equivalent) with zero orphaned processes.
- [ ] (`Interpreted:`) `jig lint` flags unwaived `sleep` / `pgrep -f` in test files and silent test-retry configs (`retries:`, `--reruns`) in test runner configs/scripts, while passing when waived with `jig <ID>: <reason>`.
- [ ] `plugin/templates/jig/process/rules/rules-tests.md` records both rules at Tier 2 with `jig queue` / `jig lint` as holder.
- [ ] `marketing/FEATURES.md` has a row documenting the gate hermeticity and flake guards (`[seen]` `AGENTS.md` rule).
- [ ] Smoke tests verify passing hermetic/clean tests, refusal on a test that leaks an untracked file in the gate worktree or uses an unwaived `sleep` / retry mask, and clean timeout teardown of a hung child process group.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and touched smoke tests pass.

## Out of scope

- Building a test-quarantine tracking database (at `"exposure": "the owner"` / early prototyping, flaky tests are fixed or deleted rather than quarantined).
- Detecting mutations outside the repository tree (such as `~/.config/`), which `git status --porcelain` cannot observe.
- Changing `jig queue`'s slot/core allocation mechanics.

## Touches

- `jig`'s gate and `lint` modules (`plugin/templates/jig/jig.py` or post-`jig-modules` source modules)
- `plugin/templates/jig/process/rules/rules-tests.md`
- `marketing/FEATURES.md`, `docs/reviews.md`
- `tests/` (gate hermeticity and flake-guard smoke cases)

## Alternatives considered

- `Interpreted:` **Auto-clean (`git clean -fd`) the gate worktree after `check.sh --full`** — rejected: silently deleting leaked files hides non-hermetic tests that pollute developer working trees and parallel worktrees.
- `Interpreted:` **Ban all `sleep` calls with no waiver (Tier 1)** — rejected: occasional real-time or hardware debounce tests legitimately wait for a physical window; Tier 2 with an explicit `jig <ID>: <reason>` waiver keeps false positives near zero.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
