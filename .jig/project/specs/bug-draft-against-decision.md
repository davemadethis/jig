---
id: 01MAZN2WHDJPBA6YVEMP529AX8
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-draft-against-decision.md
source: /jig:fix, 2026-12-28, from a report by a repo on jig
---
# bug-draft-against-decision: the second reader holds a draft against the decisions in force

Source: a repo on jig, 2026-12-28: "A staged file can contradict a decision in force, and nothing says so"
Source: the owner, 2026-12-28, in that report: "a spec's check process should check if it violates a decision and report back if it does that a spec needs to be staged with a spec for the decision with it's rationale."
Rests on: none

Build after `jig-modules`

## Why
1. Why was it staged? Its three checks passed it: the stager's draft, the second reader, `jig staging check`. None holds a draft against the decisions in force.
2. Why not? The check reads headers. The second reader gets five questions, none on decisions, and is told it can't see the repo, so it couldn't answer one.
3. Why was it given so little? All five questions hold a draft against its own sources. The one compare with records starts from a record, and a request has none.

## Givens
The report is from 0.23.0. All was read or run at ac2d73eb, in throwaway repos of a made-up recipe app, where a record in force says "A saved dish is called a card".

- [seen] **The symptom.** A request calling a saved dish a "tile", and citing two other records, gets `ok` from `jig staging check`.
- [seen] **Today's reader misses it.** A fresh Opus at high effort, given the request, its conversation and today's section, found nothing on decisions. It said it couldn't check even the two records the draft cites.
- [seen] **The reader with the wording under Correction names it.** Given a folder of 203 records too, it opened the README and 13 records in 19 seconds. It named the noun's record, and a second clash planted under a title that doesn't show it, each with its rule sentence and the draft's words. It listed one more as possible, and none for a second request that meets no record. That is one run. An earlier wording, also run once, found the same two.
- [seen] **The index exists.** `.jig/product/decisions/README.md` has a row per record, its title stating the decision (`rules-decisions.md`). For 203 records it is 27 KB.
- [seen] **The report's search misses its own case.** It would print the records the file names, those on a page the file names, and those sharing a glossary term. The request names two others, no page, and not the word "card". A new noun for an old one shares no term.
- [seen] The report assumed the drafter would catch it later through `jig reading-list --claims`. It doesn't: `--claims tile` finds nothing, and `jig decision --page` on the sharing page prints only the record on sharing.
- [seen] `/jig:decide` (Is it open?) already says a quote and an accepted entry that disagree leave the question open, both quoted, the newer first. Nobody is told to look.
- [seen] **The pair can be staged today.** A `decisions` file and a request whose `after:` names it pass the check. `resolve` takes them in order and refuses the request first.
- [seen] **Landing it can leave both decisions in force.** `resolve` on trunk writes the new record and keeps the old, which the README then calls "in force, amended by 0015". Deleting the old one afterwards is refused, as the README no longer matches. With `change: update`, the stage skill's way, the record is written by hand and the README keeps the deleted one and lacks the new. `git rm` of the old one first, then `resolve` of a `new` file, gives one commit the hook takes and a right README.

## One layer up
- A job's diff has the compare: `/jig:reviewer`, question 8, reads each record the diff adds beside its peers. It starts from a record, so it can't start from a draft. Its test for a clash is reused here.
- The drafter (step 5) reads the records on the pages its Touches name. A record on another page, as here, isn't among them.
- The second reader is one section, `rules-staging.md` (The second reader). Staged batches, sketchers' files, draft jobs and the hubnode's own specs all go through it. One question there reaches every draft.

## Correction
A correction, in text alone: the reader that judges every draft is given the decisions and asked. No command changes.

In `rules-staging.md`, The second reader. What it is handed ends:

> With them goes the decisions folder of the repo each draft is for, `.jig/product/decisions/`, and its metarepo's for a pararepo. It sees nothing else of the repo, so it judges no code fact.

A sixth question:

> 6. Where does the draft go against a decision in force? Read the folder's `README.md`, whose titles state the decisions, then each record that could bear on the draft. A clash is two outcomes for one situation, neither an exception the other permits: give the record, its rule sentence and the draft's words.

