---
id: 01MANGKAJY1SDH5X46V5FEAGVM
target: jig
kind: spec
change: new
destination: .jig/project/specs/tuneup-advisory-trigger.md
source: the owner / 2026-12-19
---
# tuneup-advisory-trigger: add `<200ms` O(1) local tune-up advisory banner and dated snooze in `jig rig`, `jig status`, and `jig survey`

Source:
- The owner, 2026-12-19: approved adding the canonical `<200ms` O(1) local CLI tune-up advisory trigger (with anti-nag guardrails and dated snooze) across all jig flavors, pairing with a private measurement repo's tune-up orchestrator.

Build after `jig-modules`

## Intent

Surface actionable repository health drift once per hubnode session via a fast (`<200ms`), O(1), zero-network advisory line in `jig rig`, `jig status`, and `jig survey`—recommending a tune-up only when `open_jobs == 0` and honoring a dated `tuneup_snooze_until` snooze—while never running inside `pre-commit` hooks or worker edit loops.

## Givens

- `[seen]` `jig rig`, `jig status`, and `jig survey` already read `.jig/process/config.json`, `.jig/project/jobs.json`, `AGENTS.md`, rulesets, and `systems.json` locally with stdlib Python.
- `[seen]` Running slow diagnostics inside `pre-commit` or worker loops degrades inner-loop velocity, whereas silent drift (outdated `.jig/` layout, oversized rulesets, unmapped `docs/` strays, contending open jobs, or waking up a dormant repo) accumulates until noticed late.
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row per feature before code lands and defines `check.sh` / `tests/smoke.sh` as `jig`'s quick and complete checks.

## Decisions
- The owner, 2026-12-29: "Change it", to dropping two signals, counting only a repo's own rulesets, and a line that names no private tool. jig's list so differs from any flavor that keeps the first one.
  - Dropped: a version two minors behind, since a repo records its layout number and not its jig release; and a slower complete check, since no baseline exists and recorded times follow the machine's load (3,441 to 15,818 seconds here).
  - jig's own rulesets aren't counted: several are over the cap, and a repo can't fix them.

- `Interpreted:` **Performance & Placement Budget:**
  - Must run in **`<200ms`**, **O(1)** (local metadata & file line-counts only — **zero network**, zero AST/mutation/test execution).
  - **Never** runs inside `pre-commit` hooks, `pre-push` hooks, or worker edit loops — runs only inside `jig rig`, `jig status`, and `jig survey`.
- `Interpreted:` **Local Trigger Signals:**
  1. `AGENTS.md > 40` lines (or template cap).
  2. Any ruleset under `.jig/process/rules/` that jig didn't ship exceeds `200` lines (`RULES_CAP`) without a valid cap marker.
  3. Any hand-edited source module is past the advisory threshold of the file-length ladder (`code-and-test-holders.md` states the ladder once; compiled single-file distribution bundles are exempt).
  4. `>= 1` unmapped `docs/` stray (`CS-17`).
  5. `>= 3` open jobs in `.jig/project/jobs.json` contending on the same file (`owns`/`shares`).
  6. `> 45` days dormant wake-up (last trunk commit older than 45 days; fires **only** when the owner actively opens the repo).
- `Interpreted:` **Anti-Nag Guardrails:**
  1. **Session-once 1-line banner:** One entry of the single opening block that `jig rig` and `jig status` print (the `links` count from `links-report.md` is another entry, the wave pointer a third), built by one helper; `jig survey` prints the same entry. Emit at most one concise advisory line per session/invocation:
     `Tune-up suggested: <N> triggers (<short-list>). Set tuneup_snooze_until in .jig/process/config.json to snooze.`
     (in `--json` output, expose as a structured `tuneup_advisory` object without altering exit codes).
  2. **Quiet-board gating for execution:** When `open_jobs > 0`, the line adds "once no job is open" (never nag to start a tune-up mid-wave).
  3. **Dated snooze (`tuneup_snooze_until`):** Support optional `"tuneup_snooze_until": "YYYY-MM-DD"` (capped at **max `60` days** from commit date; hook refuses malformed dates or snoozes `>60d`) in `.jig/process/config.json`. While today `<= tuneup_snooze_until`, suppress the advisory banner silently.

