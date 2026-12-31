# AGENTS.md

## Project
jig: a Claude Code plugin plus a portable repo-side checker (`jig.py`, git hooks) for
prototyping software and firmware with AI agents. Working = `tests/smoke.sh` passes, the plugin validates, and a
fresh repo set up with `/jig:init` runs one full spec → work → review → handoff → gate cycle.
Risk: R0 — one user, nothing shipped. Optimize for simplicity and clarity, not assurance.
`.jig/` is jig running on this repo — the installed release. `plugin/` is the product, and `src/jig/` the source of its `jig.py`. Edit those; `.jig/` changes only by `/jig:update`.

## Commands
- smoke:  `python3 .jig/jig.py queue -- bash tests/smoke.sh` (the rules, end to end, in throwaway repos; sections run in parallel, each holding one of the machine's tokens). `python3 .jig/jig.py queue -- bash tests/smoke.sh <section>…` reruns only those (`--list` names them). Every test or check run goes through `jig queue`, the machine's queue: a few runs at once, the cores going to the earliest (`jig queue` prints its settings and runs)
- validate: `claude plugin validate ./plugin`; reload in a session: `/reload-plugins`
- build:  `python3 scripts/build_jig.py` (joins the modules in `src/jig/` into `jig.py`)
- check: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` (the validator, the modules' rules and whether `jig.py` is their build, a syntax check of `jig.py`, and a refusal of any top-level name `jig.py` defines twice); the full smoke is the complete check
- setup:  `.jig/process/scripts/setup.sh` (runs itself in new worktrees and after merges; run it after changing dependencies)
- derive: `.jig/process/scripts/derive.sh` (writes the files built from several sources that separate jobs change; `jig merge` runs it and commits what `derived_files` in `.jig/process/config.json` lists; branches don't commit them)
- roadmap: `python3 .jig/jig.py roadmap show` (the roadmap as a chart; run it when asked to show the roadmap)

## Workflow
- Task bigger than a one-sentence diff → `.jig/project/specs/<task>.md` first (/jig:drafter).
- Every change to the plugin is proposed before it is made. One proposal, approved, then one pass.
- While working, run `check` and the smoke sections you touched (`python3 .jig/jig.py queue -- bash tests/smoke.sh <section>…`), and show the output. That is the evidence. A gate asks for `check` and the sections your change touches; the full suite is the checker's, on trunk, once for the merges since the last.
- A mergeable chunk is a handoff: checks pass → /jig:reviewer → `jig reviewed` → `jig handoff`. `jig next` names each job's next step and who takes it (`jig roles`, `jig flows`).
- A diff that changes only skill text, docs or specs (no `jig.py`, hooks, templates or `tests/`) gets a lighter review: tier 2, effort 3. Anything else gets the reviewer's settings. This is the owner's setting, not a hubnode's pick; `jig gate` warns that it ran below the spec's review line, and that warning is expected.
- A release, on the owner's word: write `dist/notes-X.Y.Z.md` (install line, then New / Changed / Fixed), bring `README.md` up to the release from those notes with `/davewriter:davewriter` and commit it, then `python3 .jig/jig.py release --feature` (or `--patch`). jig is at 0.y.z, so `--milestone` doesn't apply until the owner calls 1.0.0. After the tag, `.jig/process/scripts/publish.sh` pushes main and the tag (the marketplace serves `./plugin` from main) and publishes `dist/jig-X.Y.Z.plugin` as the GitHub release, failing unless the release lists it.
- The hubnode starts each session `jig next` names without asking; only merge, push, release, publish, a wave's start, a roadmap or scope edit, and a `roles` or config change wait for the owner's word.
- Rulebook `.jig/process/rules/`, enforced by `python3 .jig/jig.py`. Nodes: /jig:hubnode, /jig:subnode. Roles: /jig:drafter, /jig:investigator, /jig:worker, /jig:reviewer, /jig:checker, each at its `jig roles` settings; `jig next` names the next step.

## Code
- What ships is one file, `plugin/templates/jig/jig.py`: stdlib Python, no AI-tool dependency. It is built. Its source is the modules in `src/jig/<system>/<module>.py`: change those, run `build`, and commit both. A module imports only from its own system and those its system's `depends` names in `.jig/product/systems.json`; `check` refuses any other. A new module gets its line in `scripts/build_jig.py`. Enforcement lives there and in git hooks; skills are thin wrappers that call it.
- What is a command, an action word, a flag or a skill is one rule, in the lead of `docs/commands.md`, with the inventory of each. A new one fits the rule and gets its row; nothing gets a second name.
- Nothing Claude-specific in `plugin/templates/jig/`, templates, or the rules (`plugin/templates/jig/process/rules/`). Standard terms are mapped in the rules, not adopted.
- Comments explain *why*. A comment restating the code is a naming failure.
- Every feature has a row in `marketing/FEATURES.md`: what, where it came from, why, what it is not. A row with no why is a cut candidate. Add the row before the feature.
- `marketing/DIFFERENCES.md` and `marketing/FEATURES.md` are repo docs, not plugin files. Nothing in `plugin/` references them.
- No remnants of any specific adopting repo in `plugin/` — examples are generic.

## Context
- One task per session. Hand off via files, not conversation.
