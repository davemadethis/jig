---
id: 01MAXYSB5B6S9HM8XBX0QX8F0J
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-docs-only-and-designer-folder.md
source: the 0.24.0 retro, 2026-12-28
---

# Three small wrong answers

Source: the reviews of the 0.24.0 jobs. The owner, 2026-12-28: "settle the 0.24.0 findings as listed".

## Intent

A docs-only repo whose version tags were made by hand can still push. A docs-only head that sets a schema for its members is not read as holding a database. `jig designer` never makes a folder where a mount is missing.

## The findings

In the reviewers' words. Reproduce each on trunk before fixing it.

- **bug-one-judge**, round 2, should-fix: In a docs-only repo whose version tags were all made by hand, a direct commit published under such a tag is refused at every push and release, and can't be undone. Where: `jig.py`, `meta_problems`. Then: The cost of judging from the last release `jig release` made, a reading the hubnode accepted [seen]
- **family-declaration**, round 2, should-fix: A docs-only head told to set `data.schema` for its members is then read as a repo with a database: `jig update` offers `rules-data.md`, `jig survey` asks for the schema check, which it can't pass, and D24 may ask for a restored backup; `docs/data.md` says a repo with no database gets none of it. Where: `jig.py`, `data_repo`; `docs/data.md`; D1. Then: Only a head with no database whose member has one meets it, main already refused such a member, and a fix changes what counts as a data repo, which the spec leaves open [seen]
- **interoperability-contract-doc**, round 2, optional: A docs-only head that sets only `data.schema` is told by `jig survey` to add the schema check, as if it had a database. Where: `jig.py`, `data_repo`. Then: Outside a docs change; the deferred file of family-declaration already holds it [seen]
- **setup-config-access**, round 1, optional: A pair naming the designer's own folder, whose mount isn't there, lets `jig designer` make an empty folder at the mount's place and report success, because the mount's parent exists. Where: `cmd_designer` in `plugin/templates/jig/jig.py`. Then: It follows the spec's rule (a folder is made where its parent exists), and the skill pairs the designers' parent folder [seen]