- `Interpreted:` **How the signals are read** (the hubnode, 2026-12-29, accepted each):
  - jig's own rulesets are the list it already keeps, `RULE_FILES`. The cap marker is `<!-- rules-cap: <reason> -->` on line 2, its reason not empty, as `ruleset-budget-and-trim.md` defines it.
  - `AGENTS.md` is counted in rule lines, as `jig survey` counts it.
  - The file-length signal uses the ladder's 2,000 lines, in one named constant, and skips a file whose header says it is built.
  - The helper is `src/jig/pages/tuneup.py`, which `rig`, `survey` and `status` may each call. On a job's branch it finds nothing, so no worker's loop runs it.
  - `status` has no `--json` and gets none. `rules-workflow.md` gains no net lines.
  - The hook lets an expired snooze stand, so an old date never blocks a config commit.
  - The 200 ms smoke case times the helper alone, in CPU time, best of a few runs. The stray-docs signal took 13 ms on this repo.
- `Interpreted:` **Where the owner sees it** (the hubnode, 2026-12-29): "nobody sees a line the skill doesn't draw." `/jig:rig` draws whatever `jig rig` prints above its count first, as printed, and the hubnode's start passes on the line `jig status` printed.
- `Interpreted:` **Holding the budget in a large repo** (the hubnode, 2026-12-29): `glob_re` caches every compiled glob with no limit, since a map may hold more than `re` keeps, and the smoke case measures CPU time, which another run's load doesn't change, over more than 512 globs.

## Done when

- [ ] `jig rig`, `jig status`, and `jig survey` evaluate the 6 local trigger signals in `<200ms` with zero network calls and emit at most one concise advisory line (plus `tuneup_advisory` in `--json`, where the command has it), never changing exit codes.
- [ ] Advisory trigger **never** runs inside `pre-commit` or `pre-push` hooks.
- [ ] When `open_jobs > 0`, the advisory says to wait until no job is open.
- [ ] `.jig/process/config.json` accepts optional `"tuneup_snooze_until": "YYYY-MM-DD"` (max `60d`), suppressing the banner until expiry and refusing invalid or `>60d` dates in the config hook.
- [ ] `marketing/FEATURES.md` and `docs/commands.md` document the advisory trigger and `tuneup_snooze_until` (`[seen]` `AGENTS.md` rule).
- [ ] Smoke tests cover: zero-trigger silence, multi-trigger 1-line banner, `open_jobs > 0` wait note, valid snooze suppression, expired snooze re-firing, `>60d` snooze refusal, and `<200ms` execution check.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and touched smoke sections pass.

## Out of scope

- Running AST/mutation/flip gauges or generating a tune-up's specs locally (a private measurement repo owns that).
- Blocking commits, handoffs, gates, or merges on a tune-up advisory.

## Touches

- `jig`'s `rig`, `status`, `survey`, and config-hook modules (`plugin/templates/jig/jig.py` or post-`jig-modules` modules)
- `plugin/templates/jig/process/rules/rules-workflow.md` (brief advisory note, no net lines)
- `marketing/FEATURES.md`, `docs/commands.md`, `docs/interoperability.md` (it says jig doesn't read `tuneup_snooze_until`)
- `src/jig/base/git.py` (`glob_re`'s cache), `src/jig/pages/checks.py` (`doc_homes`)
- `plugin/skills/rig/SKILL.md`, `plugin/skills/hubnode/SKILL.md` (the owner sees the line)
- `tests/` (smoke tests for tune-up advisory triggers and snooze validation)

## Alternatives considered

- `Interpreted:` **Run tune-up checks in `pre-commit`** — rejected: slows down every commit and nags workers mid-job instead of advising the owner at session/phase boundaries.
- `Interpreted:` **Allow indefinite snoozes (`tuneup_snooze: true`)** — rejected: permanent booleans rot forever; a `60d` max dated snooze re-surfaces drift at the next natural boundary.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
