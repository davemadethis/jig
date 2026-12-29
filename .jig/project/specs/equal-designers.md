---
id: 01MAXC6M26TCEW38BW30YRA0R7
target: jig
kind: feature-request
change: new
destination: .jig/project/specs/equal-designers.md
source: the owner, 2026-12-08 to 2026-12-27
---
# Equal designers: `/jig:designer` is the role, `/jig:sketch` saves an idea, `/jig:checkpoint` records what is settled

Source: the owner, 2026-12-26: "to `jig` to redesign of `/designer` and `/sketcher` : every session is on equal footing, each is a designer and it's action to record an idea is a sketch, saved in its own folder in the designer folder for the named repo. If there is no designer folder then the first sketch attempt makes that folder. The record becomes something the first designer writes and each sketcher appends to it, never rewriting."
Source: the owner, 2026-12-27, asked whether the two commands merge: "no I think they should be `/designer` for the role and `/sketch` for the action to record a sketch, which means any `/designer` could be the one to update a settled item on the record or to initiate the designer folder if there isn't one. I think the first `/designer` call for a repo should make the folder, when to update the record and how is the question"
Source: the owner, 2026-12-27, asked whether every sketch adds to the record or only what the owner settles: "only what settles makes sense but how will we track that across multiple designers?"
Source: the owner, 2026-12-27, asked whether any session may mark a sketch taken, declined or parked, on the owner's word: "yes on my word"
Source: the owner, 2026-12-27, on where the record lives: "we dont need it in a record folder if it's one file lol"
Source: the owner, 2026-12-28, on the handoff's shape: "give each designer session its own handoff file"
Source: the owner, 2026-12-28, on designers across repos: "make designers equal within one repo, and keep today's rule across repos"
Source: the owner, 2026-12-08, on `/checkpoint`: "That's fine have it run the check then ask me about the quotes before making the update to the record file." And: "Then the checkpoint command should also say to re-read the rules, I think that'd be sufficient". On staging: "Staging is a good automatic checkpoint, we dont need more than that. Manual will work better."
Source: the owner, 2026-12-09, on the handoff: "I want designers and sketchers to each keep a record and a handoff and that anything in the record that is really a handoff should move out of the record. this is to preserve context for sessions to pick up from the handoff." And: "I decided to keep the handoff and move the record's handoff information to the handoff instead."
Rests on: none

Build after `jig-modules`
Build after `tests-by-module`
Build after `skills-point-only`

## Intent
Every design session for a repo or product is a designer, none in charge. Each saves its ideas as sketches, keeps its own handoff, and adds what the owner settles to one shared record that nobody rewrites. The sketcher goes.

## The folder
At today's path, one per repo or product:

```
record.md                  the opening, then numbered, dated entries
sketches/<idea>/sketch.md  one idea, with any files it needs beside it
handoffs/<session>.md      one per session
staged/                    a copy of each file staged or sent
```

Once its opening is written, `record.md` changes only by `jig designer append`.

## Done when
`(request)` is a proposal the owner answered "yes please" to staging; every `Interpreted` names a line under Decisions.

**`jig designer`**
- [ ] `jig designer <repo>` makes `sketches/`, `handoffs/` and `staged/` where missing and overwrites nothing. `--product`, `--folder`, `--drop` and `JIG_PATHS` work as today (smoke). Source: the owner, 2026-12-27, "the first `/designer` call for a repo should make the folder"; Interpreted, carried over.
- [ ] `--session <name>` makes `handoffs/<name>.md`, or says it picked up the one there, changing nothing in it. Without it no handoff is made (smoke). Source: the owner, 2026-12-28; Interpreted, sessions.
- [ ] It prints the record's last entry number (0 for an opening with no entries), or that the opening is still to write; each sketch folder with a file no entry marks, and how many; and each handoff with the day it last changed (smoke). Source: (request); Interpreted, sessions and entries.
- [ ] `jig designer sketch <repo> [--product <name>] --name <idea>` makes `sketches/<idea>/sketch.md` and refuses a name already there, changing nothing. With no designer folder it is refused, naming `/jig:designer <repo>` (smoke). Source: the owner, 2026-12-26, "saved in its own folder"; Interpreted, command names and sketches.
- [ ] `jig designer append <repo> [--product <name>] --entry <file> --read <n>` adds the file's text at the end of `record.md` under the heading `## Entry <next number>, <YYYY-MM-DD>`, every byte above unchanged. `--read 0` is right for a record with no entries. It writes nothing and exits non-zero when the record holds an entry after `<n>` (it prints those entries), when there is no `record.md` (it says to write the opening), or when a mark names nothing under `sketches/`. Of two appends at once with the same `<n>`, one is refused (smoke). Source: the owner, 2026-12-26, "never rewriting"; (request); Interpreted, entries.
- [ ] A mark is an entry's line `- sketches/<idea>: taken`, `declined` or `parked`, with anything after it. It covers every file in the folder; a mark on one file covers that file (smoke). Source: Interpreted, marks.
- [ ] A folder still holding `record/`, `drafts/` or a top-level `handoff.md` is refused, changing nothing and printing the hand steps, by all of these but `--drop`: one refusal, one test (smoke). Source: Interpreted, the move.
- [ ] `jig sketcher`, the mark `staged by the sketcher`, the `## Staged` list and `record/sketches.md` are gone from the code, with no alias. Source: the owner, 2026-12-26, "each is a designer".

