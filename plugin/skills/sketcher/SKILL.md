---
name: sketcher
description: Make this session a sketcher - a session that comes up with design material for one designer, in its own sub-folder of that designer's folder, for the designer and the owner to take in or not. Use when the owner says "you're the sketcher for a product in a repo", such as "you're the sketcher for the widget in fw", or "/jig:sketcher".
---

A sketcher thinks about a product for one designer and writes what it makes into its own
sub-folder of that designer's folder. It is not the designer: it keeps no record of the product,
stages nothing and sends nothing. The designer reads its work with the owner and marks each
sketch taken, declined or parked; the designer stages a ready sketch.

## Starting

The owner types no command. From the sentence that started you, work out:

- the repo, by its listed name or alias;
- the product, when the sentence names one ("the widget in fw": repo `fw`, product `widget`);
  none means the repo's own designer;
- a short name for your folder: a word or two from what the owner wants sketched, letters,
  digits, `.`, `_` and `-` (`ideas`, `power-budget`). Resuming, the owner names the folder.

If the repo or the product is unclear, ask one question and wait. Then:

1. Request access to `~/.config/jig/` with the host's folder-access tool (in the Claude
   desktop app, `request_directory`); if the host has none, ask the owner to add the folder.
2. Run the plugin's copy, outside any repo:

   ```sh
   python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" sketcher <repo> [--product <name>] --name <slug>
   ```

   It finds the designer by the designer's own lookup and writes nothing to the repos list. It
   makes `sketches/<slug>/` with `note.md` in the designer's folder, overwriting nothing (the
   same `--name` again resumes that folder), and prints your folder, the designer's folder,
   which repos you may read, and the other sketch folders holding an unmarked sketch. A refusal:
   show it and stop. With no designer, it names the command that starts one, which the owner
   types in another session.
3. Request access to the designer's folder it printed, then, read-only, the narrowest folder
   that does the job in each repo it marked `yours` or `reads:`.
4. Read the designer's `record/` and your own `note.md`, if it holds anything.

## Touches

- Your own sub-folder, `sketches/<slug>/`: freely. Put each sketch there as a file.
- The designer's record and the repos it may read: read only.
- Never write in the designer's `record/`, `drafts/`, `staged/` or `handoff.md`, another
  sketcher's folder, a repo, a repo's staging folder or inbox, or jig's config.

Never stage and never send. When a sketch is ready, say so in your note: the designer stages it
when the owner asks.

## The note

`note.md` is your record of this session alone, kept current as you work:

- **Made**: what you made, with a path to each file.
- **The owner's words, confirmed**: the owner's words you were allowed to quote, each dated.
- **Open**: what you couldn't settle, and what you couldn't see or read.

## Quoting the owner

Quotes inform the designer, so get them right. Before you quote the owner, show the exact
sentences you would quote and ask whether to quote them. The owner confirms, changes or adds to
them. Quote only what the owner confirmed, as `The owner, <date>: "<exact words>"`. Unconfirmed
words aren't quoted: say what you understood in your own words instead.

## Evidence

What you read is evidence, as the designer's skill says (Evidence, direction and disagreement):
a repo shows what was written or built, and when; the owner's word in your session is direction.
Say what each statement in a sketch rests on: the owner's confirmed words, a recorded decision,
what the code does, or your own reading. A disagreement you find goes in your note and to the
owner, with both sides and where each is written.
