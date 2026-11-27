# help: `/jig:help` guides a person through the few commands they type

Source: The owner (owner), 2026-11-27, in jig's hubnode session: "How many of these are actually entered by the user in the frequent every day working of a jig repo? I know I use init and hubnode, update. But I think pretty much all the rest are interpretted by the hubnode just from me talking to it. I'd like to create a help command like jig/help that would guide a user through the ones they need to actually know". Then, on the hubnode's outline (the slash commands by when they're needed, "everything else, just say it" with phrases, and the repo's state with the one command it needs now): "Agreed on what /jig:help would do. Spec it."

## Intent
A person who types `/jig:help` learns, in one screen, the slash commands they type themselves,
when each is needed, that everything else is said to the hubnode, and what this repo needs from
them right now.

## Done when
- [ ] `/jig:help` is a skill in `plugin/skills/help/`, which a person or an agent asked "how do I
  use jig" can start. It runs no command that changes anything.
- [ ] **The repo's state first, in one line.** In a jig repo it reads `jig status`, the plugin's
  update dry run and `jig staging`, and names the one command the repo needs now, or none:
  behind the plugin → `/jig:update`; files staged → `/jig:rig`; otherwise "nothing waiting:
  say what you want to build". Outside a jig repo: `/jig:init`, or `/jig:adopt` for a repo with a
  shape of its own, as `/jig:init` decides it; `/jig:designer` to design a product from a chat.
- [ ] **The commands a person types, grouped by when:**
  - every session: `/jig:hubnode`;
  - most days: `/jig:rig`;
  - after a plugin update: `/jig:update`;
  - when jig misbehaves: `/jig:feedback`;
  - across repos: `/jig:relay`, `/jig:send`;
  - designing outside a repo: `/jig:designer`;
  - releasing: `/jig:release`;
  - once per repo: `/jig:init` or `/jig:adopt`, `/jig:repos`;
  - rarely: `/jig:redocument`.
  Each with one line on what it does.
- [ ] **"Everything else, just say it"**: six to ten phrases a person says to the hubnode, each with
  what it does (for example "spec X", "open a job for X", "what's next?", "gate it", "merge it",
  "push", "release"), and a line that the hubnode runs every `jig` command and the role skills
  from those words.
- [ ] Pointers last: `docs/commands.md` for every skill and command, `jig -h` in a terminal.
- [ ] **It can't drift.** A smoke case lists the skills only a person may start
  (`disable-model-invocation: true`) plus `hubnode` and `rig`, and fails if `/jig:help` misses
  one or names a skill that doesn't exist.
- [ ] `docs/commands.md` lists `/jig:help`; `README.md`'s first job mentions it once; the
  marketing features list has its row; `.jig/decisions.md` Unreleased has an Added line.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass.

## Out of scope
- A `jig help` command in `jig.py`: the checker stays free of the plugin's slash commands, and
  `jig -h` is its help.
- Help for each `jig` command: `jig <command> -h` and `docs/commands.md` hold it.

## Touches
- `plugin/skills/help/SKILL.md` (new)
- `tests/smoke.sh`
- `docs/commands.md`, `README.md`
- `.jig/decisions.md`
- `marketing/FEATURES.md` (untracked here; its row before the feature)

## Alternatives considered
- A `jig help` command in `jig.py`: rejected, because the commands a person types are the
  plugin's slash commands, and `jig.py` names nothing Claude-specific (AGENTS.md). [seen:
  AGENTS.md, Code]
- A static list in the README: rejected, because it can't read the repo's state and say the one
  command it needs now, which the owner agreed is part of what help does. [seen: the owner's
  "Agreed on what /jig:help would do"]

## Decisions
- Interpreted: the list of commands a person types is the skills marked
  `disable-model-invocation: true`, plus `hubnode` (started by the person, or by the session-start
  line) and `rig` (run only when invoked by name).

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