**The skills**
- [ ] `/jig:designer` says sessions on one repo or product are equal: each writes its own sketches and handoff and copies into `staged/`, and any of them may stage and send, or mark any sketch, only on the owner's word. Source: the owner, 2026-12-26 and 2026-12-27, "yes on my word"; Interpreted, carried over.
- [ ] Its Starting always passes `--session`. When the name was already there it runs again with another, unless the owner named that one to resume. It reads the handoff, then the record, and shows the owner the open sketches. Source: the owner, 2026-12-28; (request); Interpreted, sessions.
- [ ] The first session writes the opening by today's three steps for a new record, and writes `record.md` once, after the check's fixes. It saves the notes it wrote from as a sketch, which entry 1 marks `taken` on the owner's word. Source: the owner, 2026-12-26, "something the first designer writes"; (request); Interpreted, carried over and notes.
- [ ] The record-or-handoff test decides where new text goes. The designer and checkpoint skills no longer say to move handoff material out of the record. Source: the owner, 2026-12-26, "never rewriting"; Interpreted, record or handoff.
- [ ] The designer skill's by-hand steps, for a host that can't run jig, cover this folder, a sketch and an entry. For an entry: re-read the end of `record.md` just before adding, and add only at the end, under the heading `append` writes. Source: Interpreted, by hand.
- [ ] `/jig:sketch` replaces `plugin/skills/sketcher/`. The owner types it, or the session starts it when the owner asks in words to save or sketch an idea, never unasked. In a session that isn't a designer yet, it confirms the repo with the owner, asking for it if none was named, before it does `/jig:designer`'s Starting. It adds nothing to the record. It shows the owner the sentences it would quote and quotes only what the owner confirms. Source: the owner, 2026-12-27, "the action to record a sketch"; (request); Interpreted, who starts a sketch, carried over and quotes.
- [ ] `/jig:checkpoint`, in this order: re-reads the designer's rules; reads the entries added since this session last read the record, and takes any that contradicts what it would add to the owner, both shown; drafts the entry; runs the record's check on the draft and fixes what it finds; asks the owner about the sentences it would quote and waits; appends, going back to the second step if `append` refuses for new entries; brings its own handoff up to date. With nothing newly settled it only does the handoff. It keeps the owner's sentence "When deciding what to add, consider what would've been added if that context existed when the record was initially written". Source: the owner, 2026-12-08; (request); Interpreted, the handoff and the checkpoint's wording.
- [ ] An entry holds the owner's words, the marks of the sketches it settles, and the number of any entry, or the name of any section, it replaces. The entries are the change log. Source: (request).
- [ ] Staging saves an entry by the same steps, for what was staged only, and so does sending. The designer skill says so, and the stage skill points there. Source: the owner, 2026-12-08, "Staging is a good automatic checkpoint"; (request); Interpreted, carried over.
- [ ] Across repos nothing changes: a pararepo designer's word stands over a metarepo designer's on a product or repo ruling, and names in `source:` and `from:` are as today. Source: the owner, 2026-12-28.

