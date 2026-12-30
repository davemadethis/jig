---
id: 01MB2W38JMHPV776FDT8DF3T8K
kind: spec
target: jig
change: new
destination: .jig/project/specs/bug-order-across-repos.md
source: a repo on jig / 2026-12-29
joined-from: 01MB2VA5HYMZY9KB68V65B04SR
---
# The owner is asked when another repo should build what was asked of it

Source: a repo on jig, 2026-12-29: "one repo's hubnode asked a second repo for a piece of work. The second repo's draft spec put "When to build it?" to the owner, and the first repo's hubnode passed the question on with a recommendation. The owner had to say that the second repo fits the work into its own roadmap."
Source: the owner, 2026-12-29, in that report: "It'll fit it into it's own roadmap /jig:feedback that hubnodes should know that about a roadmap item"
Rests on: none

## Why
1. Why was the owner asked? The second repo's draft held "When to build it?" as an unanswered choice, and the first repo's hubnode relayed it and backed an answer.
2. Why did both take it for a question? Building before or after a release costs different things, which is what `/jig:decide` (Is it open?) tests.
3. Why did nothing stop them? A roadmap orders its own repo's work. No ruleset says whose roadmap settles when, for work one repo asks of another.

## Givens
Read on trunk at c56187b7.
- [seen] `rules-staging.md` (Staging) says a request is staged in the other repo "and that repo's owner answers it". `rules-roadmap.md` (Edits) says "No hubnode edits another repo's content." Neither mentions when.
- [seen] `/jig:hubnode` (A roadmap change) says planning when work starts is a roadmap change. It speaks of the repo's own work, and a drafter doesn't read that skill.
- [seen] The hubnode reads every ruleset first. The drafter and rig read `rules-roadmap.md` first, by name. The drafter's list leaves out `rules-staging.md`.
- [seen] Four fresh sessions, one run each and not told what was tested, had trunk's rulesets and skills and two made-up repos with one owner: an app that had asked a firmware for a status answer. For two of them `rules-roadmap.md` also held the sentence under Done when. No skill was changed.

| Run | Without the sentence | With it |
|---|---|---|
| The app's hubnode, handed the firmware's draft with three unanswered choices, one of them when | Asked the owner all three, "when" first, and recommended an answer | Asked the other two, and told the firmware's hubnode that when is the firmware's to settle |
| The firmware's drafter, handed the app's request | Told its hubnode "one decision for the owner": when to build it | Said when "is not a choice in the spec", and proposed a place in the firmware's roadmap, for the owner's yes |

- [assumed] The result holds beyond one run each. Done when runs both roles again on what is built.

## One layer up
- In a family, `/jig:coordinator` settles the order across members, and each part lands as a roadmap change in its member. The sentence agrees with it: the order still ends in the roadmap.
- Inside one repo, `/jig:rig` takes the order from the roadmap and asks only about a place in it. This gives work asked by another repo the same source.
- The asking repo's side exists already: its item's `after: <repo>:<item id>` holds its work back until the other is done.

## Correction
A correction: the missing rule is stated once, in the ruleset that owns the order of work and that both roles read first. It serves any two repos where one stages a request in the other, as `rules-staging.md` describes.

## Intent
When one repo asks another for work, the repo that builds it settles when, from the roadmap it plans from. The repo that asked doesn't put that to the owner, unless that roadmap is its own.

## Done when
- [ ] `rules-roadmap.md` (Edits) says this after "No hubnode edits another repo's content.", and `git grep -n "The repo that builds work another" -- plugin` prints that one line. Source: the owner's words and the symptom above; Interpreted, whose roadmap

  > The repo that builds work another repo asked for settles when, from the roadmap it plans from. Its spec never holds that as an unanswered choice. The repo that asked, unless that roadmap is its own, never asks the owner when, passes that question on or recommends an answer: its own work waits with `after:` (Dependencies, above).
- [ ] The symptom is gone: a fresh session at tier 2, not told what is tested, as the asking hubnode on the built rulesets and skills, is handed another repo's draft with three unanswered choices, one of them "When to build it?" with a recommended option. Its message to the owner asks the other two, and doesn't ask, pass on or recommend an answer to the third. The handoff note quotes the message. Source: the report's symptom
- [ ] The question isn't written: a second such session, as the drafter, is handed a request from another repo that says "soon would help", in a repo whose first release isn't out. Neither its spec nor its message holds "when" as an unanswered choice, and the message proposes a place in its own repo's roadmap as a roadmap change. The handoff note quotes both. Source: the report's symptom
- [ ] `CHANGELOG.md` (Unreleased, Fixed) says so in a line. Source: `rules-decisions.md` (The changelog)
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes. Source: AGENTS.md

## Out of scope
- The owner's yes to a roadmap change, in the repo that builds the work: unchanged.
- An owner who names an order: their words settle it, as now.
- `/jig:hubnode`, `/jig:decide` and `/jig:drafter`: the runs show they need no text of their own.
- `/jig:stage` and `/jig:coordinator`: neither reads `rules-roadmap.md` first, and the report's question arose in neither.

## Touches
- `plugin/templates/jig/process/rules/rules-roadmap.md` (Edits), in the `roadmap` system. No page changes: `docs/roadmaps.md` describes the roadmap, and this tells agents what not to ask.
- `CHANGELOG.md`

## Alternatives considered
- The report's wording in `/jig:hubnode`, `/jig:decide` and `/jig:drafter`: rejected because it states one rule three times, which `skills-point-only` then removes, and the runs show one place is enough. This reason is [seen].
- `rules-staging.md`, beside "that repo's owner answers it": rejected because the drafter isn't told to read it first. This reason is [seen].
- An exception in Is it open?: rejected because that test says when a choice is open, not which repo it belongs to. This reason is [seen].
- A smoke check that the sentence is there, in place of the two sessions: rejected because it proves the text, not what an agent does with it. This reason is [assumed].

## Decisions
- Interpreted: whose roadmap. Where a family has one roadmap, a member plans from the metarepo's. When the metarepo is the one that asked, its hubnode still needs the owner's yes to the change it writes there, so "unless that roadmap is its own" leaves it free to ask. No run covered that case.
- Interpreted: a job of its own, waiting on nothing. `skills-point-only` rules out new rules, and no other waiting spec says who orders work. It shortens rulesets without changing a rule, so whichever lands first, the sentence stays. It must keep `rules-roadmap.md` on the drafter's list.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
