---
id: 01MA26XHVVXRJFCKPZ6P7NH5VM
kind: spec
target: this
change: new
destination: .jig/project/specs/meta-para-shape.md
source: the owner, a family's coordinator session, 2026-12-03 (staged as meta-para-shape.md)
---
# meta-para-shape: jig defines what a metarepo holds and what a pararepo holds, and survey flags what breaks it

Source: the owner, a family's coordinator session, 2026-12-03 (staged as meta-para-shape.md)

Source: the owner, 2026-12-03, in a family's coordinator session: "What specs would you recommend staging to jig to get the updated meta/para relationship we want in the next jig version and to add a skill for the meta to use in managing the other hubnodes to align their roadmaps, etc." On the coordinator's first recommendation: "1. agree". Reported from a fork of that session: "I want products to fit a shape that jig defines, so this would be an update to jig that made the meta and para work in this way."

What the owner agreed to, as the coordinator wrote it:
- "The meta holds only what belongs to no single product: the split itself, rules binding several products with no artifact, the one roadmap and its cross-product waits, which versions work together, products with no repo, and the record of settlements."
- "A contract with an artifact is led by the repo holding the files and tests; the others cite it."
- "The glossary's product entries carry Repo and Kind; a term lives where its code is."
- "`jig survey` and `jig family` should flag what breaks the shape: a meta scope restating a para's work, a queue for another repo, a term owned elsewhere, a decision about one product."

## Intent
Every family's repos fit one shape jig defines, so no family writes its own charter. The metarepo holds only what belongs to no single product; a contract with an artifact, and every decision, term and page about one product, lives in the repo that builds it; survey and `jig family` name what breaks that.

## Done when
- [ ] `rules-metarepo.md` (What the metarepo holds) states the shape: the six things a metarepo holds, as quoted above, and what it never holds (a contract with an artifact, a decision, term or product description about one product, a scope restating a pararepo's work, a queue of another repo's work, a parked feature of an existing product). It says a contract with an artifact is led by the repo holding its files and tests, and the others cite it.
- [ ] The stage skill's rule for choosing a target sends a contract with an artifact to the repo holding it, not the metarepo.
- [ ] The glossary template's product entry has `Repo:` and `Kind:` lines, and a term whose code lives in a pararepo is that pararepo's (smoke: the glossary check accepts both lines).
- [ ] In a metarepo, `jig survey` and `jig family` list each of: a glossary term whose `Repo:` is a pararepo; a decision record or idea whose product is one pararepo's; a staged item whose target is a pararepo; a scope holding only one pararepo's items with text of its own beyond their order (smoke: a stock metarepo with one of each is listed, a clean one lists nothing).
- [ ] Each listing names its fix (move it with `jig move`, or point to its home) and refuses nothing.
- [ ] `marketing/FEATURES.md` has a row for the family shape, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `family` and `survey` smoke sections pass while building.

## Out of scope
- Moving any family's existing content into the shape: the owner rules per family, in that family's sessions.
- Pins and required updates: `lighter-pinning`, which builds on this shape.
- The coordinator: `coordinator-subnode`.

## Touches
- `plugin/templates/jig/process/rules/rules-metarepo.md` (What the metarepo holds), `rules-pararepo.md` (where it points to it)
- `plugin/skills/stage/SKILL.md` (choosing a target)
- `plugin/templates/jig/process/templates/glossary-product.md`
- `plugin/templates/jig/jig.py` (`cmd_survey`, `cmd_family`)
- `tests/smoke.sh` (`family`, `survey`), `docs/metarepos.md`, `marketing/FEATURES.md`

## Alternatives considered
- A charter page per family: rejected by the owner, "I want products to fit a shape that jig defines". [seen]
- Refuse what breaks the shape at commit: rejected, since every existing family breaks it today and the owner rules per family what moves. [seen: the request's Open]

## Decisions
- Answered: the others "cite" a contract with an artifact, the coordinator's word the owner agreed to; the fork's "pin" was not agreed. So no pin between siblings exists (`lighter-pinning` builds on this). The owner, 2026-12-18, on hearing this flagged: "no big changes to meta/para as far as I know". It moves nothing and refuses nothing (Out of scope); no pin between siblings exists today either.
- Interpreted: a glossary term whose code lives in a pararepo has no entry in the metarepo's glossary; the pararepo's entry is its home, and `jig family` lists terms across the family.
- Interpreted: "a glossary term whose `Repo:` is a pararepo" is each `##` feature and `###` term under a product whose `Repo:` names a pararepo, but one carrying `Binds:`, which binds several products. The product heading itself stays: which repo builds which product is the split, and the roadmap reads it. Rejected: listing the product heading, which would list every product of every metarepo. The hubnode, 2026-12-18: "Both readings stand".
- Interpreted: a record or idea's product is read from its Touches: a `docs/glossary.md § <term>` pointer is its product's repo, a `<pararepo>/<path>` pointer that pararepo, a page named for a product that product's repo, anything else the metarepo's; it is listed when every pointer reaches one pararepo. Rejected: a new product field on records, a template change the spec never asks for. The hubnode, 2026-12-18: "Both readings stand".
- Ruled: a metarepo with one pararepo may leave the roadmap to it; moving in is for a second pararepo, so one roadmap orders them all. The owner, 2026-12-21: "where a meta has one para, the para may hold it's own roadmap. The roadmap move-in is only necessary when there are multiple paras to coordinate, hence one roadmap makes that easier."
- Interpreted: under `item-ids` the metarepo's roadmap orders pararepo items by id, which is the "one roadmap" the shape keeps; a scope restating a pararepo's work is one with its own text beyond that order.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
