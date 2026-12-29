---
id: 01MAZN2WHDJPBA6YVEMP529AX8
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-draft-against-decision.md
source: /jig:fix, 2026-12-28, from a report by a repo on jig
joined-from: 01MAZRQHRR6Q58T7FXKQ5WESB4
---
# bug-draft-against-decision: the second reader holds a draft against the decisions in force

Source: a repo on jig, 2026-12-28: "A staged file can contradict a decision in force, and nothing says so"
Source: the owner, 2026-12-28, in that report: "a spec's check process should check if it violates a decision and report back if it does that a spec needs to be staged with a spec for the decision with it's rationale."
Rests on: none

## Why
1. Why was it staged? Its three checks passed it: the stager's draft, the second reader, `jig staging check`. None holds a draft against the decisions in force.
2. Why not? The check reads headers. The second reader gets five questions, none on decisions, and is told it can't see the repo, so it couldn't answer one.
3. Why was it given so little? All five questions hold a draft against its own sources. The one compare with records starts from a record, and a request has none.

## Givens
The report is from 0.23.0. All was read or run at ac2d73eb, in throwaway repos of a made-up recipe app, where a record in force says "A saved dish is called a card".

- [seen] **The symptom.** A request calling a saved dish a "tile", and citing two other records, gets `ok` from `jig staging check`.
- [seen] **Today's reader misses it.** A fresh Opus at high effort, given the request, its conversation and today's section, found nothing on decisions. It said it couldn't check even the two records the draft cites.
- [seen] **A reader given the decisions names it.** Given a folder of 203 records too, it opened the README and 13 records in 19 seconds. It named the noun's record, and a second clash planted under a title that doesn't show it, each with its rule sentence and the draft's words. It listed one more as possible, and none for a second request that meets no record. One run, on a wording close to Correction's. An earlier wording, also run once, found the same two.
- [seen] **The wording under Correction works across a family.** One run, three drafts. In a member's request it named the clash with the metarepo's record, said the decisions file is staged there, and gave the `after:` below. It took a spec whose Decisions name the record it replaces, with the owner's reason, as settled. For a repo with no decisions folder it answered none.
- [seen] **The index exists.** `.jig/product/decisions/README.md` has a row per record, its title stating the decision (`rules-decisions.md`). For 203 records it is 27 KB.
- [seen] **The report's search misses its own case.** It would print the records the file names, those on a page the file names, and those sharing a glossary term. The request names two others, no page, and not the word "card". A new noun for an old one shares no term.
- [seen] The report assumed the drafter would catch it later through `jig reading-list --claims`. It doesn't: `--claims tile` finds nothing, and `jig decision --page` on the sharing page prints only the record on sharing.
- [seen] `/jig:decide` (Is it open?) already says a quote and an accepted entry that disagree leave the question open, both quoted, the newer first. Nobody is told to look.
- [seen] **The pair can be staged today.** A `decisions` file and a request whose `after:` names it pass the check. `resolve` takes them in order and refuses the request first.
- [seen] **Landing it can leave both decisions in force.** `resolve` on trunk writes the new record and keeps the old, which the README then calls "in force, amended by 0015". Deleting the old one after `resolve`, in the same commit, is refused, as the README no longer matches. In a later commit it is refused too, unless the old record's status names the new one (read in `record_rules`, not run). With `change: update`, the stage skill's way, the record is written by hand and the README keeps the deleted one and lacks the new. `git rm` of the old one first, then `resolve` of a `new` file, gives one commit the hook takes and a right README.
- [seen] **A file the roadmap holds needs one step more.** `resolve` commits it itself, and `finish_held` lists only its own paths, so the deletion is left out and the hook refuses the README (M2). All of it stays staged. A plain commit is then refused for want of the item's id. One whose message is `resolve <file>: <what> (<id>)` is taken, and the item reads done.
- [seen] **Across a family a bare `after:` holds nothing.** The decisions file is staged in the metarepo, so the member counts the name as gone: `resolve` lands the request and `jig open` opens its job. With `<metarepo>:<the file's id>`, `jig open` refuses.
- [seen] **That wait ends only if the metarepo's trunk names the id.** Its trunk takes records only from a job. After a plain merge the wait still read `not found`. With `Id: <id>` under the note's `Spec:` line it ended. A held file can't be resolved there at all: trunk wants a job, the job wants trunk. After `jig roadmap unhold` it can.

## One layer up
- A job's diff has the compare: `/jig:reviewer`, question 8, reads each record the diff adds beside its peers. It starts from a record, so it can't start from a draft. Its test for a clash is reused here.
- The drafter (step 5) reads the records on the pages its Touches name. A record on another page, as here, isn't among them.
- The second reader is one section, `rules-staging.md` (The second reader). Staged batches, sketchers' files, draft jobs and the hubnode's own specs all go through it. One question there reaches every draft.

