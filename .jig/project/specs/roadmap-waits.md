---
id: 01MA26XHVXC32RTW4RKFJ3ZGE4
kind: spec
target: this
change: new
destination: .jig/project/specs/roadmap-waits.md
source: a repo on jig, 2026-12-08 (jig-?feedback-2026-12-08-no-phase-entry-waits): "A No phase entry can't say what it waits on". The owner, 2026-12-08, there: "make them hard waits".
joined-from: 01MA2X5T9T0RKXVWDWPMCS0PTA
---
# roadmap-waits: an item says what it waits on, and every wait is hard

Source: a repo on jig, 2026-12-08 (jig-?feedback-2026-12-08-no-phase-entry-waits): "A No phase entry can't say what it waits on". The owner, 2026-12-08, there: "make them hard waits".
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-no-phase-entry-waits.md)
Source: the owner, 2026-12-03, in a family's coordinator session, item 4 of the staged move-in fixes request: "A wait on a scope with no phase should be flagged; it came up three times today."

Build after `one-header-reader`

## Intent
An item names what it waits on in its own `after:`, with the refs a scope's `after` takes, checked the same way. `jig open` starts nothing while something it waits on isn't done, and a phase or scope left waiting on a No phase entry is named.

## Done when
- [ ] An item's `after:` header may name a roadmap ref (`<phase>/<scope>`, `<phase>`, `<list>/<id>`, `<phase>/<scope>/<id>`) as well as an item's id. On trunk the hook refuses a ref naming nothing the roadmap has and a ring, as it does for a scope's `after` (smoke).
- [ ] In a throwaway roadmap, a No phase entry whose item says `after: <Product> alpha/<scope>` passes the hook, `jig roadmap show` draws it as waiting, and it stays blocked until the scope is done. A ref to a scope that doesn't exist is refused (smoke).
- [ ] `jig open` refuses a spec while anything it waits on, by its own `after`, its scope's or its phase's, isn't done, naming each wait (smoke).
- [ ] `jig roadmap` reports a phase or scope that waits on a No phase entry, since it can't close until the entry is placed or done (smoke).
- [ ] `rules-roadmap.md` (Dependencies) says an item's `after:` may name a roadmap ref and that every wait is hard.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `roadmap` and `open` smoke sections pass while building.

## Out of scope
- A flag or ledger that lets work start past a wait: see Decisions.
- A ring across products' roadmaps in different repos: each roadmap's own hook.

## Touches
- `plugin/templates/jig/jig.py` (`roadmap_rules`, the item header check, `cmd_open`, `roadmap show`)
- `plugin/templates/jig/process/rules/rules-roadmap.md` (Dependencies)
- `tests/smoke.sh` (`roadmap`, `open`)

## Alternatives considered
- Write the wait on the waited-on scope (`needed_by`), the report's workaround: kept, but it can't be read from the waiting item, which the report asks for. [seen]
- Put the wait in a scope's text: refused by the owner, "roadmap information doesn't go in text" (as the report gives it). [seen]

## Decisions
- `jig open --scope` went with stubnodes, so its lines went here; and it builds after `one-header-reader`, which rewrites the reader this adds refs to. The owner, 2026-12-24, on the wave plan that named this change: "Start the wave".
- Interpreted: no override flag. The owner, 2026-12-08: "make them hard waits"; and 2026-11-23: "I'd prefer to use existing processes and ledgers than create a new one". Starting early uses the path that exists: the owner takes the wait off the item or the roadmap entry (`jig roadmap --edit`, or the item's `after:` line, on trunk on the owner's mark), and that commit is the record.
- Interpreted: under `item-ids` "an entry waits on nothing itself" in the roadmap; the item's own `after:` header carries its wait, so the roadmap gains no field.
- Interpreted: `jig open --draft` opens a waiting spec: a draft writes a spec and builds nothing, and a wait stops building, not writing. The hubnode, 2026-12-25, overruling the worker's reading, that a draft is refused too because "`jig open` starts nothing while something it waits on isn't done" names no exception.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
