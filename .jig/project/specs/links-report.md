---
id: 01MAK8E1Y5D029E81WESM3CTGW
target: jig
kind: spec
change: new
destination: .jig/project/specs/links-report.md
source: the owner / 2026-12-23
after: cites-list.md, moves-by-hand.md
---
# links-report: one report of what ties this repo to others, which every repo opens with

Source: the owner, 2026-12-23: "the blockers report still helps." On its shape, put to him as one design: "Agreed on your report design."

Build after `cites-list`
Build after `moves-by-hand`

## Intent

One command shows what ties a repo to other repos and what is unsettled there: cited text that changed, waits across repos with both ends' states, and item ids that are in two repos or in none. `jig rig` and `jig status` open with its count, so the repo that can clear something sees it without anyone having gone looking.

## Givens

- `[seen]` `jig family`, which reported what a family had let sit, is removed by `family-machinery-goes.md`.
- `[seen]` `cites-list.md` gives each repo its rows and their changed, missing and behind states. `roadmap-entries.md` gives an entry a wait on an item in another repo. `moves-by-hand.md` makes a move two items that name each other.
- `[seen]` Items carry ids that are the same wherever the item goes. Pages and numbered decision records carry none.
- `[seen]` The owner's worry about roadmaps held apart: "I still think it could have hidden blockers stopping work without coordinators involved."

## Decisions

The owner, 2026-12-23, each quoted:

- "the blockers report still helps."
- "report adds id checks."
- It is not a family's report. On checks that follow what is named: "That makes it not a "family report" any more, though." It is named the links report, to which he answered "yes".
- It reads any repo a wait or a cite names, inside a family or not. To that proposal: "yes"
- It shows cites across repos. "Family-wide view in the family report makes sense now."
- One command, this repo by default, one flag to widen, the count opening rig and status, no flag per function. "Agreed on your report design."

Filled in by the trim session:

- The owner, 2026-12-24: "commands are jig cites and jig links". The command is `jig links`. With no flag it prints what concerns this repo: its changed, missing and behind cites rows; its waits on other repos, each with both ends' states; and what other repos on this machine wait on it for or cite in it and have not re-read. `jig links --all` prints the same for every repo reached from this one through what is named.
- `Interpreted:` A repo is reached when a wait, a cite, a `head` or a `moved-from:` names it, or it names the same `head` as a reached repo, and it is on this machine. A named repo that is not on the machine is listed once as not reached.
- `Interpreted:` Across repos it reports, and refuses nothing: a ring of waits; a wait whose other end does not exist; a move left half done, which is a `moved-from:` item that is done in the receiver while the sender's item waiting on it has not started; the same item id in two repos; and a roadmap entry whose id is in no reached repo. Ids are compared for exact equality only.
- `Interpreted:` For each scope other repos wait on, it prints how many wait and whether the scope is taken.
- `Interpreted:` `jig cites` prints this repo's cites rows from the same list and no second version. `jig rig` and `jig status` open with one line giving its count, and print nothing when the count is zero. `--json` on each carries the list.
- `Interpreted:` The coordinator's part stays judgment: which blocker first, whether a wait is still real, and a wait that should exist and nobody wrote. The report gives it the facts.

## Done when

- [ ] With two throwaway repos, one citing a file in the other, changing the file makes `jig links` in the citing repo list the row, and `jig links` in the cited repo list the citing repo as not having re-read it; after a re-stamp both list nothing (smoke).
- [ ] A wait from an entry in one repo on an item in the other is printed in both with both states (smoke).
- [ ] A ring of two waits across the two repos is reported by `jig links --all` in either (smoke).
- [ ] A `moved-from:` item done in one repo, with the other repo's item that waits on it not started, is reported as a move left half done; an ordinary wait whose other end is done is not (smoke).
- [ ] An item id present in both repos is reported, and so is a roadmap entry whose id is in neither (smoke).
- [ ] A repo named by a wait and absent from the machine is listed as not reached, and nothing about it is reported as wrong (smoke).
- [ ] `jig rig` and `jig status` open with the count when it is above zero and print no line for it at zero; `jig rig --json` carries the list (smoke).
- [ ] `jig cites`' list and `jig links`' are produced by one function (a plain search finds one).
- [ ] `docs/commands.md` and `marketing/FEATURES.md` have their rows for `jig links`.

## Out of scope

- Refusing a commit, gate or release on what the report finds. `jig release`'s refusal on a changed or behind cites row is `cites-list.md`'s.
- Fetching or cloning a repo that is not on the machine.
- Reading a repo that runs another jig flavor: that needs the other flavor to state its waits and cites where this report can read them, which the interoperability contract is to say.
- Finding a mention that is neither a cite nor a wait, such as a path in prose.

## Touches

- `plugin/templates/jig/jig.py` (a new `links` part; the `cites` part, `cmd_rig`, `cmd_status`)
- `plugin/templates/jig/process/rules/rules-roadmap.md`, `rules-docs.md`
- `plugin/skills/rig/SKILL.md`, `plugin/skills/hubnode/SKILL.md`
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (a new `links` section; `rig`)

## Alternatives considered

- A report per kind of link, or a flag per function: rejected by the owner in favour of one command, "Agreed on your report design." Reason is [seen].
- Keep it a family's report: rejected because a cite or a wait may name any repo; the owner, "That makes it not a "family report" any more". Reason is [seen].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