## Correction
A correction, in text alone: the reader that judges every draft is given the decisions and asked, and the stage skill says how a changed decision lands. No command changes.

In `rules-staging.md`, The second reader. What it is handed ends:

> With them goes the decisions folder of the repo each draft is for, `.jig/product/decisions/`, and its metarepo's for a pararepo; a repo without one has no decisions. It sees nothing else of the repo, so it judges no code fact.

A sixth question:

> 6. Where does the draft go against a decision in force? Read the folder's `README.md`, whose titles state the decisions, then each record that could bear on the draft. A clash is two outcomes for one situation, neither an exception the other permits, that nothing below settles: give the record, its rule sentence and the draft's words.

After "The author fixes what it reports …":

> **A clash with a decision** is the owner's to settle, shown both, the newer first: the draft changes, or the decision does. A changed decision is a `decisions` file staged with the draft: a new record, the old one's number under `## Replaces` and the owner's reason under `## Context`. The draft's `after:` names that file, or `<metarepo>:<the file's id>` where the record is the metarepo's, which it is staged in. A spec in its own repo needs no file for that repo's record: its Decisions name the record it replaces and quote the reason, and its job writes the new one. Until one of these is done the draft isn't staged, and a draft job's read counts the clash as blocking.

With no reader: "or a decisions folder can't be read" joins the messages that aren't verbatim, so every file is marked `; unreviewed`. A repo with no folder is not that case.

The end of Staging asks, for every batch and not only a sweep, to read the target's `.jig/product/decisions/` and its metarepo's.

In the stage skill:
- Staging a file asks for the same two folders, and says `jig repos` names the head. Second reader hands over their paths.
- Order: "a decision before the request that needs it", and "A metarepo's decision is staged there first, given its id there (`jig item id`), and named `<metarepo>:<id>`."
- Resolving says `; unreviewed` may also mean the decisions weren't read.
- The decisions bullet's `update` sentence gives way to:

> A record replacing another is `new` too: `git rm` the one its `## Replaces` names, `resolve`, then commit both as `resolve <file>: <what> (<id>)`; in a job, put `Id: <id>` under its note's `Spec:` line instead. Either ends the item and what waits on it. A held file's own commit is refused over the README and leaves all of it staged: make that commit yourself. A metarepo lands it in a job, and only one that isn't held: `jig roadmap unhold` it first.

A fresh session given the skill with this text, and a held file, planned the right commands, the refusal expected and the last commit's message right. That was one run, a plan it didn't carry out; the same commands had passed by hand. The words "it in a job, and" were added after it.

In the reviewer skill's opening, a read with no job gets the folders' paths beside the texts.

## Intent
No draft, staged or drafted in its repo, lands against a decision in force without the owner having settled which one changes.

