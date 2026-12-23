---
id: 01MAHGMPAYEZ88X36QZQXGR4NA
kind: spec
target: this
change: new
destination: .jig/project/specs/start-unasked.md
source: the owner, jig hubnode session, 2026-12-23
---
# start-unasked: the hubnode starts the sessions `jig next` names, without asking

Source: the owner, 2026-12-23: "Add to the spec a command to turn auto-start on with a run-card command for each major desktop app. Running the command shows that run card to the user for them to add. Only fill out the claude option for now."

Source: the owner, 2026-12-23, after the hubnode asked before starting trim's gate checker: "WHY DO YOU ASK start that shit dawg! How do I get you to stop fucking asking lmao". Asked whether jig could hold the rule instead of the hubnode's memory, offered (1) the hubnode skill's text and (2) `jig next`'s line, the owner answered: "1. draft it 2. draft it". On whether a repo file might persuade the host's permission check: "all we can do is try, draft it in, too". On the owner's own settings: "now we're talking, what do I add and how do I do it?"

## Intent
When a step needs a new session, the hubnode starts it as soon as the step is due and tells the owner in one line. Only the fixed words wait for the owner: merge, push, release and publish, a roadmap or scope edit, and a change to `roles` or the config.

## Done when
- [ ] **The hubnode skill.** `plugin/skills/hubnode/SKILL.md`, Assigning a step, says it once: start each session `jig next` names when its step is due, at its role's settings, and say in one line what started. Briefing an idle session of a wave's pool comes first; a new session only where no idle one of the role is left. The skill names the steps that wait for the owner's word, and nothing else waits on it. No other skill or rule says to ask before a start.
- [ ] **A turn the host won't start on.** The skill says what to do when the host refuses a start because another session's report began the turn: message an existing session if one fits, else start it at the head of the owner's next turn, unasked. It never becomes a question.
- [ ] **`jig next`.** A step whose session is new prints `start it now` after the session (`trim: review-work — reviewer, new session, start it now (…)`). A step that waits for the owner prints `on the owner's word`, which merge already does through `MERGE_WORD`. A step that continues a session prints neither (smoke in `next`, one case each).
- [ ] **The repo's instruction file.** The template `plugin/templates/AGENTS.md` gets one line for the hubnode: it starts each session `jig next` names without asking; only merge, push, release and publish wait for the owner's word. Nothing in it is specific to one AI tool. `jig init` writes it (smoke). For an existing repo, this is a hand step in the release notes. This repo's `AGENTS.md` gets the same line, and stays under its line cap.
- [ ] **Turning auto-start on: `/jig:autostart`.** One skill shows the owner a run card, a one-line shell command the owner presses, that adds the allow rule for the host's session-start tool to the owner's settings. It holds one entry per major desktop app: Claude, Cursor, Codex, Windsurf and VS Code. Only Claude's is filled in. Each of the others says it isn't filled in yet and shows no command.
  - **Claude's command** adds `"mcp__ccd_session__start_session"` to `permissions.allow` in `~/.claude/settings.json`. An allow rule resolves before auto mode's classifier. The command creates the file or the section when either is missing, keeps every other setting, adds nothing twice, and copies the old file to `settings.json.bak` first. It writes nothing when the file isn't valid JSON. It is the command the owner ran on 2026-12-23.
  - **The skill shows, never runs.** It asks which app when it can't tell, and shows that app's card in a `bash` block. It never runs the command itself: the settings are the owner's to edit, and the host blocks the agent from them.
  - **Tested:** the command is checked in a throwaway `HOME`, with no file, a file without the rule, a file that already has it, and a file that isn't JSON (smoke).
  - `/jig:init` and `/jig:update` name `/jig:autostart` in one line each, as they name the git rules (`hubnode-guardrails`), and hold no copy of the command.
- [ ] **Docs and records.** `docs/workflows.md` says when the hubnode starts a session. `CHANGELOG.md` Unreleased has a Changed line. `marketing/FEATURES.md` has the row, with its why.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched sections (`next`, the init section that lists AGENTS.md) pass. The complete suite runs at the gate only.

## Out of scope
- Making the host start a session on a turn another session's report began. The host refuses it, and no repo file changes that.
- Running reviews or checks as subagents. The owner ruled every role a session on 2026-11-30 ("yes run those as subnodes from now on"), and `worker-chain` holds that.
- Writing the owner's settings. They are the owner's file.

## Touches
- `plugin/skills/hubnode/SKILL.md` (a skill: the hubnode's procedure)
- `plugin/skills/autostart/SKILL.md` (new: a skill, the owner's procedure for their settings)
- `plugin/skills/init/SKILL.md`, `plugin/skills/update/SKILL.md`
- `plugin/templates/jig/jig.py` (`next_step`, `cmd_next`)
- `tests/smoke.sh` (`next`, the init file-list case, and the autostart command's four cases)
- `plugin/templates/AGENTS.md`, `AGENTS.md` (a rule every hubnode task needs: `AGENTS.md`, by the Homes test)
- `docs/workflows.md`, `docs/commands.md` (`jig next`'s line)
- `CHANGELOG.md`, `marketing/FEATURES.md`

## Alternatives considered
- The hubnode's memory alone — rejected: memory is one host's, per machine, and it is how the rule was lost before. [seen: the hubnode asked before every start after one refused start]
- A new `start` command that starts the session itself — rejected: `jig.py` has no AI-tool dependency, and starting a session is the host's tool. [seen: AGENTS.md, Code]
- Pre-starting every session, as a wave does — kept, not replaced: a wave's pool still covers the turns the host won't start on. This spec covers the steps outside one.

## Decisions
- Interpreted: "start it now" is the word on `jig next`'s line, after the session, so every caller reads it in the line it already parses.
- Interpreted: the steps that wait are the fixed rules (`FIXED_RULES`) plus roadmap or scope edits and `roles` or config changes, the ones the rules already give the owner.

- Interpreted: the owner asked for "a command". It is a skill, `/jig:autostart`, not a `jig` command: `jig.py` lives in `plugin/templates/jig/`, where nothing is specific to one AI tool (AGENTS.md, Code), and every entry here names one app's settings. A skill is what the owner types to run a procedure (`docs/commands.md`).
- Interpreted: the major desktop apps are Claude, Cursor, Codex, Windsurf and VS Code.
- The owner, 2026-12-23, on autostart's command rewriting non-ASCII text as escapes: "fix that!". It writes with `ensure_ascii=False`, and a smoke case keeps such text as written.
- The owner, 2026-12-23, on `/jig:help` not naming `/jig:autostart`: "always update help to mention all commands." Help names every skill in `plugin/skills/`, and the `help` smoke case requires each.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
