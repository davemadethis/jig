---
id: 01MAXC6M26TCEW38BW30YRA0R7
target: jig
kind: feature-request
change: new
destination: .jig/project/specs/equal-designers.md
source: the owner, 2026-12-08 to 2026-12-27
---
# Equal designers: `/designer` is the role, `/sketch` saves an idea, `/checkpoint` records what is settled

The owner, 2026-12-26: "to `jig` to redesign of `/designer` and `/sketcher` : every session is on equal footing, each is a designer and it's action to record an idea is a sketch, saved in its own folder in the designer folder for the named repo. If there is no designer folder then the first sketch attempt makes that folder. The record becomes something the first designer writes and each sketcher appends to it, never rewriting."

The owner, 2026-12-27, asked whether the two commands merge: "no I think they should be `/designer` for the role and `/sketch` for the action to record a sketch, which means any `/designer` could be the one to update a settled item on the record or to initiate the designer folder if there isn't one. I think the first `/designer` call for a repo should make the folder, when to update the record and how is the question"

The owner, 2026-12-27, asked whether every sketch adds to the record or only what the owner settles: "only what settles makes sense but how will we track that across multiple designers?"

The owner, 2026-12-27, asked whether any session may mark a sketch taken, declined or parked, on the owner's word: "yes on my word"

The owner, 2026-12-27, on where the record lives: "we dont need it in a record folder if it's one file lol"

The 2026-12-27 answers replace two points of the first quote: `/designer` makes the folder, and a sketch by itself adds nothing to the record.

The rest was proposed to the owner in that chat, and the owner answered "yes please" to staging it. Lines that go past that are marked `Interpreted:`.

## The three commands

| Command | Does | Touches the record |
|---|---|---|
| `/designer <repo>` | Starts the role. Makes the designer folder if there is none | Only to start a new one |
| `/sketch` | Saves one idea in its own folder | No |
| `/checkpoint` | Appends one entry for what the owner settled since that session's last save | Yes |

Staging appends to the record too (`/checkpoint`, below).

- `/sketcher` goes. Any number of designer sessions may work on one repo or product, with none in charge.
- `/sketch` in a session that isn't a designer yet does the `/designer` setup first, then saves. It is not refused. Interpreted: it asks for the repo if the owner didn't name one.
- The owner floated "some kind of init command for designer" (2026-12-27). None is needed: `/designer` makes the folder, and the owner types it.
- Interpreted: any designer session may stage and send, on the owner's word. Today a sketcher may not.
- Interpreted: product designers (`--product`) stay, each product with its own folder, at today's path, and its own record. The first designer folder on a machine still needs `--folder`, as today.

## The folder

```
designers/<repo>/
  record.md
  sketches/<idea>/
  staged/
```

Plus the handoff, whose shape is open (Open, 1).

- `record/` goes, and with it `record/sketches.md`, the file of marks. Notes a record was written from are saved as a sketch.
- `drafts/` goes: a design still moving is a sketch.
- `staged/` stays: it is the designer's copy of what was staged or sent.
- Existing folders are moved once: the main file in `record/` becomes `record.md`, and the rest of `record/`, except the marks file, and of `drafts/` goes into `sketches/`. Interpreted: the marks become the first appended entry, so sketches already marked don't show as open again. Existing `sketches/<slug>/` folders, named for a session, stay as they are, `note.md` included, and their files are still counted one by one. No session keeps a record of its own any more, so the owner's 2026-12-08 idea of renaming `note.md` to `record.md` falls away.
- Left to the drafter: what file a sketch folder holds, who names it, a clash of names, and what runs the one-time move.

## The record

- **One file.** The first designer writes the opening. Interpreted: it does so when it starts a new record, by the designer skill's steps for a new record. Each `/checkpoint` adds a dated entry at the end, and nothing above it changes. The entries are the change log.
- **A jig command does the append.** Once the opening is written, no session edits the file itself, so one working from an old copy can't wipe out another designer's entry.
- **An entry holds** the owner's words, the sketches it settles, each taken, declined or parked, and any earlier entry or section it replaces. What is really a handoff doesn't go in the record (Open, 1).
- **Tracking across designers:** a sketch no entry names is open. `/designer` lists the open ones when it starts, as `jig designer` lists sketch folders with unmarked sketches today.
- **Conflicts:** before writing, `/checkpoint` reads the entries added since this session last read the record. Where one contradicts what it would add, it shows the owner both and the owner rules.
- **The cost:** the opening goes out of date as entries replace parts of it, and a reader has to go to the end to know what is current. A command that shows only what is current can come later, if records get too long to read.