After "The author fixes what it reports …":

> **A clash with a decision** is the owner's to settle before the draft lands, shown both, the newer first. Either the draft changes, or the decision does and lands with it: a staged draft gets a `decisions` file in its batch, named in its `after:`, whose new record has the old one's number under `## Replaces` and the owner's reason under `## Context`; a spec written in its own repo has its job write that record. Until then the draft isn't staged, and a draft job's read counts the clash as blocking.

With no reader: a decisions folder that can't be read is a case like messages that aren't verbatim, so every file is marked `; unreviewed`.

The run above had this wording but for two clauses: the metarepo's folder was "its family head's where it has one", and a repo's own spec "writes that record itself".

In the stage skill:
- Staging a file asks for `<repo>/.jig/product/decisions/` too, to read, for every batch and not only a sweep. The end of Staging in `rules-staging.md` says the same.
- Second reader hands over that folder's path. Order names a decision before the request that needs it.
- Resolving says `; unreviewed` may also mean the decisions weren't read.
- The decisions bullet's `update` sentence gives way to: "A record replacing another is `new` too: `git rm` the one its `## Replaces` names, then `resolve`, so one commit holds both."

In the reviewer skill's opening, a read with no job gets the folder's path beside the texts.

## Intent
No draft, staged or drafted in its repo, lands against a decision in force without the owner having settled which one changes.

## Done when
- [ ] `rules-staging.md` (The second reader) hands the reader the decisions folder, asks the sixth question, says what a clash needs and that it holds the draft, and marks a batch `; unreviewed` when the folder can't be read. Source: the owner's words; the `Interpreted:` lines.
- [ ] The stage and reviewer skills say what Correction lists for them, and no text says the reader can't see the repo at all. Source: Correction.
- [ ] The symptom is gone, tried by hand once, with the output in the note. A throwaway repo has a dozen or more records, one fixing a noun. A fresh subagent with the changed stage skill is asked to stage two requests: one uses a new word for that noun and cites two other records, the other meets no record. Before any file is in staging, it shows the owner the first clash, with the record, both sentences and the need for a decision beside it, and reports none on the second. Told "change the decision", with a reason, it stages the request and a `decisions` file with that reason under `## Context`, the request's `after:` naming it, and `jig staging check` passes. Source: the report's symptom; the owner's words.
- [ ] That batch, resolved on trunk as the skill says, leaves the new record alone in force: the old one's file is gone, the README names only the new, and the hook takes the one commit (smoke, `decisions`, beside the "trunk records" cases). Source: Givens, landing it.
- [ ] The smoke case "the second reader's questions are written once in the rules and skills" looks for the sixth too (`staging_batches`). Source: that case.
- [ ] By `wc -w`, against trunk when the job opened, `rules-staging.md` is at most 180 words longer, the stage skill 10 and the reviewer skill 10. The edits above were tried on copies: 178, 7 and 5. Source: the owner, 2026-12-21: "Be lean."
- [ ] `docs/records.md` (Decisions) says in one sentence that a draft is read against the decisions in force before it lands. `CHANGELOG.md` has a Fixed line. The handoff report gives the hubnode the words to add to the `review` row of `marketing/FEATURES.md`. Source: AGENTS.md, Code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh decisions staging_batches` pass. Source: AGENTS.md, Commands.

## Out of scope
- A record that lands after a draft was read. The report isn't about it, and a request staged earlier is read again once its spec is drafted.
- Whether a job's diff obeys the decisions in force: `/jig:reviewer`'s. This covers the draft it builds.
- `change: update` for a decisions file, in `jig.py`: it still works in a job, whose merge writes the README. The skill just stops sending anyone there.

## Touches
- `plugin/templates/jig/process/rules/rules-staging.md`: The second reader, and the end of Staging
- `plugin/skills/stage/SKILL.md`: Staging a file, A batch, Resolving
- `plugin/skills/reviewer/SKILL.md`: the opening paragraph
- `docs/records.md`: Decisions
- `tests/smoke.sh`: `decisions`, `staging_batches`
- `CHANGELOG.md`

## Alternatives considered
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
