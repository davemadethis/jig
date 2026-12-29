---
name: retro
description: Before a release, settle the deferred findings and (for a milestone) the workarounds with the owner and write the release's retro record; at the end of a task, turn a repeated fix or discovery into a section of .jig/process/process.md, a line on a page, a decision record or a feedback report to jig, and triage the roadmap's No phase entries. Use before `jig release`, at the end of a task, or when you notice "I've done this before."
---

Ask: did anything in this task get solved that will need solving again?

- Hardware quirk (init order, pull-up, timing, voltage) → one line in that board's page, `docs/<board>.md` (`docs/<board>/<board>.md` once it holds files) or a subsystem's in a larger system (the pages `boards` in `.jig/product/systems.json` lists) → Known failure modes.
- Framework or peripheral knowledge (how to make X work on Y) that any repo on that platform would need → a feedback report to jig (`/jig:feedback`), which ships know-how for every repo; what is this repo's alone → a section of `.jig/process/process.md`.
- Process friction (the check was wrong, the spec template missed something) → edit the process file directly.
- Repo know-how that isn't a board's or a framework's (a procedure, a convention, a debugging recipe, a situational rule) → a section of `.jig/process/process.md` (from `.jig/process/templates/process.md` when absent, and add `AGENTS.md`'s pointer line naming its trigger ("Before a release, read `.jig/process/process.md` § Release")). A fact about the product → a line on its page. A choice that outlives the task → a decision record (`.jig/process/rules/rules-decisions.md`).

Retro writes no skill into the repo.

Then read the workaround records, `.jig/process/workarounds/` (no folder means none yet):
- Two in the same subsystem → propose a refactor task; the correction they both avoided is its intent.
- `## Consequences` with no proof it fires → it's a wish, not a fix. Flag it.
- `## Alternative rejected` tagged `[assumed]` → can it be converted now? If the assumption was wrong, the correction goes back on the table.

Then read the No phase entries, `jig roadmap --json --phase "No phase"` (a pararepo's are its metarepo's):
- An entry read done → its spec built it: propose removing the entry (the roadmap changes on trunk, on the owner's word).
- A staged doc the code now does but no spec took → it was built without its fold-in: put its content in the body of the pages it names, and propose dropping it (`jig staging drop --reason`, on the owner's word).
- A staged doc that has sat waiting for months → a drop candidate. Propose it; drop only on the owner's word, as it was held on the owner's word.
- An entry that is really a review finding → it belongs in its job's deferred file, `.jig/process/deferred/<job>.md`, not both.
- A page still carrying `## Undefined` (`jig survey` lists it) → each entry is a held staged doc or an idea in `.jig/product/ideas/` to propose, and the section goes. A `## Status` or `## Roadmap` section that says what is built or when is the same; one that describes the product's own thing (a status call, a state machine) stays.

In a pararepo: the same cross-repo confusion twice is a glossary entry, a term in the metarepo's `docs/glossary.md`, staged there (`/jig:stage`).

Don't file one-offs. Twice is the bar.

## Before a release

`jig release` refuses while `.jig/process/deferred/` holds a file, or a milestone has a workaround record,
until the version has its retro, `.jig/process/retros/vX.Y.Z.md`, naming every deferred file
(`.jig/process/rules/rules-release.md`, Retro). With neither, the release needs no retro: skip these steps. Ask the owner for the
version first (`rules-release.md`, Versioning), then:

1. Read each deferred file. An `[assumed]` reason you can convert now, convert before asking.
2. Put every finding to the owner in one message, numbered, each in one plain line, asked once as
   `/jig:decide` says (Is it open?, Once asked), on a card only when the owner calls `/jig:decide`:
   - **Should-fix**: a question per job. An optional by which something private could get out, or
     work or data be lost, is asked here too.
   - **Optional**: one question for them all. First the ones a small fix would settle, each with
     that fix, whatever you recommend; then the rest, by job. A should-fix already fixed, or whose
     code is gone, goes here, with the commit. The owner answers by number which to keep, and why
     the rest go.

   Each is **let go**, with the owner's reason, or **staged**, a file the owner places on the
   roadmap (`/jig:stage`). A finding the message didn't name is still open.
3. For a milestone (X.0.0), put each workaround record to the owner too: **keep**, with why, or **stage a
   fix**. Nothing has to be resolved; every record needs the owner's word.
4. Write the retro from `.jig/process/templates/retro.md`. In the same commit, `git rm`
   the deferred files it settled, and add the staged files it names. It is a record: never edited
   after.

The retro is the owner's words written down: never let a finding go, or keep a workaround, on your own
reading.
