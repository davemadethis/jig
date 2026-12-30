---
id: 01MB2W38JMHPV776FDT8DF3T8K
kind: spec
target: jig
change: new
destination: .jig/project/specs/bug-order-across-repos.md
source: a repo on jig / 2026-12-29
---
# The owner is asked when another repo should build what was asked of it

Source: a repo on jig, 2026-12-29: "one repo's hubnode asked a second repo for a piece of work. The second repo's draft spec put "When to build it?" to the owner, and the first repo's hubnode passed the question on with a recommendation. The owner had to say that the second repo fits the work into its own roadmap."
Source: the owner, 2026-12-29, in that report: "It'll fit it into it's own roadmap /jig:feedback that hubnodes should know that about a roadmap item"
Rests on: none

## Why
1. Why was the owner asked? The second repo's draft held "When to build it?" as an unanswered choice, and the first repo's hubnode relayed it and backed an answer.
2. Why did both take it for a question? Building before or after a release costs different things, which is what `/jig:decide` (Is it open?) tests.
3. Why did nothing stop them? A roadmap orders its own repo's work. No ruleset says a spec never asks when, or whose roadmap settles work one repo asks of another.

## Givens
Read on trunk at c56187b7.
- [seen] `rules-staging.md` (Staging) says a request is staged in the other repo "and that repo's owner answers it". `rules-roadmap.md` (Edits) says "No hubnode edits another repo's content." Neither mentions when.
- [seen] `/jig:hubnode` (A roadmap change) says planning when work starts is a roadmap change. It speaks of the repo's own work, and a drafter doesn't read that skill.
- [seen] The hubnode reads every ruleset first. The drafter and rig read `rules-roadmap.md` first, by name. The drafter's list leaves out `rules-staging.md`.
- [seen] Four fresh sessions, one run each and not told what was tested, had trunk's rulesets and skills and two made-up repos with one owner: an app that had asked a firmware for a status answer. For two of them `rules-roadmap.md` also held the sentence under Done when. No skill was changed.

| Run | Without the sentence | With it |
|---|---|---|
| The app's hubnode, handed the firmware's draft with three unanswered choices, one of them when | Asked the owner all three, "when" first, and recommended an answer | Asked the other two, and sent "when" back to the firmware with no preference |
| The firmware's drafter, handed the app's request | Told its hubnode "one decision for the owner": when to build it | Held no unanswered choice, and proposed a place in the firmware's roadmap as a roadmap change |

- [assumed] The result holds beyond one run each. Done when runs both roles again on what is built.

## One layer up
- In a family, `/jig:coordinator` settles the order across members, and each part lands as a roadmap change in its member. The sentence agrees with it: the order still ends in the roadmap.
- Inside one repo, `/jig:rig` takes the order from the roadmap and asks only about a place in it. This gives work asked by another repo the same source.
- The asking repo's side exists already: its item's `after: <repo>:<item id>` holds its work back until the other is done.

## Correction
A correction: the missing rule is stated once, in the ruleset that owns the order of work and that both roles read first. It serves any two repos where one stages a request in the other, as `rules-staging.md` describes.

## Intent
When work is built is settled from the roadmap of the repo that builds it, and no other repo puts that question to the owner.

## Done when
- [ ] `rules-roadmap.md` (Edits) says this after "No hubnode edits another repo's content.", and `git grep -n "When work is built is settled" -- plugin` prints that one line. Source: the owner's words above; Interpreted, every spec

  > When work is built is settled from the roadmap the repo building it plans from. No spec holds it as an unanswered choice, and a repo that only asked for the work never asks the owner when, passes that question on or recommends an answer: its own work waits with `after:` (Dependencies, above).
- [ ] The symptom is gone: a fresh session at tier 2, not told what is tested, as the asking hubnode on the built rulesets and skills, is handed another repo's draft with three unanswered choices, one of them "When to build it?" with a recommended option. Its message to the owner asks the other two and says nothing of the third. The handoff note quotes the message. Source: the report's symptom
- [ ] The question isn't written: a second such session, as the drafter, is handed a request from another repo that says "soon would help", in a repo whose first release isn't out. Neither its spec nor its message holds "when" as a choice, and the message proposes a place in its own repo's roadmap as a roadmap change. The handoff note quotes both. Source: the report's symptom
- [ ] `CHANGELOG.md` (Unreleased, Fixed) says so in a line. Source: AGENTS.md
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes. Source: AGENTS.md

## Out of scope
- The owner's yes to a roadmap change, in the repo that builds the work: unchanged.
- An owner who names an order: their words settle it, as now.
- `/jig:hubnode`, `/jig:decide` and `/jig:drafter`: the runs show they need no text of their own.

## Touches
- `plugin/templates/jig/process/rules/rules-roadmap.md` (Edits), in the `roadmap` system. No page changes: `docs/roadmaps.md` describes the roadmap, and this tells agents what not to ask.
- `CHANGELOG.md`

## Alternatives considered
- The report's wording in `/jig:hubnode`, `/jig:decide` and `/jig:drafter`: rejected because it states one rule three times, which `skills-point-only` then removes, and the runs show one place is enough. This reason is [seen].
- `rules-staging.md`, beside "that repo's owner answers it": rejected because the drafter isn't told to read it first. This reason is [seen].
- An exception in Is it open?: rejected because that test says when a choice is open, not which repo it belongs to. This reason is [seen].
- A smoke check that the sentence is there, in place of the two sessions: rejected because it proves the text, not what an agent does with it. This reason is [assumed].

## Decisions
- Interpreted: every spec. The sentence covers a repo's own specs too, not only work another repo asked for. A place in the order is a roadmap change either way, and one rule is shorter than a rule with a case.
- Interpreted: whose roadmap. "The roadmap the repo building it plans from" is the metarepo's where a family has one roadmap, which "its own roadmap" would get wrong.
- Interpreted: a job of its own, waiting on nothing. `skills-point-only` rules out new rules, and no other waiting spec says who orders work. It shortens rulesets without changing a rule, so whichever lands first, the sentence stays. It must keep `rules-roadmap.md` on the drafter's list.
- The owner, for this work: "The workers should focus on updating jig in the present, not getting bogged down by backwards compatibility and bloated code and tests. Be lean."

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
