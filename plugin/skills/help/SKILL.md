---
name: help
description: Guide a person through the jig commands they type themselves, grouped by when each is needed, the phrases that do everything else, and the one command this repo needs now. Use on "/jig:help", or when asked "how do I use jig" or "which jig commands do I need". Reads only; changes nothing.
---

Most of jig runs from what you say to the hubnode. Only a few commands are typed by hand.
This skill names those few, and says which one the repo needs right now. It reads; it runs no
command that changes anything, and starts no other skill.

Answer in four parts, in this order, and keep each short.

## 1. Now: one line

In a jig repo (a `.jig/` folder at the repo's top), read three things, each read-only:

```sh
python3 .jig/jig.py status
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" update
python3 .jig/jig.py staging
```

The second is the plugin's update dry run: it changes nothing. Then say the one command the
repo needs now, first match wins:

- the dry run prints anything but "up to date" and `warning:` lines (a plan, a refusal, or
  "up to date" followed by approved moves or "Run again with --apply"): **`/jig:update`**, it
  has something to carry out. Warnings alone are standing ones an update won't clear: they
  don't send the owner there;
- `jig staging` lists a staged file: **`/jig:rig`**, to land or drop it;
- otherwise: **nothing waiting: say what you want to build.**

Outside a jig repo: **`/jig:init`** to set jig up here, or **`/jig:adopt`** when the repo has a
shape of its own, as `/jig:init` decides it (real content in `AGENTS.md` or `CLAUDE.md`, its
own hooks or coordination, many markdown files). With no repo at all, to design a product from
a chat: **`/jig:designer <repo>`**, or **`/jig:designer <repo> --product <name>`** for one thing
designed in it.

## 2. The commands you type, by when

- **Every session:** `/jig:hubnode`: makes the session the hubnode, the one you talk to. The
  session-start line asks for it where there is work.
- **Most days:** `/jig:rig`: what can start, what waits, and one batch of decisions for you.
  `/jig:decide` draws every decision open for you, and every held one, as one card.
- **When a session hands you several steps:** `/jig:walkthrough` shows them one at a time, with a
  button for done and one for "it didn't work".
- **To start a wave:** `/jig:wave`: one card with its plan, what would collide and how many
  sessions it takes, without the rig's other questions. It starts on your yes.
- **After a plugin update:** `/jig:update`: brings the repo's copy of jig up to the plugin, a
  dry run first.
- **When jig misbehaves:** `/jig:feedback`: reports a bug in jig itself, without patching your
  copy.
- **Across repos:** `/jig:relay <repo> <text>` marks pasted text as that repo's hubnode
  talking; `/jig:send` sends your reply into its inbox. `/jig:introduce`, tagging the sessions
  this one should talk with: a hubnode and its family's coordinator then message each other
  directly. `/jig:coordinator` runs from the coordinator repo and settles a change that
  crosses a family's repos with each member's hubnode, through a subnode it keeps for that member.
- **Designing outside a repo:** `/jig:designer <repo> [--product <name>]`: makes a chat the
  designer for a repo of any kind, or for one product in it. To have a chat sketch for a
  designer, say "you're the sketcher for the widget in fw" in a chat of its own, or type
  `/jig:sketcher`. `/jig:checkpoint`, in either, saves where the chat stands: before a compaction,
  or a change of direction.
- **Stepping away:** `/jig:grant --for 4h` (or `--until`, `--wave`, `--scope`): lends your
  word to one node for that bound, never for push, release or publish.
- **To stop the permission prompt at each session start:** `/jig:autostart` shows the one-line
  command for your desktop app; you run it yourself.
- **Releasing:** `/jig:release`: builds and tags a version, the way this repo ships.
- **Once per repo:** `/jig:init` or `/jig:adopt` sets jig up; `/jig:repos` registers the repo
  by name, so other chats can find it. `/jig:usher` wires in optional modules (hosting, data,
  telemetry, secrets) from a template repo of your own, showing each command before it runs.

## 3. Everything else, just say it

Say it to the hubnode, in your own words. It runs every `jig` command and starts the other
skills from what you say:

- the roles, each in a session of its own: `/jig:drafter` writes specs, `/jig:investigator`
  finds a cause, `/jig:worker` builds, `/jig:reviewer` reviews, `/jig:checker` runs a gate's tests and the
  complete check, `/jig:publisher` exports a private repo's release; each session checks in
  with `/jig:subnode`;
- on "resolve staging", `/jig:stage` lands or drops each staged file; before a release,
  `/jig:retro` settles the deferred findings with you; on "survey the repo", `/jig:survey` takes
  a read-only inventory; when a board is ready to spec, `/jig:hardware` writes its page from the
  definition you give;
- two hold knowledge a task loads: `/jig:database` before a database change, in a repo whose
  config sets `data`, and `/jig:esp-idf` for firmware built with ESP-IDF;
- in the jig repo, on "fix the feedback", `/jig:fix` works through the reports other repos sent.

Or just say:

- "spec X": writes the spec for X before anything is built.
- "open a job for X": opens the job, its branch and worktree, and starts the worker.
- "what's next?": the repo's picture and each job's next step.
- "this is broken: …": an investigation of the cause before any fix.
- "gate it": the gate's checkout, the quick check and the tests the job touches.
- "merge it": merges a gated job, on your word or a live grant's.
- "push": pushes trunk, on your word.
- "release": releases, on your word.
- "show the roadmap": the roadmap as a chart.

## 4. More

- `docs/commands.md` in the jig repo lists every skill and every `jig` command.
- `python3 .jig/jig.py -h` in a terminal lists the checker's commands; `<command> -h` says one.