**Everywhere else**
- [ ] Every place under Touches says the above, and `git grep -niE "sketcher|record/|drafts/" -- plugin docs README.md tests` finds only the refusal with its hand steps, and its test. Source: `docs/commands.md`, "an old name is deleted, never kept as an alias".
- [ ] `CHANGELOG.md` (Unreleased) carries a **Breaking** line with the hand steps, and the handoff report carries the `marketing/FEATURES.md` rows to change. Source: Interpreted, the move.
- [ ] `check.sh` passes, and the test files for designers, stored paths, staging and help. Source: `AGENTS.md`, Workflow.

**The hand steps**, once per folder, by a designer session on the owner's word:
1. Set `record/sketches.md` aside, outside the folder.
2. Move each line of the record's main file that is about the work in hand to `handoff.md`, then make the main file `record.md`: it is the opening.
3. Move the rest of `record/`, and `drafts/`, into folders under `sketches/`. The `sketches/<slug>/` folders already there stay as they are.
4. Move `handoff.md` to `handoffs/<name>.md`, and so the handoff of a sketcher still at work, which carries on as a designer.
5. Check nothing is lost, then delete the emptied `record/` and `drafts/`.
6. Write entry 1 with `jig designer append … --read 0`, marking only files still there: the marks set aside, `staged by the sketcher` as `taken`; each line of a sketcher's `## Staged` that no mark answers, as `taken` with its target and date; the notes the record was written from, `taken`; and each sketcher's own `record.md` and `handoff.md`, `parked`, so they don't show as open.

## Out of scope
- A command that prints only what is current in a record: the request leaves it for when records get too long to read.
- `/jig:relay`, `/jig:send`, the inbox and the repos list's keys: a designer uses them as today.
- jig judging whether two rulings clash: the session reads it and the owner rules, as today.

## Touches
Found with `git grep -niE "sketch|designer|checkpoint" -- plugin docs tests README.md .jig/product`. In `jig.py`, functions are named, since `jig-modules` moves them into the module of the designers system it makes (the owner, 2026-12-23, there): change the module, then build.