## Done when
- [ ] `rules-staging.md` (The second reader) hands the reader the decisions folder, and its metarepo's, asks the sixth question, says what settles a clash and that an unsettled one holds the draft, marks a batch `; unreviewed` when a folder can't be read, and says a repo without one has no decisions. Source: the owner's words; the `Interpreted:` lines.
- [ ] The stage and reviewer skills say what Correction lists for them, and no text says the reader can't see the repo at all. Source: Correction.
- [ ] The symptom is gone, tried by hand once, with the output in the note. A throwaway repo has a dozen or more records, one fixing a noun. A fresh subagent with the changed stage skill is asked to stage two requests: one uses a new word for that noun and cites two other records, the other meets no record. Before any file is in staging, it shows the owner the first clash, with the record, both sentences and the need for a decision beside it, and reports none on the second. Told "change the decision", with a reason, it stages the request and a `decisions` file with that reason under `## Context`, the request's `after:` naming it, and `jig staging check` passes. Source: the report's symptom; the owner's words.
- [ ] That batch, resolved on trunk as the skill says, leaves the new record alone in force: the old one's file is gone, the README names only the new, and the hook takes the one commit. The same with the decisions file held in the roadmap: `resolve`'s own commit is refused, the commit the skill names is taken, and the item reads done (smoke, `decisions`, both beside the "trunk records" cases). Source: Givens, landing it, a held file.
- [ ] In a throwaway family, tried by hand once with the output in the note: a member's spec with `after: <metarepo>:<id>` is refused at `jig open` until the metarepo's job lands the record as the skill says, and opens then. Source: Givens, across a family.
- [ ] The smoke case "the second reader's questions are written once in the rules and skills" looks for the sixth too (`staging_batches`). Source: that case.
- [ ] By `wc -w`, against trunk when the job opened, `rules-staging.md` is at most 225 words longer, the stage skill 100 and the reviewer skill 10. The edits above, on copies, come to 222, 99 and 7. Source: the owner, 2026-12-21: "Be lean."
- [ ] `docs/records.md` (Decisions) says in one sentence that a draft is read against the decisions in force before it lands, and `docs/jobs.md`, where it says who reads a draft, adds them to its sources. `CHANGELOG.md` has a Fixed line. The handoff report gives the hubnode the words for two rows of `marketing/FEATURES.md`: "A second reader for staged files", and "Draft jobs and a draft's read", whose "five questions" become six. Source: AGENTS.md, Code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh decisions staging_batches` pass. Source: AGENTS.md, Commands.

## Out of scope
- A record that lands after a draft was read. The report isn't about it, and a request staged earlier is read again once its spec is drafted.
- Whether a job's diff obeys the decisions in force: `/jig:reviewer`'s. This covers the draft it builds.
- `change: update` for a decisions file, in `jig.py`: it still works in a job, whose merge writes the README. The skill just stops sending anyone there.
- `resolve` of a held decisions file in a metarepo's job, in `jig.py`: the skill has it let go first.
- The other places that say a draft is read "against its sources": `jig.py`, `rules-workflow.md`, the reviewer skill, `docs/workflows.md`, `docs/commands.md`. They name the read, and the section says what it is handed.

## Touches
- `plugin/templates/jig/process/rules/rules-staging.md`: The second reader, and the end of Staging
- `plugin/skills/stage/SKILL.md`: Staging a file, A batch, Resolving
- `plugin/skills/reviewer/SKILL.md`: the opening paragraph
- `docs/records.md`: Decisions
- `docs/jobs.md`: the paragraph on draft jobs
- `tests/smoke.sh`: `decisions`, `staging_batches`
- `CHANGELOG.md`

## Alternatives considered
- Keep the whole folder from the reader, as the report does because its repo numbers its records past 200 — rejected because the reader given 203 opened the README and 13 of them, and found both clashes — this reason is [seen].
- `finish_held` takes the staged deletion, so a held file lands in one step — rejected because the text must give that commit anyway, for a file nothing holds, and one form serves both. It would save one sentence, and a session given the sentence got it right — this reason is [seen].
- `jig staging check` prints the records the file may meet (the report's step 2) — rejected because its three searches miss the reported case, and a match on words can't see a new word for an old thing — this reason is [seen].
- Give the reader the rule sentences the check printed (the report's step 3) — rejected because they come from that search, while the README lists every record and the reader picks — this reason is [seen].
- A third question at resolve (the report's step 5) — rejected because a request is read again as a spec, by this same reader, so one staged before the fix is caught there. A finished spec or a page staged before it isn't — this reason is [seen].
- Leave it to the drafter's step 5 — rejected because it goes by page and misses this case — this reason is [seen].
- `resolve` deletes the record that Replaces names — rejected because a record may name one it only amends, which stays, so jig can't tell which is meant — this reason is [seen].

## Decisions
- Interpreted: "a spec's check process" is the second reader's read, which every draft gets.
  - **The read alone (recommended, and what this spec builds)**, because it is the only check that can judge meaning, and it found the clash.
  - The read, and `jig staging check` ends with a line naming the target's decisions README and its count of records. A stager who skips the read is reminded. It costs code and a smoke case, and prints on every batch.
- Interpreted: "a spec for the decision with it's rationale" is the decision record, in the form jig already lands one.
  - **Beside a staged draft, a `decisions` file; for a spec written in its own repo, a record its job writes (recommended, and what this spec builds)**, because both routes exist, and in the repo the record and the work land in one merge.
  - A `decisions` file in both cases. The decision is in force before the work starts, and the repo says one thing while the product still does another.
  - A second spec, with a job of its own that writes the record. Closest to the words, and a job, a review and a merge for one page.
- Interpreted: a clash is settled by changing the draft or the decision. The owner's words name only the decision; the draft is the report's.
  - **Either (recommended, and what this spec builds)**, because an owner who had forgotten the decision may want to keep it.
  - The decision only, as the words say. Keeping the decision then means dropping the draft and staging another.
- Interpreted: `; unreviewed` means no reader, or a reader without the decisions.
  - **One mark for both (recommended, and what this spec builds)**, because whoever resolves does the same thing for either: says so to the owner.
  - A second mark, `; decisions unread`. It says which check was missed, and is one more mark to know, in the skill and the rules.
- Interpreted: a clash holds the draft until the owner answers, even where the owner's quoted words are newer than the record. In the trial the new word was the owner's own, said without being shown the record. `/jig:decide` asks then too.
- Interpreted: a pararepo's draft is read against its metarepo's decisions as well, since those are its records' peers (`rules-decisions.md`, Peers).
- The open jobs `bug-done-when-before-review` and `bug-reserve-order` edit other lines: the first the reviewer skill's Dispatch and questions, the second its own section of `tests/smoke.sh`.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
