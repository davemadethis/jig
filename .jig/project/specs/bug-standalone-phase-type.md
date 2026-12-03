# bug-standalone-phase-type: a stand-alone repo reads "Widget Alpha" as Prototype

Source: a repo on jig, 2026-12-02 (staged as feedback-2026-12-02-product-alpha-reads-production.md): "Why does Widget alpha read as production, that doesn't seem right, alpha is what makes it a prototype phase and it is proceeded by its product name." ("Widget" stands in for the product's name.)

Every example below is a repo named Widget, whose `docs/glossary.md` holds `# Widget` with `Repo: Widget` and `Kind: software`.

## Why
1. Why does `Widget Alpha` read as Production? jig looks up the whole name, "Widget Alpha". It isn't a Greek letter, so it falls to Production.
2. Why isn't "Widget" taken off first? jig only takes off a product listed in `Family.owners`, and here that list is empty.
3. Why is it empty? `Family.__init__` fills it only in a metarepo, or in a pararepo that plans from its metarepo. Every other repo returns first.

Root: `owners` answers two questions, "which repo owns this product's work?" and "which words at the start of a name are a product?". A stand-alone repo has no answer to the first, so it gets none to the second.

## Givens
- [seen] In a throwaway Widget repo on this trunk's `jig.py`, `Widget Alpha` prints `Production, current`. `--type prototype` prints "nothing in the roadmap matches", and `show` and `--json` also say Production.
- [seen] `Widget Pilot A` reads Production. Plain `Alpha`, `Pilot A` and `Launch` read Prototype, Pilot and Production.
- [seen] The order check is wrong both ways. `Widget Alpha` then `Pilot A` is refused, though it is in order. `Widget Launch` then `Widget Alpha` commits, though it is not.
- [seen] `jig update`'s dry run misses that second case too.
- [seen] `jig init` writes `# Widget`, `Repo:` and `Kind:` in a stand-alone repo's glossary. `Family` already reads that glossary, for labels.
- [seen] A metarepo with the product Widget reads `Widget Alpha` as Prototype.
- [seen] A pararepo that still keeps its own roadmap has the same bug. It takes the same early return.
- [seen] `products: ["Widget"]` in a stand-alone roadmap is refused. That is the rule ("A stand-alone repo keeps one roadmap with no product level in it"), not this bug.
- [seen] `phase_type` is called in two places: `type_problems` (the order check) and `roadmap_full` (what is printed and filtered).
- [seen] `type_problems` is called in four: `roadmap_problems`, the hook on trunk, the hook on a metarepo's `propose/` branch, and `jig update`'s dry run.
- [seen] A trial of the fix below, in a scratch copy, gave every result in Done when that a throwaway repo can show.
- [seen] With the trial, smoke sections `phase_types`, `roadmap`, `roadmap_edit`, `family`, `movein`, `glossary` and `update` passed: 489 passes, no failures. None of them has the new cases yet.

## One layer up
- The metarepo and pararepo branches do the same job and read the name right. They get `owners` from a glossary. The stand-alone branch reads its glossary and doesn't use it for this.
- `glossary_products` already lists a glossary's products, without deciding who owns them. The fix uses it as it is.

## Correction
A correction, not a workaround: it changes what jig knows when it reads a name.

Give `Family` a second list, the product names a phase's name may start with:
- in a repo that plans from its own roadmap (`kind == "own"`), the products of its own glossary;
- in a metarepo, or a pararepo planning from one, `owners`, as today.

Use that list for a phase's type only, and only when the type would otherwise be Production. So a name that reads Prototype or Pilot today never changes. `owners` stays empty where it is empty now.

## Intent
A phase named for its product, such as `Widget Alpha`, reads by the words after the product's name in every repo, as `rules-roadmap.md` (Types) already says.

## Done when
All in a stand-alone Widget repo unless the line says otherwise.

The report's symptom is gone:
- [ ] `jig roadmap` prints `Widget Alpha  Prototype, current`. `--type prototype` keeps it, and `show` and `--json` say Prototype.
- [ ] `Widget Pilot A` reads Pilot, `Widget Launch` Production, and `widget BETA` Prototype.

The order check uses those types (this shows the fix runs):
- [ ] On trunk, a commit with `Widget Launch` above `Widget Alpha` is refused, naming `Widget Alpha (Prototype)`. If it is already there, `jig roadmap` reports it and exits 1, and `jig update`'s dry run lists it.
- [ ] On trunk, a commit with `Widget Alpha` above `Pilot A` passes.
- [ ] One commit that adds both `# Widget` to the glossary and those two phases to the roadmap passes: the hook reads the glossary in the commit, not trunk's old one.

Nothing else moves:
- [ ] `1.0.0` reads Production, and so does jig's own roadmap's `1.0.0`. Plain `Alpha`, `Pilot A` and `Launch` read as today.
- [ ] `Other Alpha`, `Widgets Alpha`, and `Widget Alpha` in a repo with no glossary read Production, as today.
- [ ] With products named `Beta` and `Pilot`, a phase named just `Beta` still reads Prototype, and `Pilot A` still reads Pilot.
- [ ] All the phases are still one list. With `Widget Alpha`, `Widget Launch`, `1.0.0`, only the first is current, and `Widget Launch` above plain `Alpha` is refused.
- [ ] Also with a `# Widget Board` product of `Kind: hardware`: `Widget Board Alpha` reads Prototype, and is refused below `Widget Launch`.
- [ ] `"products": ["Widget"]` in the roadmap is still refused, and `--product Widget` still says the roadmap has no products.
- [ ] If `# Widget` says `Repo: Elsewhere`, scopes still read `open`, not `unknown`, and no unknown owner is reported.
- [ ] A pararepo that keeps its own roadmap reads `Widget Alpha` as Prototype. A metarepo, and a pararepo planning from it, read every phase as today.
- [ ] check and the smoke sections `phase_types`, `roadmap`, `roadmap_edit`, `family`, `movein`, `glossary` and `update` pass, with the cases above added to `phase_types`.

## Out of scope
- `owners` must not change in a stand-alone repo. These read it and keep their answers: which `products` entries are accepted (`roadmap_file_problems`, `roadmap_owners`); whose work is whose (`ours`, `may_change`, `heading_owner`, `work_owner`, `page_home`, `pages_of`); a scope's `unknown` state; which phase is current; and the `--product` and `--owner` filters.
- `--phase alpha` finding `Widget Alpha` in a stand-alone repo. That short form belongs to a roadmap with products. Today jig refuses it and lists the real names, so nobody gets a wrong answer.
- A glossary-only commit that adds or removes a product and so puts existing phases out of order isn't refused. The rule checks order when the roadmap changes. `jig roadmap` reports it at once, and the next roadmap commit is refused until it's fixed.

## Touches
- `plugin/templates/jig/jig.py`: `Family`, `phase_type`'s two callers, `type_problems` and its four callers. Not the push, release or provenance code the open job push-privacy is changing.
- `plugin/templates/jig/process/rules/rules-roadmap.md` (Types: where a stand-alone repo's product names come from, and that its phases are one order)
- `docs/records.md`, `docs/glossary.md § Phase` (the same, in a sentence each)
- `tests/smoke.sh` (`sec_phase_types`)
- `CHANGELOG.md` (Fixed)
- `marketing/FEATURES.md` (the row "Phase types and roadmap filters"; the file isn't in git)

## Alternatives considered
- Fill `owners` in the stand-alone branch — rejected because a trial broke other things: two phases current at once, `Widget Launch` above `Alpha` accepted, scopes `unknown` when `Repo:` names another repo, a lone `Beta` turned Production when a product has that name, and `update` still missing the order — this reason is [seen]
- Read the last word of any name — rejected because `Launch pi` would become a Prototype — this reason is [seen]: `pi` is in jig's list of Greek letters
- Take off only the repo's own software product, not its hardware — rejected because the rule says "after any product term", and a board's phase would keep this bug — this reason is [seen]
- A separate order for each product in a stand-alone repo — rejected because the rule gives it one roadmap with no product level — this reason is [seen]
- Name the phase plain `Alpha` — rejected because it's a workaround, and the owner of the reporting repo wants the product's name in it — this reason is [assumed]: from the report

## Decisions
- The order check stays one order for the whole stand-alone roadmap. Cost: a repo with a hardware product whose `Widget Board Alpha` sits below `Widget Launch` commits today, and will be refused until it moves. `jig update`'s dry run names it first.
- The product is taken off only when the whole name reads Production, so a product named for a Greek letter, or named `Pilot`, can't change a phase that reads right today.
- General?: yes. `jig init` writes the product into every stand-alone repo's glossary, and putting the product's name in front of a phase is how the rules' own examples read.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
