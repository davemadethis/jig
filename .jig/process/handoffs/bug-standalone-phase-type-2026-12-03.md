# Handoff: bug-standalone-phase-type

Commit: 32993452d73f8dee48b3d425a21275549ce0b26e
Date: 2026-12-03
Spec: .jig/project/specs/bug-standalone-phase-type.md
Source: a repo on jig, 2026-12-02 (staged as feedback-2026-12-02-product-alpha-reads-production.md): "Why does Widget alpha read as production, that doesn't seem right, alpha is what makes it a prototype phase and it is proceeded by its product name." ("Widget" stands in for the product's name.)
Deferred: .jig/process/deferred/bug-standalone-phase-type.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
A phase named for its product, such as `Widget Alpha`, reads by the words after the product's
name in a repo that plans from its own roadmap. The names come from that repo's own glossary
(`Family.phase_terms`). `owners` is unchanged, so the roadmap still has no product level there.

## Done-when evidence
On 3299345, the synced commit. Every item is a `product phases` test in `phase_types` unless it says otherwise.
- `Widget Alpha  Prototype, current`, `--type prototype`, `show`, `--json`: PASS
- `widget BETA`, `Widget Pilot A`, `Widget Launch`, `1.0.0`, `Other Alpha`, `Widgets Alpha`, one current phase: PASS
- `Widget Alpha` with no glossary reads Production: PASS
- `Widget Launch` above `Widget Alpha` refused; reported by `jig roadmap`, exit 1; listed by update's dry run: PASS
- `Widget Launch` above plain `Alpha` refused: PASS
- `Widget Alpha` above `Pilot A` passes, in one commit with the glossary; the hook reads the commit's glossary: PASS
- Plain alpha, `Pilot A`, `Launch`: the section's older tests, PASS
- jig's own `1.0.0`: `python3 plugin/templates/jig/jig.py roadmap` on 02dab5f's code printed `1.0.0  Production, current`
- Products named `Beta` and `Pilot`; `Widget Board`; `"products"` and `--product` refused; `Repo: Elsewhere`: PASS
- A pararepo keeping its own roadmap; a metarepo and a pararepo planning from it: PASS
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0, no output
- Sections run: `phase_types roadmap roadmap_edit family movein glossary update`: 504 PASS, no FAIL, exit 0. Not run: the other sections `jig next` names, left to the complete check.

## Review
Round 1, review-work ..02dab5f: 0 blocking, 1 should-fix, 1 optional; taken: 1 should-fix, 0 optional; deferred: 1.
The should-fix and the deferred row are ab23518, docs only, waived:
- `CHANGELOG.md`, the `**Breaking:**` line: that such a roadmap is refused, and where update names it, is `type_problems`, called by `roadmap_rules` (the hook) and by update's dry run.
- `.jig/process/deferred/bug-standalone-phase-type.md`, one row: update's dry run reads the glossary (`read_after(GLOSSARY)`) as it is before the `Owner:` rewrite (`rewrite_owners`).
Then a sync of main, 3299345: `jig sync` resolved `CHANGELOG.md` itself; nothing was resolved by hand.

## Fold-in
- [x] docs/commands.md — no change because it says nothing about how a phase's type is read
- [x] docs/hooks.md — no change because it says nothing about how a phase's type is read
- [x] docs/jobs.md — no change because it says nothing about how a phase's type is read
- [x] docs/metarepos.md — no change because it says nothing about how a phase's type is read
- [x] docs/records.md — updated
- [x] docs/workflows.md — no change because it says nothing about how a phase's type is read

## Shared files changed
- plugin/templates/jig/jig.py: the fix
- plugin/templates/jig/process/rules/rules-roadmap.md, docs/records.md, docs/glossary.md: where the product names come from, and that the phases are one order
- tests/smoke.sh: the new cases, in `sec_phase_types`
- CHANGELOG.md: Fixed, with a Breaking line

## Test by hand
In a stand-alone repo whose glossary has `# Widget`, with a phase `Widget Alpha`: `python3 .jig/jig.py roadmap` prints it as Prototype.

## Left
Nothing.
