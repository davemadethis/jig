---
id: 01MANGK4YBMFCDHTY6NDPA966D
target: jig
kind: spec
change: new
destination: .jig/project/specs/interoperability-contract-cites-links.md
source: the owner / 2026-12-24
after: interoperability-contract-doc.md
---
# interoperability-contract-cites-links: add cites, links, cross-repo waits, moves and the family roadmap's states to `docs/interoperability.md` (step 2)

Source:
- The owner, 2026-12-24: "write it <repo>:<item id>".
- The owner, 2026-12-24: "the head reads each member's state, end messages go".
- The owner, 2026-12-23/24, in the Second Trim session: "yes move-in goes, settled." (as quoted in `moves-by-hand.md`), and "the row can stay" (as quoted in `cites-list.md`).
- The coordinator's decision panel, 2026-12-24 (a button selection, not typed words), `update1-proposed-items`: "Approve both Item 6 & Item 3 (Recommended)".

Build after `links-report`

Build after `interoperability-contract-doc`

## Intent

Add to `docs/interoperability.md` (from `interoperability-contract-doc.md`) the part of the contract that needs the cites, roadmap, move and links work: how a repo depends on another repo's text, how an item waits on another repo's item, how a move is staged, and what the read-only JSON carries about them. It waits for `links-report.md` so every command and key it names is built.

## Givens

- `[seen]` `cites-list.md` (queued) adds `.jig/product/cites.json`: a row per cited doc or section with `cite` (`<repo>/<path>`, with an optional `#<heading>`), `hash`, `at`, optional `guards` and optional `hold` (a tag of the cited repo), and the command `jig cites`; release refuses a changed, missing, behind or unreached row.
- `[seen]` `roadmap-entries.md` (queued) renames a scope's list `entries`, lets an item wait on one item in another repo, and has a family roadmap take each entry's state from the member that holds the item, read on this machine. `moves-by-hand.md` has a move staged into the receiver with `moved-from:`, and `jig staging check` refusing a half-move. `links-report.md` adds `jig links`, a report of what ties a repo to others, which refuses nothing.
- `[seen]` The first step of the contract (`interoperability-contract-doc.md`) names the registry, the declaration, staging, the `docs/` boundary, the read-only envelope and the command surface, and leaves these to this spec.

## Decisions

- `Interpreted:` **Cites.** A repo that relies on text in another repo says so in `<dir>/product/cites.json` (`cite`, `hash`, `at`, optional `guards`, optional `hold`). A row with `hold` set to a tag reads the cited text at that tag, and `<cli> cites path <cite>` gives it. **This is how another repo pins the contract page itself:** a held row for `jig/docs/interoperability.md` at a `jig` release tag, in the citing repo. The contract has no pointer grammar, no pin key and no `contract_paths`.
- `Interpreted:` **Links.** `<cli> links` prints what ties the repo to others (changed cites, waits with both ends' states, inbound waits and cites, half-done moves) and refuses nothing. It reaches every repo on the machine that names the same `head` as a repo it reached, so a run in a family head finds members nothing else names; a named repo not on the machine is listed once as `not reached`.
- `Interpreted:` **Waits.** An item waits on another repo's item by writing `<repo>:<item id>` in its `after:` (a colon, as the owner wrote it, not a slash). With the other repo not on the machine the wait cannot be read, and opening the item is refused, naming the repo as not reached.
- `Interpreted:` **Moves.** A move between repos is two specs: the staged half carries `moved-from: <sender>` and `staging check` refuses it when the sender holds no item waiting on its `id`; the sender's deletion spec waits on the receiver's half with `<receiver>:<item id>`.
- `Interpreted:` **The envelope.** `roadmap --json` also carries each wait on another repo's item and each `cites` row with its state (`ok`, `changed`, `missing`, `behind`, `not reached`), and lists a scope's entries under `entries`. A family's roadmap (its docs-only head's) takes each entry's state straight from the member that holds the item, read from that member's trunk on this machine when the roadmap is shown; an entry of a member that is not on the machine reads `not reached`. `open_jobs` carries each job's state. No end message, command, route or branch exists for reporting an item's end.
- `Interpreted:` **Surface.** `cites` and `links` join the command surface, each with one name and no alias.

## Done when

- [ ] `docs/interoperability.md` gains sections for items above, in the page's own form, with no project path, repo name or hardware vocabulary, and no `/` between a repo and an item id in a wait.
- [ ] The page names `cites` and `links` in the command surface, `<repo>:<item id>` as the wait form, `moved-from:` as the move header, the `roadmap --json` additions, and the held-row way to pin the contract.
- [ ] `marketing/FEATURES.md` mentions the added sections, before the change.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `docs` smoke section pass.

## Out of scope

- Implementing cites, links, waits or moves: the Second Trim specs do that.
- Reading another flavor's waits and cites when it states none (`links-report.md`'s out of scope).

## Touches

- `docs/interoperability.md`
- `marketing/FEATURES.md`

## Alternatives considered

- `Interpreted:` **A slash between repo and item id.** Rejected: the owner wrote the colon form.
- `Interpreted:` **Keep these in the first step.** Rejected: it would hold every spec that needs the first step behind the links work.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
