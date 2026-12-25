---
id: 01MAK8E0H3DVPZAH0B8RNR9D7V
target: jig
kind: spec
change: new
destination: .jig/project/specs/roadmap-entries.md
source: the owner / 2026-12-23
after: family-declaration.md
---
# roadmap-entries: a scope lists entries, `touches` and labels go, an entry may wait on an item in another repo, a family's roadmap is the docs repo's when it elects one, and it reads each member's state

Source: the owner, 2026-12-23: "simplest version to me is: if a family elects to have a roadmap in a docs repo, that roadmap is for the whole family, otherwise roadmaps are per repo." And: "so touches are already settled by specs, I think that means we can remove them from roadmap. drop labels also."

Build after `family-declaration`

## Intent

The roadmap says less and says it in one word. A scope's list is its `entries`. A scope carries no `touches` and no labels. An entry may wait on one item in another repo. A family that keeps a roadmap in its docs repo has that one roadmap for all its members, each of which holds its own items; any other repo holds its own roadmap.

Build after `roadmap-waits`, a spec already in this repo's specs folder, which gives an item its own `after:`.

## Givens

- `[seen]` A scope's list is the field `holds`, written by `jig roadmap hold` and `unhold`.
- `[seen]` `touches` was set on none of 158 scopes across two roadmaps read on 2026-12-23, and on four of four in a third, all naming one page. Labels are built (rules, a hook refusal, a report) and used on no scope in the three.
- `[seen]` Today only a scope carries a wait on another scope.
- `[seen]` A roadmap change from a pararepo reaches the metarepo's roadmap as a proposal today.
- `[seen]` A pararepo tells the metarepo that an item ended by a message on a branch `jig/messages/<repo>` in the metarepo's checkout, and `jig roadmap record` in the metarepo records it (the `ends across a family` part of `jig.py`, about 340 lines).
- `[assumed]` About 1,400 lines leave and 300 come in for the roadmap part. The design session's estimate for the one-file design, not traced.

## Decisions

The owner, 2026-12-23, each quoted:

- "if a family elects to have a roadmap in a docs repo, that roadmap is for the whole family, otherwise roadmaps are per repo."
- Only some families need one: "only families with more than one non-docs repo need their roadmaps combined in a docs repo. Every repo still holds it's own docs, specs, etc."
- Each repo holds its own items, and the family roadmap holds the order. To "Does each repo hold its own items locally, with only the order in the shared roadmap?": "yes"
- A wait that is staged and has not landed blocks nothing: "correct"
- "we can remove them from roadmap. drop labels also."
- "holds definitely sounds like "holds up" like they are dependencies or waits, that's a bad name. I like entries, keep it and we'll make sure it's used everywhere."
- An entry may wait on one item in another repo. To that proposal: "yes"
- `jig roadmap draft` and `jig roadmap edit` stay: "Why would we remove those commands? The hubnodes use them not me."

- The owner, 2026-12-24: "the head reads each member's state, end messages go"

Filled in by the trim session:

- `Interpreted:` The family roadmap takes an entry's state from the member that holds the item: that member's trunk, read on this machine when the roadmap is shown or checked. Nothing is sent and nothing is recorded in the head. A member that is not on the machine has its entries shown as not reached. `jig roadmap record`, the end messages and the code that sends, copies and records them go.
- `Interpreted:` Once `stubnodes-go.md` has landed nothing else rides a `jig/messages/` branch, so the branches and their push rules go with the end messages. The inbox, and `jig send` into it, stay.