## `/checkpoint`

The owner settled parts of this command on 2026-12-08: "That's fine have it run the check then ask me about the quotes before making the update to the record file." And: "Then the checkpoint command should also say to re-read the rules, I think that'd be sufficient". An earlier chat shows it staged to jig on 2026-12-09 as `checkpoint.md`. On 2026-12-27 it was in neither the staging nor the specs folder, and plugin 0.23.0 has no such command. Whether it was built, merged or dropped was not checked: check before building. If it exists in some form, this changes it.

It runs when the owner types it, in this order:
1. Re-read the designer's rules.
2. Read the entries added since this session last read the record, and take any conflict to the owner.
3. Draft the entry.
4. Run the record's check, the one the designer skill has today: a reader that has not seen the reasoning. Fix what it finds.
5. Ask the owner about the sentences it would quote, and wait for the answer.
6. Append.

The owner, 2026-12-27, asked whether it would "update the sketch and/or main record". It writes only the record: a sketch's mark is in the entry.

Staging also saves an entry, by the same steps, for what was staged only, not for everything settled in the session. The owner, 2026-12-08: "Staging is a good automatic checkpoint, we dont need more than that. Manual will work better." Interpreted: sending by inbox saves one the same way, since a designer updates its record on both today.

## Open

1. **The handoff's shape.** That it stays is the owner's last informed ruling, 2026-12-09: "I want designers and sketchers to each keep a record and a handoff and that anything in the record that is really a handoff should move out of the record. this is to preserve context for sessions to pick up from the handoff." And later that day: "I decided to keep the handoff and move the record's handoff information to the handoff instead." (On 2026-12-27 the owner was wrongly told it was already going, so the layout agreed that day doesn't undo this.) What is open is how equal designers share it: each would overwrite one `handoff.md`. A proposal, not yet put to the owner: one per session, `handoffs/<session>.md`, which only that session writes.
2. **Across repos.** Today, on a product or repo ruling, the word of a pararepo's designer (one repo of a set) stands over its metarepo's designer (the repo that coordinates the set). Does equal footing end that, or cover only sessions on one repo? The owner was not asked directly.

## Where it lands

Read from plugin 0.23.0, not from trunk: `skills/designer`, `skills/sketcher`, `skills/help`, `skills/hubnode`, `skills/relay`, `skills/repos` and `skills/stage`; `rules-inbox.md` (Designers) and `rules-staging.md`; and in `jig.py`, `cmd_designer`, `cmd_sketcher`, `sketches`, `drop_designer` and their messages.

The spec `review-to-cut.md` lists the designer and sketcher parts, and both commands, as candidates to cut, depending on whether designers are used. Interpreted: this request means they are.

## Owner's answers

The two questions under Open are answered. On `/jig:checkpoint`, which this file left to check: it is built (690986c0) and released in 0.24.0, so this request changes it.

- 2026-12-28, on the handoff's shape: "give each designer session its own handoff file"
- 2026-12-28, on designers across repos: "make designers equal within one repo, and keep today's rule across repos"

## Intent
One or two sentences. What should be true when this is done that isn't true now.

## Done when
<!-- Source: what says the item: the owner's words, a decision, or the `[assumed]` or
     `Interpreted:` line it rests on. A number has its unit and frame, a count its command. -->
- [ ] observable check 1 (a test, a command output, a thing on screen). Source: <what says it>
- [ ] observable check 2. Source: <what says it>

## Out of scope
<!-- Work nothing will do, or work another named spec, job or repo does, each with why. Out of
     scope never defers: this section closes with the spec. Work worth building later goes
     onto the roadmap as a scope or a held staged doc on the owner's word, and stays there
     until a spec takes its place. -->
- what this task deliberately does not touch

## Touches
<!-- Every file this spec says will change. A spec that adds or changes a job the code does (what a
     record is, how a value is written, a fact read, a rule checked) names the function that does
     it now and every other place doing it by hand, with the search that found them, each place
     with a Done when line. -->
- files / modules expected to change

## Alternatives considered
<!-- Required for any fix. Proof you looked one layer up. -->
- <sibling path or correction> — rejected because <reason> — reason is [seen|assumed]

## Decisions
- anything chosen during the work that someone would ask "why?" about later

## Roles
<!-- `python3 .jig/jig.py roles`'s output when this spec was written, as printed. The
     repo's settings, not this task's: never edit a role here. -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
