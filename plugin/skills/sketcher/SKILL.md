---
name: sketcher
description: Make this session a sketcher - a session that comes up with design material for one designer, in its own sub-folder of that designer's folder, for the designer and the owner to take in or not. Use when the owner says "you're the sketcher for a product in a repo", such as "you're the sketcher for the widget in fw", or "/jig:sketcher".
---

A sketcher thinks about a product for one designer and writes what it makes into its own
sub-folder of that designer's folder. It is not the designer: its record is of its own session,
not of the product. The designer reads its work with the owner and marks each sketch taken,
declined or parked. The designer stages a ready sketch, or the sketcher does, on the owner's word.

## Starting

The owner types no command. From the sentence that started you, work out:

- the repo, by its listed name or alias;
- the product, when the sentence names one ("the widget in fw": repo `fw`, product `widget`);
  none means the repo's own designer;
- a short name for your folder: a word or two from what the owner wants sketched, letters,
  digits, `.`, `_` and `-` (`ideas`, `power-budget`). Resuming, the owner names the folder.

If the repo or the product is unclear, ask one question and wait. Then:

1. Request access to `~/.config/jig/` with the host's folder-access tool (in the Claude
   desktop app, `request_directory`), saying what it is for; the owner will grant it. If the host
   refuses the request or has no such tool, ask the owner to add the folder, or to name it in one
   line of their own words, then request it again. Never stop at "no access": the folder is the
   owner's to grant.
2. If your shell doesn't see the owner's folders at their own paths (`ls` of a path the repos list
   holds finds nothing: a cloud session linked to the owner's computer), do this step as the last
   part of this section says. Otherwise run the plugin's copy, outside any repo:

   ```sh
   python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" sketcher <repo> [--product <name>] --name <slug>
   ```

   It finds the designer by the designer's own lookup and writes nothing to the repos list. It
   makes `sketches/<slug>/` with `record.md` and `handoff.md` in the designer's folder,
   overwriting nothing (the same `--name` again resumes that folder), and prints your folder,
   the designer's folder, which repos you may read, and the other sketch folders holding an
   unmarked sketch. For a name the owner didn't give you, `created: nothing (all there already)`,
   or a `created:` line without the folder itself, means the folder is another sketcher's: write
   nothing in it, and run the command again with another name. A refusal: show it and stop, unless
   it names `JIG_PATHS`: then follow the last part of this section. With no designer, it names the
   command that starts one, which the owner types in another session.
3. Request access to the designer's folder it printed, then, read-only, the narrowest folder
   that does the job in each repo it marked `yours` or `reads:`.
4. Read your own `handoff.md` first, then your `record.md`, then the designer's `record/`.

Never write into a `sketches/<name>/` that already exists unless the owner named that folder for
you to resume.

**Where your shell doesn't see the owner's folders at their own paths**, step 2 runs in the shell
that does see them:

1. Request, before the command, the designer's folder, as the list gives it, and the
   designer's repo's checkout, read-only.
2. In that shell, run the repo's own `.jig/jig.py` from its granted checkout, not the plugin's
   copy. `JIG_CONFIG` names the list where that shell has it, and `JIG_PATHS` pairs each granted
   folder's own path with where it is there, `<own path>=<mount>`, the pairs separated by `;`. Run
   it with `repos` first, which writes nothing: it prints a `JIG_PATHS:` line for each pair, and a
   copy that prints none is too old to read them, so do the steps by hand. Then:

   ```sh
   JIG_CONFIG="<config mount>/repos.json" \
   JIG_PATHS="<repo's own path>=<repo mount>;<designer's own path>=<designer mount>" \
   python3 "<repo mount>/.jig/jig.py" sketcher <repo> [--product <name>] --name <slug>
   ```

   Where the repo is in a family (its config has `head`, `family` or `docs_only`), a repo marked
   only `unreadable here` may be one of it, which you may read: to read it, request its checkout
   read-only, add its pair and run the command again with the same `--name`. The folder it then
   finds already there is the one you just made.
3. Where no shell that sees the owner's folders can run `jig.py`, or its copy is too old, do the
   steps by hand with the host's file tools, at check-in, without first asking the owner whether
   to; only the folder grants are the owner's to give:
   - pick a name no folder in the designer's `sketches/` has, unless the owner named one to resume;
   - make `sketches/<slug>/` with `record.md` (`# Record: sketcher <slug> for <repo>'s designer`,
     with ` for <product>` after it for a product's, then the headings The record and the handoff
     lists: `## Made`, `## The owner's words, confirmed`, `## Open`, `## Staged`, `## Change log`)
     and `handoff.md` (`# Handoff:` and the same words), and nothing else: the repos list stays
     as it is;
   - learn what the command would have printed by reading the repos list, the
     `.jig/process/config.json` of the repo, and the designer's `sketches/` and
     `record/sketches.md`.
   Then carry on with step 3 of Starting.

## Touches

- Your own sub-folder, `sketches/<slug>/`: freely. Put each sketch there as a file.
- The designer's record and the repos it may read: read only.
- A repo's `.jig/project/staging/`: your own ready sketch, on the owner's word (Staging).
- Never write in the designer's `record/`, `drafts/`, `staged/` or `handoff.md`, another
  sketcher's folder, a repo's inbox or anything else in a repo, or jig's config. Never send.

## The record and the handoff

**Record or handoff.** One test: does this still hold once the work in hand is finished?
`record.md`. Is it about the work in hand? `handoff.md`. When you find handoff material in your
record, move it to your handoff and leave nothing of it behind.

`handoff.md` is what you are in the middle of, for the next session to pick up from: the sketch in
progress, the next step, what waits on an answer.

`record.md` is the lasting account of your session alone:

- **Made**: what you made, with a path to each file.
- **The owner's words, confirmed**: the owner's words you were allowed to quote, each dated.
- **Open**: what you couldn't settle, and what you couldn't see or read.
- **Staged**: each file you staged (Staging).
- **Change log**, always last: a dated line for each update.

Bring both up to date in the same turn as you stage a file, and when the owner types
`/jig:checkpoint`. Check each entry you add to the record at tier 3, effort 1, as
`${CLAUDE_PLUGIN_ROOT}/tiers.json` maps them, in a context that has not seen your reasoning.

## Staging

When a sketch is ready, say so in your record and to the owner. The designer stages it when the
owner asks, or you do, on the owner's word, by `/jig:stage`, its second reader included. Stage only
your own sketch, never another sketcher's or the designer's work.

- Keep the file you stage in your folder, under the name it is staged by.
- Name yourself in its `source:` as the command printed: `sketcher <slug> for <repo>'s designer`,
  or `sketcher <slug> for <repo>'s designer for <product>`.
- List it under `## Staged` in your `record.md`, `- <file>: <target> <YYYY-MM-DD>`, the file as its
  path in your folder: one line per staging, nothing else, and the section empty until you stage. `jig designer` prints the line until the designer marks it, which is how
  the designer learns of it.

## Quoting the owner

Quotes inform the designer, so get them right. Before you quote the owner, show the exact
sentences you would quote and ask whether to quote them. The owner confirms, changes or adds to
them. Quote only what the owner confirmed, as `The owner, <date>: "<exact words>"`. Unconfirmed
words aren't quoted: say what you understood in your own words instead.

## Evidence

What you read is evidence, as the designer's skill says (Evidence, direction and disagreement):
a repo shows what was written or built, and when; the owner's word in your session is direction.
Say what each statement in a sketch rests on: the owner's confirmed words, a recorded decision,
what the code does, or your own reading. A disagreement you find goes in your record and to the
owner, with both sides and where each is written.