- `Interpreted:` The field `holds` is renamed `entries`. `jig roadmap hold` and `unhold` keep their names: they are verbs for putting an entry into a scope, and the owner's objection was to the noun.
- `Interpreted:` A family elects a roadmap by its docs-only head having one. Then a member has no roadmap file of its own, `jig roadmap` in a member shows the head's, and with the head not on the machine it says so and shows nothing.
- `Interpreted:` A member changes the family roadmap by staging a `roadmap` file into the head, as any repo stages into another.
- The owner, 2026-12-24: "write it <repo>:<item id>". An entry's wait on another repo's item is written `<repo>:<item id>` in the item's `after:`. The colon tells it from the roadmap refs `roadmap-waits` gives the same line (`<phase>/<scope>`, `<list>/<id>`), which use a slash. The commit hook does not refuse it for naming nothing in this roadmap, and whatever reads a header's lists keeps it whole. It is hard, as every wait is. With the other repo not on the machine the wait cannot be read, so `jig open` refuses and names the repo as not reached, as release does for a cited repo (The owner, 2026-12-24: "release refuses, naming the repo").
- `Interpreted:` In one roadmap file a ring, a one-sided wait and a wait on nothing are refused at commit, as today. Across repos they are reported by `links-report.md`, since no commit sees both sides.
- `Interpreted:` `jig update`'s check lists a roadmap still holding `holds`, `touches` or a label. The hand step for each is a rename or a deletion.

## Done when

- [ ] A commit to a roadmap holding `holds`, `touches` or a label is refused, naming the field (smoke), and a plain search of `jig.py`, the rules and the skills finds no `touches` of a scope and no label of a scope.
- [ ] `jig roadmap` and `jig roadmap --json` print each scope's `entries` (smoke).
- [ ] An item whose `after:` names `<repo>:<id>` passes the commit hook beside a roadmap ref on the same line, and is not opened by `jig open` while that item is not done in the other repo, and is opened once it is (smoke, two throwaway repos).
- [ ] With the other repo absent, `jig open` refuses and names the repo as not reached (smoke).
- [ ] In a member of a family whose docs-only head has a roadmap, `jig roadmap` prints the head's roadmap, and the member holds no roadmap file (smoke).
- [ ] A `roadmap` file staged from a member into the head passes `jig staging check` and is applied by the head's session as any staged roadmap change is (smoke).
- [ ] With an item done in a member, `jig roadmap` in the head and in any member shows its entry done with no command run in between; with the member's checkout moved away it shows the entry as not reached (smoke).
- [ ] `jig roadmap record` is an unknown action, a commit that ends an item pushes nothing and prints nothing about a message, and a plain search of `jig.py` finds no `send_ends` and no `end_branch` (smoke).
- [ ] `jig roadmap draft` and `jig roadmap edit` work as before on the renamed field (the `roadmap_edit` smoke section passes).
- [ ] The smoke sections `labels`, `ideas_labels`, `touches` and `touches_terms` are gone or hold only what still exists, and `holds` is renamed.

## Out of scope

- What a decision record touches: a different `touches`, kept.
- The report of waits across repos: `links-report.md`.
- Moving a roadmap between repos: `moves-by-hand.md`.
- The roadmap chart and its filters, other than the label filter going.

## Touches

- `plugin/templates/jig/jig.py` (`roadmap`, `held work`, `the edit command`, `items`, `ends across a family` and `node messages`, removed where nothing else uses them, `cmd_open`, the commit hook, `update`)
- `plugin/templates/jig/process/rules/rules-roadmap.md`, `rules-staging.md`
- `plugin/skills/hubnode/SKILL.md`, `plugin/skills/rig/SKILL.md`, `plugin/skills/stage/SKILL.md`
- `docs/commands.md`, `docs/` roadmap page, `marketing/FEATURES.md`
- `tests/smoke.sh` (`roadmap`, `roadmap_edit`, `holds`, `labels`, `ideas_labels`, `touches`, `touches_terms`, `family_items`, `waiting`)

## Alternatives considered

- A roadmap per repo in every family, joined by cross-repo waits: rejected by the owner for families with more than one code repo, ""the picture" is one roadmap - that's a strong argument". Reason is [seen].
- Keep `touches` on a scope: rejected by the owner, "touches are already settled by specs". Reason is [seen].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