- `plugin/templates/jig/jig.py`: `cmd_designer`, `cmd_sketcher` (goes), `DESIGNER_PARTS`, `SKETCH_MARKS`, `SKETCHER_FILES` (goes), `sketch_marks` (the one reader of marks, now from `record.md`), `sketch_folders`, `sketches`, `print_sketch_folders`, `print_sketcher_staged` (goes), `shared_folder_way_out` (says "become the other's sketcher"; now drop the pointer and work as the other's designer, or take a folder; `cmd_repos` prints it too), `drop_designer`, `find_repo_entry` and `print_read_marks` (their sketcher wording), and the `designer` and `sketcher` parsers and dispatch
- `plugin/skills/designer/SKILL.md`: the description and opening ("a designer per product"; "keeps a record"), Starting, the lead of Evidence, direction and disagreement ("keeps its own record"), The folder, Touches, The record, Sketchers (goes), Staging
- `plugin/skills/sketcher/` (goes), `plugin/skills/sketch/SKILL.md` (new), `plugin/skills/checkpoint/SKILL.md`
- `plugin/skills/stage/SKILL.md`: Staging a file (the sketcher paragraph)
- `plugin/skills/help/SKILL.md`: Designing outside a repo
- `plugin/skills/relay/SKILL.md`: step 3 (`handoff.md`)
- `plugin/templates/jig/process/rules/rules-inbox.md`: Designers (the sketcher paragraph goes; Secondary stays)
- `plugin/templates/jig/process/rules/rules-staging.md`: The second reader (`record/`, a sketcher's `record.md`)
- `docs/commands.md`: the lead, Across chats (three bullets), The checker (`JIG_PATHS`, `jig sketcher`), and the three Inventory tables
- `docs/glossary.md`: Designer, and Sketcher, which becomes Sketch
- `docs/metarepos.md`: Design sessions, or the designers system's own page if `jig-modules` gives it one
- `README.md`: Designers and sketchers, whose link to the Sketcher entry would break
- `.jig/product/systems.json`: the designers system lists `plugin/skills/sketch/**` in place of `sketcher`, and `plugin/skills/checkpoint/**`, which no system lists today
- `tests/`: the `designer` and `stored_paths` cases
- `CHANGELOG.md`; `marketing/FEATURES.md`, by the hubnode

Read and unchanged: `plugin/skills/hubnode/SKILL.md` and `plugin/skills/repos/SKILL.md` (precedence and pointer lines only), `plugin/skills/send/SKILL.md`, `docs/interoperability.md` (the pointer keys). "Checkpoint" in the grant skill, `rules-workflow.md` and `docs/workflows.md` is a grant's trunk commit, another thing.

## Alternatives considered
- Merge the two commands into one: rejected by the owner, 2026-12-27, "no I think they should be `/designer` for the role and `/sketch` for the action to record a sketch". [seen]
- New commands `jig sketch` and `jig checkpoint`: rejected, since a second job on the same thing is an action word after its command. [seen: `docs/commands.md`]
- Each session edits `record.md` itself: rejected, since one working from an old copy could wipe out another's entry. [seen: the request]
- One shared `handoff.md`: rejected by the owner, 2026-12-28. [seen]
- `/jig:sketch` only as the owner's typed command: rejected, since every sketch would then have to be typed. [assumed]
- `jig update` converts old folders: rejected. [seen: the comment on `STAMP` in `jig.py`, "A format change bumps it and ships a check with hand steps: update converts nothing"; `STAMP` is a repo's layout, so this change, outside every repo, doesn't bump it]

## Decisions
- The owner's 2026-12-27 answers replace two points of the 2026-12-26 quote: `/jig:designer` makes the folder, and a sketch by itself adds nothing to the record.
- Interpreted, carried over, the request's own readings, marked so there: any designer session may stage and send; sending saves an entry, as staging does; `/jig:sketch` asks for the repo if none was named; product designers stay, each with its own folder and record; the first designer writes the opening when it starts a new record.
- Interpreted, who starts a sketch: the owner types `/jig:sketch` or asks for one in words. The owner, 2026-12-04, wanted a command "as long as I dont have to remember and type it"; that was about starting a sketcher session, and carrying it to saving a sketch is this spec's reading. It confirms the repo first because Starting writes to the repos list, which `docs/commands.md` keeps for owner-only skills.
- Interpreted, command names: `sketch` and `append` are action words of `jig designer`, the first word only when a repo follows it, so a repo named `sketch` still works alone.
- Interpreted, sessions: the session picks a short name, as a sketcher does today. One session writes a handoff at a time, and another takes it over only when the owner names it.
- Interpreted, entries: they are numbered so that "since this session last read the record" is something jig can test. The session keeps the last number it read in its handoff, so it survives a compaction.
- Interpreted, marks: the line's form, and one mark covering a whole folder. The owner ruled only that any session may mark, "yes on my word".
- Interpreted, sketches: the session names the folder for the idea and picks another name on a clash. It may keep changing its own sketch until an entry marks it, since a design still moving is a sketch. After that, or on another session's sketch, a change is a new sketch naming the one it builds on.
- Interpreted, notes: the notes behind an opening are marked `taken`, since the opening took them in, so they don't show as open.
- Interpreted, record or handoff: the owner's 2026-12-09 "anything in the record that is really a handoff should move out of the record" is done once, in hand step 2. After that the test sorts text before it is written, because moving a line out of the record later would rewrite it.
- Interpreted, by hand: an entry added by hand is the one exception to `append`, only where no shell can run jig, since such a host could otherwise save nothing.
- Interpreted, quotes: the owner's 2026-12-04 rule for sketchers, "Require that the sketcher ask to confirm if I want to be quoted before it just does it", now holds for any designer's sketch.
- Interpreted, the handoff: `/jig:checkpoint` still updates the session's handoff, as 0.24.0 does. The request says it "writes only the record", but that answered whether it also updates the sketch, before the owner ruled on handoffs.
- Interpreted, the checkpoint's wording: the owner's instruction there is "Update your record with information since the last record update and add a note to the change-log section. When deciding what to add, consider what would've been added if that context existed when the record was initially written". The first sentence gives way to the owner's 2026-12-27 "only what settles makes sense"; the second stays.
- Interpreted, the move: hand steps, with one refusal as the check, because starting over an old folder would leave two records side by side. The trim spec's Decisions allow it (`b7a1819b`): "What a 0.22.0 repo needs to move to a later format, one check with its hand step, stays."
- Interpreted, the order: it waits on `tests-by-module` and `skills-point-only` too, both ahead of it in the build scope, because it rewrites the same skills and tests.

## Roles
<!-- `python3 .jig/jig.py roles`'s output when this spec was written, as printed. The
     repo's settings, not this task's: never edit a role here. -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
