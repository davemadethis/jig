# Handoff: skills-ship-in-plugin

Commit: d564ed780286a9d192f4af136fd9de19f9697603
Date: 2026-12-26
Spec: .jig/project/specs/skills-ship-in-plugin.md
Id: 01MA26XHVZPC4BE09ARF73ANCN
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
The database and ESP-IDF skills load from the plugin, as `/jig:database` and `/jig:esp-idf`. `init`,
`update` and `hardware` copy no skill. A repo that customizes one keeps its copy in
`.claude/skills/<name>/`: the shipped skill sends a reader there, and `/jig:update` compares the two
and asks. No line of `jig.py` changed.

Interpreted, on the hubnode's word:
- Interpreted: the shipped skill's opening line tells whoever copies it to leave that line out, and `/jig:update` ignores it on both sides when comparing. Without this a copy would point at itself, and a copy without the line could never count as identical.
- Interpreted: `plugin/templates/jig/process/templates/hardware.md` isn't in the spec's Touches; the Done when item "No page or skill says one is installed" needs it, since its Skills comment said a listed skill is installed into the repo. The hubnode shared it.

One word of the database skill's text changed: `char1`..`bool5` are "empty typed slots". The commit hook refuses the word that stood there. The meaning is the same.

## Done-when evidence
- Both skills in `plugin/skills/`, `plugin/templates/skills/` gone: `git show --stat -M df07fe28` shows the two renames.
- Each description says which repos it is for: line 3 of each `SKILL.md`. The text limits it; whether a host loads it elsewhere was not tried.
- `init`, `update` and `hardware` copy no skill; the board page lists fits by name; the Install step and the Install skills only section are gone: `plugin/skills/hardware/SKILL.md` steps 4 and 5, `plugin/skills/init/SKILL.md` steps 1 and 5, `plugin/skills/update/SKILL.md`, After `--apply`, step 2.
- A repo's own copy wins: the opening line of each skill, and the two smoke lines below.
- `/jig:update` compares, shows, asks, lists an identical copy, changes only on a yes: `plugin/skills/update/SKILL.md`, "The repo's copies of jig's skills". Read, not run in a repo that holds a copy.
- Help, commands and the rule on what a skill is: `/jig:help` part 3; `docs/commands.md`, a line and an inventory row for each, and "What is a command, a flag, a skill".
- `docs/data.md` adoption step 2 and `rules-data.md` say the skill ships with jig. A search of `plugin/`, `docs/`, `README.md` and `AGENTS.md` for text saying a skill is installed or copied into a repo found no other.
- Smoke: the lines below.
- `CHANGELOG.md` has its line under Unreleased. The `marketing/FEATURES.md` rows are with the hubnode, who puts them in at the merge.
- Test sections run: `staging`, `help`, `hardware`, `data`, `designer`, `glossary_form`.
- Not run: `update`, `folders` and `feedback`, which the systems map also lists for the commands docs, and the complete suite, which is the gate's.

```
$ python3 .jig/jig.py queue -- .jig/process/scripts/check.sh      (at d564ed78; it runs the plugin validator and prints nothing when it passes)
check rc 0
$ python3 .jig/jig.py queue -- bash tests/smoke.sh staging help hardware data designer glossary_form      (286 PASS, 0 FAIL; run on ff410cdf, which differs from d564ed78 by the one comment in hardware.md; this job's lines)
PASS  plugin: no skill description holds angle brackets (the desktop app reads them as XML tags)
PASS  plugin: no skill or template names templates/skills: the skills load from the plugin
PASS  plugin: the database skill opens by sending a reader to the repo's own copy
PASS  plugin: the esp-idf skill opens by sending a reader to the repo's own copy
PASS  help: /jig:help names every skill the plugin ships, and none that doesn't exist
rc 0
$ python3 .jig/jig.py queue -- bash tests/smoke.sh hardware      (at d564ed78; 40 PASS, 0 FAIL)
rc 0
```

The angle-bracket check fails on a bad description in either moved skill. Its grep, on a scratch copy
of `plugin/skills` with `<repo>` put in both descriptions, then on the real tree; the test fails when
grep finds a file:

```
$ grep -lE '^description:.*[<>]' <copy>/skills/*/SKILL.md; echo $?
<copy>/skills/database/SKILL.md
<copy>/skills/esp-idf/SKILL.md
0
$ grep -lE '^description:.*[<>]' plugin/skills/*/SKILL.md; echo $?
1
```

Changed tests:
- `staging`, the angle-bracket check: the path `plugin/templates/skills/*/SKILL.md` goes with the folder (the spec's Done when, Smoke). Left in, grep exits 2 for the missing path even when it finds a bad description, and the test would read that as a pass.
- `designer` and `glossary_form`: 15 lines give a made-up product another name, `sprocket`, on the owner's word of 2026-12-24, passed on in the kickoff. No test's meaning changed.
- New in `staging`: the three `plugin:` lines above that name `templates/skills` and the two skills.

## Review
Round 1, review-work bbb1cf91..df07fe28: 2 blocking, 3 should-fix, 1 optional; taken: 2 blocking, 3 should-fix, 1 optional; deferred: 0.
- Blocking: the board page template said a listed skill is installed into the repo. It no longer does (d564ed78).
- Blocking: `docs/data.md` said there is nothing to copy, a leftover not. Cut (ff410cdf).
- Should-fix: `/jig:update` would have compared a repo's own skill that shares any jig skill's name. It compares only the skills that open with the line about a repo's copy (ff410cdf).
- Should-fix: the opening line was ignored on jig's side only. It is ignored on both, and a copy that kept it is offered its removal (ff410cdf).
- Should-fix: `docs/commands.md` said "without its first line". It names the line, in a bullet of its own (ff410cdf).
- Optional: say in this note that one word of the database skill changed. Said under Built.

Round 2, review-change df07fe28..d564ed78: 0 blocking, 1 should-fix, 0 optional; taken: 0; deferred: 0.
- Should-fix, the hubnode's, on trunk: the two `plugin/templates/skills` globs in the systems map. The hubnode has agreed to edit both at the merge (Left).

## Fold-in
- [x] docs/commands.md — updated: the hardware line and row, a line and a row for each skill, how a repo keeps its own version, and that a skill can be knowledge
- [x] docs/data.md — updated: adoption step 2 says the skill ships with jig

## Shared files changed
- `tests/smoke.sh`: the three new lines, the angle-bracket check's path, and the renamed product.
- `docs/commands.md`: this job's lines and rows only.
- `CHANGELOG.md`: one line under Unreleased, Changed.
- `plugin/skills/help/SKILL.md`: one item in part 3.
- `plugin/templates/jig/process/templates/hardware.md`: one comment, shared by the hubnode.

## Test by hand
In a repo with a copy of the database skill in `.claude/skills/database/`, run `/jig:update`: it shows
how the copy differs from jig's and asks about each difference. Delete the copy, and a task that
changes a table loads `/jig:database`.

## Left
For the hubnode, on trunk at the merge, in `.jig/process/systems.json`: drop
`plugin/templates/skills/**` from `commands`, and make `plugin/templates/skills/database/**` in `data`
read `plugin/skills/database/**`. And the `marketing/FEATURES.md` rows. Nothing else.
