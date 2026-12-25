---
id: 01MAK8E19JQ4Z7RGPSXRGKSSC0
target: jig
kind: spec
change: new
destination: .jig/project/specs/moves-by-hand.md
source: the owner / 2026-12-23
after: roadmap-entries.md
---
# moves-by-hand: moving anything between repos is two specs and hand steps, checked by the one second reader

Source: the owner, 2026-12-23: "What if we want to move large parts of a repo into another one, would it be wise to keep and re-purpose move-in or could a staged spec do it by hand? I think staged could potentially work, especially if staged from the repo that is moving in." Then: "yes move-in goes, settled."

Build after `roadmap-entries`

## Intent

jig has no command that moves a record, a page, a section or a roadmap from one repo to another. A move is two specs: one the moving repo stages into the receiver, and the sender's own spec for deleting what moved, which waits on the first. The work is hand steps, read before it is committed by the same second reader that reads a staged batch, defined in one place.

## Givens

- `[seen]` `jig move` moves "a claim (an entry, a page, a section) to another repo of the family, one step per --apply", and `jig move-in` moves a pararepo's roadmap into the metarepo's. The `moving` section is 938 lines; `cmd_move_in` and its helpers are about 260.
- `[seen]` The second reader is text in the stage skill: a fresh worker that has not seen the author's reasoning, at tier 2, effort 2, which reports and edits nothing.
- `[seen]` A staged feedback report already carries `from:`, naming the repo it came from.
- `[assumed]` How much of the `moving` section moves things inside one repo, and so stays, has not been traced.

## Decisions

The owner, 2026-12-23, each quoted:

- "yes move-in goes, settled."
- "Move-in drops, but we need to handle what staging doesn't yet cover: confirmation and references especially."
- A move is two specs, the staged one naming its sender, and the staging check refusing a half with no other half. To that proposal: "yes"
- The check on the hand work is the second reader, and it is one thing: "duplicate how the second reader works", then "Better yet: don't duplicate, just call the same function"
- It works between any two repos. On the checks following what is named: "Yes if the checks follow whats named then they work for families or out of them."

Filled in by the trim session:

- `Interpreted:` `jig move-in` goes. `jig move` keeps only what moves a thing within one repo; if nothing in it does, it goes too.
- `Interpreted:` The staged half carries `moved-from:`, naming the sender as a feedback report's `from:` does: by its name, or outside the receiver's family by the token `jig repos` prints for it. The sender's spec for the deletion names the staged half in its `after:` as `<receiver>:<item id>`, the cross-repo wait `roadmap-entries.md` adds.
- `Interpreted:` `jig staging check` refuses a file with `moved-from:` when the sender is on the machine and holds no item waiting on this file's `id`, the item id its header carries. With the sender not on the machine it warns, naming it, and passes.
- `Interpreted:` Confirmation is the wait: the sender's deletion cannot open until the receiver's half is done. References are the hand steps: a plain search in both repos for the moved thing's id, path and name, each hit rewritten or listed in the spec as left alone, with the cites rows that named it re-stamped.
- `Interpreted:` The second reader is defined once, in `rules-staging.md`, as a section: who it is, what it is handed, the questions it answers (the five the stage skill lists today), and what happens with no reader. The stage skill and the hand steps of a move each point there and restate nothing.
- `Interpreted:` Before the sender's deletion is committed, the second reader is handed both specs and the diff of each repo, and answers whether anything that moved is now in both repos, in neither, or still named by its old place.

## Done when

- [ ] `jig move-in` is an unknown command. `jig move` with a target in another repo exits non-zero: as a refused target if the worker's trace finds `move` still does work within one repo, else as an unknown command. `docs/commands.md` matches whichever it is.
- [ ] `jig staging check` on a file with `moved-from:` passes when the sender holds an item whose `after:` names the file's id, and refuses when it holds none, naming what is missing (smoke, two throwaway repos).
- [ ] With the sender absent, the check warns and exits zero (smoke).
- [ ] The sender's deletion spec is not opened by `jig open` while the receiver's half is not done (smoke).
- [ ] `rules-staging.md` has one section defining the second reader, and a plain search finds its questions nowhere else in the rules or skills.
- [ ] The smoke sections `movein` and `moves` are gone, and `move` holds only what still exists.
- [ ] The handoff note gives the `moving` section's line count before and after.

## Out of scope

- Finding a move that was left half done, or an item id now in two repos: `links-report.md`.
- Moving text within one repo.
- Any code that rewrites references: they are found by search and changed by hand.

## Touches

- `plugin/templates/jig/jig.py` (`moving`, `staging`, the parser)
- `plugin/templates/jig/process/rules/rules-staging.md`, `rules-docs.md`, `rules-roadmap.md`
- `plugin/skills/stage/SKILL.md`, `plugin/skills/hubnode/SKILL.md`
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (`moves`, `move`, `movein`, `staging`)

## Alternatives considered

- Keep `jig move-in` and widen it to any large move: rejected by the owner, "yes move-in goes". Reason is [seen].
- Copy the second reader's instructions into the hand steps: rejected by the owner, "don't duplicate, just call the same function". Reason is [seen].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
