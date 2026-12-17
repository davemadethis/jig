---
id: 01MA26XHVWVVKHNXBFHJNMYDNV
kind: spec
target: this
change: new
destination: .jig/project/specs/record-and-handoff.md
source: the owner, 2026-12-08 and 2026-12-09 (staged as record-and-handoff.md)
joined-from: 01MA2X6CXMJW9FCCQ5GQJS6PB8
---
# record-and-handoff: designers and sketchers each keep a record and a handoff, save them on `/checkpoint`, and a sketcher may stage

Source: the owner, 2026-12-08 and 2026-12-09 (staged as record-and-handoff.md)

Source: the owner, 2026-12-09: "I want designers and sketchers to each keep a record and a handoff and that anything in the record that is really a handoff should move out of the record. this is to preserve context for sessions to pick up from the handoff."
Source: the owner, 2026-12-08 and 2026-12-09, in a sketcher session (jig-?checkpoint): "Maybe we could add a command like `/checkpoint` that tells a designer or sketcher to update their record with the current session's context. It could be used when I basically want to "save" a state either to record it before compaction or to possibly pivot direction in the conversation." On folding it in here: "you can split your spec up between yours and the other one, add to the other one, up to you."
Source: the owner, 2026-12-09, in a sketcher session (jig-?feedback-2026-12-09-sketcher-may-stage-and-report): "that sketchers can stage but should report that to the designer so it knows"
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-sketcher-may-stage-and-report.md)

## Intent
Every designer and sketcher keeps a record, the lasting account, and a handoff, what a session is in the middle of, so the next session picks up from the handoff. The owner can type `/checkpoint` to have either bring both up to date. A sketcher may stage its own ready sketch on the owner's word, and the designer learns what it staged the next time it starts.

## Done when
**Record and handoff** (from record-and-handoff):
- [ ] The designer's skill says what goes in the record and what goes in `handoff.md`, by one test: does this still hold once the work in hand is finished? Record. Is it about the work in hand? Handoff.
- [ ] A sketcher keeps `record.md`, ending with `## Change log`, and `handoff.md` in its own sub-folder, in place of `note.md`. Its skill says what goes in each, by the same test.
- [ ] Both skills say: when you find handoff material in your record, move it to your handoff and leave nothing of it behind; at the start of a session, read the handoff first, then the record.
- [ ] `jig designer` and `jig sketcher` create the record and the handoff where they are missing, overwriting nothing. `sketches()` counts neither `record.md` nor the sketcher's `handoff.md` as a sketch, as it skips `note.md` today (smoke).
- [ ] The release notes' hand steps divide an existing sketcher `note.md` between `record.md` and `handoff.md`, losing nothing; jig converts no file.

**`/checkpoint`** (from checkpoint):
- [ ] `plugin/skills/checkpoint/SKILL.md` exists, names designers and sketchers as its only users, and carries the owner's instruction word for word: "Update your record with information since the last record update and add a note to the change-log section. When deciding what to add, consider what would've been added if that context existed when the record was initially written". Then one line: "Then bring your handoff up to date, moving anything in your record that is really handoff material into it."
- [ ] Its steps, in order: re-read the role's rules (the owner, 2026-12-08: "the checkpoint command should also say to re-read the rules"); draft the update with a change-log entry, sorting each item into record or handoff by the test above; run the record's check (the designer's check, which a sketcher now runs too), fixing what it finds; show the owner the exact sentences it would quote and quote only what the owner confirms (the owner, 2026-12-08: "have it run the check then ask me about the quotes before making the update to the record file"); write the record and the handoff.
- [ ] The designer skill's "Keeping it" names its update points: staging or sending, and `/checkpoint`. The sketcher skill names staging and `/checkpoint`.

**A sketcher may stage** (from the sketcher-may-stage report):
- [ ] The sketcher, designer and stage skills and `rules-inbox.md` say a sketcher may stage its own ready sketch on the owner's word, by the stage skill, second reader included, and updates its record in the same turn.
- [ ] A sketcher that stages lists each staged file's name, target and date under `## Staged` in its `record.md`.
- [ ] `jig designer`, started on a folder where a sketcher's record lists a staged file the designer hasn't marked, prints the file, its target and its date. The designer marks it in `record/sketches.md` with a fourth mark, `staged by the sketcher <date>`, and the line stops printing (smoke).

**Every part.**
- [ ] The sketcher skill, `rules-inbox.md` and the designer skill's Sketchers section name `record.md` wherever they name the sketcher's `note.md`.
- [ ] `marketing/FEATURES.md` has a row for `/checkpoint` and for a sketcher's staging, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the smoke sections for `jig designer` and `jig sketcher` pass while building.

## Out of scope
- What a designer's record covers: its content rules stay; this spec moves only in-progress material out of it.
- An automatic record update on each owner ruling, or a pre-compaction hook: the owner, 2026-12-08, "Staging is a good automatic checkpoint, we dont need more than that. Manual will work better."
- `/checkpoint` for hubnodes or subnodes: the owner, 2026-12-08, "drop hubnode or subnode".
- A sketcher sending inbox messages, or staging another sketcher's or the designer's work: the owner spoke of its own staging only.
- Where a designer's stored folder path is read on a host that mounts it elsewhere: `setup-config-access`, after its investigation.

## Touches
- `plugin/skills/designer/SKILL.md` (The folder, The record, Keeping it, Sketchers, Starting)
- `plugin/skills/sketcher/SKILL.md`, `plugin/skills/stage/SKILL.md`
- `plugin/skills/checkpoint/SKILL.md` (new)
- `plugin/templates/jig/process/rules/rules-inbox.md`
- `plugin/templates/jig/jig.py` (`cmd_designer`, `cmd_sketcher`, `print_sketch_folders`, `sketches`)
- `tests/smoke.sh` (the `designer` and `sketcher` sections)
- `marketing/FEATURES.md`

## Alternatives considered
- Keep the sketcher's single `note.md` as both record and handoff: rejected, since that is the mix the owner wants taken apart. [seen: the owner's words above]
- A designer's handoff as a section of its record: rejected for the same reason. [seen]
- Update the record in the same turn as each owner ruling: rejected by the owner (quote above). [seen]
- One instruction for every role, "write down what only this session knows": the owner, 2026-12-08, "thats gonna get way too much information". [seen]
- Drop `handoff.md` into the record: agreed 2026-12-08, reversed by the owner 2026-12-09: "I decided to keep the handoff and move the record's handoff information to the handoff instead." [seen]
- The sketcher writes into the designer's `record/sketches.md` itself: rejected, since a sketcher writes only in its own folder. [seen in both skills]
- Keep checkpoint as its own job after this one: the owner left it to the drafter ("up to you"); one job, since both change both skills and `cmd_sketcher`.

## Decisions
- The owner, 2026-12-08: "let's suggest that sketcher's change the name of note.md to record.md and to give it a change-log also".
- The owner, 2026-12-08, on the name: "I dont care I wanna name it /checkpoint". As a plugin skill it is `jig:checkpoint`.
- Interpreted: the designer already has `record/` and `handoff.md`; for it, this spec makes the line between them explicit and adds the move-it-out rule.
- Interpreted: the record-or-handoff test is the stager's proposal, not the owner's words.
- Interpreted: "report that to the designer" is a `## Staged` list in the sketcher's record that `jig designer` prints; the fourth mark's wording is the reporter's.
- Interpreted: staging brings both the record and the handoff up to date (checkpoint left it open); the owner's first complaint was a handoff "made when I run the designer command and not get updated".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
