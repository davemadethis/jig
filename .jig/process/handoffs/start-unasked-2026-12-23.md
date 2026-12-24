# Handoff: start-unasked

Commit: ed25fd8077cf289c62633985d2cb8147f0228dfc
Date: 2026-12-23
Spec: .jig/project/specs/start-unasked.md
Id: 01MAHGMPAYEZ88X36QZQXGR4NA
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-5 at medium

## Built
- `jig next` ends a new session's line with `start it now` (one helper, `next_line`, for `jig next` and rig's Running list). A step waiting for the owner already says `on the owner's word`; a continued session prints neither.
- The hubnode skill, Assigning a step: start each session `jig next` names when its step is due, without asking, and say in one line what started; an idle session of a wave's pool comes first. Only merge, push, release and publish, a wave's start, a roadmap or scope edit, and a `roles` or config change wait for the owner. A start the host refuses goes to a session that fits, or to the head of the owner's next turn; it never becomes a question.
- One line saying the same in `plugin/templates/AGENTS.md` and this repo's `AGENTS.md`.
- New `/jig:autostart`: one entry per desktop app (Claude, Cursor, Codex, Windsurf, VS Code). Claude's shows a one-line command that adds the session-start tool to `permissions.allow` in `~/.claude/settings.json`; the others say they aren't filled in yet. The skill shows the command and never runs it.
- `/jig:init` and `/jig:update` name `/jig:autostart` in one step each. `/jig:help` names every skill the plugin ships, each by what starts it.
- `docs/workflows.md` and `docs/commands.md` say when the hubnode starts a session; `CHANGELOG.md` Unreleased has the Changed line.

## Done-when evidence
- The hubnode skill: `plugin/skills/hubnode/SKILL.md`, Assigning a step, holds the start rule, the list of steps that wait for the owner, and the refused-turn sentence. It was read in review-work and two review-changes, and no other skill or rule says to ask before a start of a step `jig next` names (the coordinator and two-machine offers were left out on the hubnode's ruling).
- `jig next`: `python3 .jig/jig.py queue -- bash tests/smoke.sh next` → `PASS  next: an opened job with no commits is work, in a new session the hubnode starts now`, `PASS  next: a clean review is the handoff, in the worker's session, with no start word`, `PASS  next: a gated job is the merge, on the owner's word, with no start word`.
- The instruction file: `bash tests/smoke.sh rules` → `PASS  init: AGENTS.md has the hubnode's line: it starts each session jig next names without asking` (62 PASS, 0 FAIL). `check.sh` passes the 40-line cap.
- `/jig:autostart`: `bash tests/smoke.sh autostart` → 6 PASS, 0 FAIL: one Claude command and no other; no file; a file without the rule (other settings kept, backed up first); text outside ASCII kept as written; a file with the rule (unchanged, no backup); a file that isn't JSON (fails, nothing written). Each runs in a throwaway HOME.
- `/jig:init` and `/jig:update`: one step each naming `/jig:autostart`, holding no copy of the command.
- Docs and records: `docs/workflows.md` Next step, `docs/commands.md`, `CHANGELOG.md` Unreleased Changed. The FEATURES row was added on trunk by the hubnode.
- `/jig:help`: `bash tests/smoke.sh help` → `PASS  help: /jig:help names every skill the plugin ships, and none that doesn't exist` (8 PASS, 0 FAIL).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0 at 66922175. `claude plugin validate ./plugin` → ✔ Validation passed.
- Sections run: rules, next, autostart, help, systems, worktrees, rig, stubnode (the last four hold `jig next` lines whose expected text changed): 323 PASS, 0 FAIL at 4453fe8c; rules, autostart and help again at each later round.

## Review
- Round 1, review-work 4453fe8c: 0 blocking; taken: 1 should-fix (a wave's start waits for the owner too), 1 optional (the instruction files' line gives the same list); the other 2 optionals (autostart's ascii escapes, help not naming /jig:autostart) went to the deferred file, then the owner took both back into the job ("fix that!"; "always update help to mention all commands."); deferred: 0
- Round 2, review-change 4453fe8c..111f8659: 0 blocking; taken: 1 should-fix (help's section 3 said the hubnode starts skills it doesn't), 1 optional (an unused `typed` set in the help case); deferred: 0
- Round 3, review-change 111f8659..dacaf0e3: 0 blocking; taken: 1 should-fix (help's coordinator line said where it runs wrongly); deferred: 0
- Round 4, light review-change dacaf0e3..66922175 (the owner: "Yes, light reviews"): 0 blocking; 2 optional notes, both needing no change; deferred: 0

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated   (6 files)
- [x] docs/data.md — no change because its sentences on jig.py and smoke.sh are about the database rules and /jig:update's database step, which this leaves alone   (1 file)
- [x] docs/hooks.md — no change because it describes the git hooks, and this changes no hook   (1 file)
- [x] docs/jobs.md — no change because none of its sentences says what `jig next` prints or that the hubnode asks before a start   (1 file)
- [x] docs/metarepos.md — no change because none of its sentences covers `jig next`, a session start or /jig:help   (1 file)
- [x] docs/records.md — no change because its instruction-file sentences (under 40 lines, rules every task needs) still hold with the one added line   (2 files)
- [x] docs/workflows.md — updated   (2 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: `next_line`, used by `cmd_next` and rig's Running list, the one place `jig next`'s line is built.
- `plugin/skills/hubnode/SKILL.md`: Assigning a step and the wave sentence only.
- `tests/smoke.sh`: the `next` expectations (and the same line in systems, worktrees, rig and stubnode), one init case in `rules`, the `help` case's skill set, and a new `autostart` section added to `UNITS`.
- `CHANGELOG.md`: one line under Unreleased, Changed.
- `plugin/skills/autostart/SKILL.md`: new.
- `plugin/skills/help/SKILL.md`: names every skill, on the owner's word in round 1.

## Test by hand
- In the Claude desktop app, type `/jig:autostart`: it shows Claude's command in a `bash` block and runs nothing. Run the command yourself, then start a job: the hubnode's next session start should go through with no permission prompt.
- Open a job and run `python3 .jig/jig.py next`: the line ends `new session, start it now (Job)`, and the hubnode starts the worker without asking.

## Left
- Nothing in the spec. For an existing repo, copying the hubnode's line into its instruction file is a hand step for the release notes.
