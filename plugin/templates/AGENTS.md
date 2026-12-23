# AGENTS.md

<!-- ~40 rule lines, once the sections this repo doesn't need are deleted. For every line ask:
     would removing it cause a mistake? If not, move it. A rule every task needs stays; the rest
     of how the repo is worked, code style included, goes to a section of .jig/process/process.md; a
     release step to .jig/process/scripts/release.sh; a fact about the product to its system's page;
     history to git. How the repo is worked never goes to a page. A long file gets ignored wholesale. -->

## Project
TODO: one sentence. What this is and what "working" looks like.
Risk: R0 — personal prototype, single user, nothing shipped. Optimize for speed and clarity, not assurance.

## Commands
- build:  `TODO`
- test:   `TODO`
- lint:   `TODO`
- run:    `TODO`
- check:  `.jig/process/scripts/check.sh` (the quick part: runs on every stop; must pass before you're done). `check.sh --full` adds the complete suite: the check step's, once per gate or batch
- setup:  `.jig/process/scripts/setup.sh` (runs itself in new worktrees and after merges; run it after changing dependencies)
- derive: `.jig/process/scripts/derive.sh` (writes the files built from several sources that separate jobs change; `jig merge` runs it and commits what `derived_files` in `.jig/process/config.json` lists; branches don't commit them)
- roadmap: `python3 .jig/jig.py roadmap show` (the roadmap as a chart; run it when asked to show the roadmap)

## Workflow
- Task bigger than a one-sentence diff → write `.jig/project/specs/<task>.md` first (see /jig:drafter). Plan before editing.
- While working, run `check` and the tests your change touched, and show the output; never `--full`. Don't claim done on a green build alone.
- Commit often; the git hook runs the rules. Never `--no-verify`.
- A mergeable chunk is a handoff: checks pass → adversarial review (/jig:reviewer) → `jig reviewed` → `jig handoff --spec .jig/project/specs/<task>.md`. Review happens once per handoff, not per commit. A chunk that doesn't finish its spec hands off with `--partial`.
- Same fix twice → write it down where the next session reads it: a section of `.jig/process/process.md`, a line on a page, or a decision record (see /jig:retro).
- How this repo is worked beyond these lines is in `.jig/process/process.md`, one section per topic: before a release, read § Release; before changing code style, § Code style.
- A choice that outlives its spec gets a record in `.jig/product/decisions/`, and a change a release's reader can act on a line under `## Unreleased` in `CHANGELOG.md`, as `.jig/process/rules/rules-decisions.md` says.
- The hubnode starts each session `jig next` names without asking; only merge, push, release, publish, a wave's start, a roadmap or scope edit, and a `roles` or config change wait for the owner's word.
- Rulebook `.jig/process/rules/`, enforced by `python3 .jig/jig.py`. Nodes: /jig:hubnode, /jig:subnode. Roles: /jig:drafter, /jig:investigator, /jig:worker, /jig:reviewer, /jig:checker, each at its `jig roles` settings; `jig next` names the next step.

## Code
- Comments explain *why*. A comment restating the code is a naming failure — rename instead — and it rots the moment the code moves on.
  Exception, where a name genuinely can't carry it: register writes, bit manipulation, protocol framing, non-obvious algorithms. State plainly what those do.
- A bug the owner reports → /jig:investigator before editing (with a hubnode, it starts the investigator). Never start one on your own reading that something is broken: say what you saw and ask. Prefer the fix that makes the odd path look like the healthy ones over one that patches the symptom.
- A workaround is allowed when it's the right fix. It gets a `WORKAROUND:` comment and a record in `.jig/process/workarounds/`. Never silently.
- A review finding you defer or reject gets a row in the job's `.jig/process/deferred/<job>.md` at handoff; the release's retro settles it.
- No new dependencies without saying so in the spec.
- The repo is a tree of systems, each owning its code, its tests and its page, as `.jig/process/rules/rules-systems.md` says; `jig reading-list <files>` names a change's systems and the tests it runs.
- Documentation is shaped and housed as `.jig/process/rules/rules-docs.md` (Documentation) says; a change isn't done until its page is current. A page describes the code; where they disagree, the code on trunk is reality.
- A new `.md` outside the homes `.jig/process/rules/rules-docs.md` (Documentation) lists means its home wasn't found. `jig survey` lists the strays.

## Firmware (delete if not applicable)
- Each board this repo builds for gets its page, `docs/<board>.md` (a subsystem's page in a larger system; in a folder of its own, `docs/<board>/<board>.md`, once it holds files), listed in `boards` in `.jig/product/systems.json`, before code for it passes the gate (/jig:hardware). Where one exists, read it before touching a pin, bus, or peripheral, and load the skills it lists.
- Logic gets unit tests. Driver code gets run on hardware. Don't mock a bus to make a driver "testable."
- Graphics: emulate first. Everything else: flash as soon as confident it won't brick.

## Context
- One task per session. Hand off via files, not conversation.
- Research in subagents; keep the main context for the change itself.
- When compacting, preserve: modified files, the test command, open decisions.
