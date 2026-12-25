---
id: 01MANGK9NGG8AH6112ME4M248E
target: jig
kind: spec
change: new
destination: .jig/project/specs/archetype-templates.md
source: the owner / 2026-12-22
after: layers-and-layer-lint.md
---
# archetype-templates: `jig init --archetype <name>` seeds a project type's layers and doc layout from a template, so the tool itself stays universal

Source:
- The owner, 2026-12-22: approved archetype templates for a few project types (an embedded platform, a web app, a command-line tool, a library), each seeding that type's default layers and conventions, with every layer, role and hardware name living in a template and none in the tool.

Build after `layers-and-layer-lint`

## Intent

A new repo picks an archetype at `jig init`. The archetype writes the project type's default `layers` into `.jig/product/systems.json`, adds a short layout section to `.jig/process/process.md`, and nothing else; the owner and hubnode map the systems themselves. A repo that names no archetype is flat, as today. The tool's code has no knowledge of any archetype's contents: they are data in template files, so a new project type is a new template.

## Givens

- `[seen]` `jig init` already seeds from named templates in one case: `--genres product-ecosystem` writes a metarepo's genre folders from a template (`jig.py:5922`, `:8870`, `GENRE_TEMPLATES`). There is no `--archetype` today and no archetype concept anywhere in `plugin/`, the rules or the specs.
- `[seen]` Opt-in domain content ships as templates and an opt-in ruleset: `rules-data.md` for `data`, `process/templates/hardware.md` for a board page, and the staged `firmware-domain-ruleset.md`.
- `[seen]` `layers-and-layer-lint.md` (queued) adds the `layers` schema this seeds, with no default names in `jig.py`.
- `[seen]` Phases are typed by name: a Greek letter is Prototype, `Pilot <name>` is Pilot, any other is Production, and the order within a product runs Prototype, Pilot, Production (`rules-roadmap.md:105`). A phase's `exit` is a checklist the owner ticks.
- `[seen]` `reference_files` in the config chooses whether datasheet PDFs are committed or ignored (`rules-docs.md:208`).
- `[seen]` `jig release` tags `vX.Y.Z` and takes the version from "the last tag" (`rules-release.md:29–30`). `rules-docs.md` (its section on a docs-only repo, where `family-machinery-goes.md` folds the old metarepo rules) is where a rule about what tags a docs repo may make now lives; it binds a docs-only repo only.
- `[seen]` A page's folder holds the files the page links (`rules-docs.md:159`); Markdown elsewhere is a stray unless `not_docs` names it.

## Decisions

- `Interpreted:` **Where they live.** `plugin/templates/jig/archetypes/<name>/` holds `archetype.json` (its `layers`, with `allow_depends`, `pure` and `default_check`; any `not_docs` globs; any config keys) and `process-section.md` (the layout notes written into `process.md`). `jig init --archetype <name>` reads a name only from that folder and lists the available names when given an unknown one. Without `--archetype`, nothing changes.
- `Interpreted:` **What init writes.** The `layers` from `archetype.json`, the `not_docs` it lists, and one section in `process.md`. It creates no system, no page and no folder. Adopting an archetype in a repo that already exists is a numbered hand step the dry run of `jig update` lists, never a conversion.
- `Interpreted:` **Four templates ship:** `embedded-platform`, `webapp`, `cli` and `library`. The last three are small: a few layers with a one-line purpose each, or none where the project is flat. All four are editable seeds, not rules.
- `Interpreted:` **`embedded-platform`** seeds six layers, **Option A**: `core` (`pure: true`, `allow_depends: []`), `sdk` (`[core]`), `os` (`[core, sdk]`), `roles` (`[core, sdk, os]`), `boards` (`[core, sdk, os, roles, hardware]`) and `hardware` (`[]`). **Hard invariant: `roles` never lists `boards` or `targets`.** `allow_depends` is a ceiling, so a reusable board-support system omits `roles` from its own `depends` and the lint cannot tell it apart from a composition root that does list it. These names appear only in this template, and its `archetype.json` also sets `"firmware": true` in the config, which is the opt-in key `firmware-domain-ruleset.md` reads. Its `process-section.md` says, as guidance:
  - `roles/` holds the deployable device or OS personalities. Host-agnostic snap-on mods sit in `roles/mods/<mod>/`, `hardware/mods/<mod>/` and a shared `common/`; assemblies that belong to one host sit under it, `roles/<product>/<subrole>/` and `hardware/<product>/<fixture>/`. A layer folder is a namespace and adds no level (`layers-and-layer-lint.md`).
  - A custom board is a system in the `hardware` layer; a board with several processors is two or more systems in `boards` that depend on it; an off-the-shelf board is a `boards` system with no hardware dependency. `reading-list` and the proportional checks follow `depends`.
  - **Option B, for shared multi-role boards (documented here as the opt-in pattern, not seeded).** When one board-support package serves several roles, remove `roles` from `boards`' `allow_depends` and add a seventh layer, `targets`, listing every layer it reaches because the list is not transitive: `[core, sdk, os, roles, boards]`. A system in `targets` is a concrete (role × board) image. Then no board system can ever import a role, and `roles` still never lists `boards` or `targets`.
  - **Generations and validation.** A product evolves linearly in its `roles/<product>/` folder on trunk. A fabricated revision freezes the hardware system (`frozen-systems.md`), and its tag is the record. Gate criteria are the `exit` checks of roadmap phases (named `Pilot EVT`, `Pilot DVT` and so on so the order rule reads them), paired with a per-product `validation/<stage>/` folder of dossiers: pinned tags, bring-up guides and measured lab evidence. Those Markdown files sit in a page's folder or in `not_docs`.
  - **Binary artifacts.** Plain-text sources (design files, scripts, bills of materials, small check reports) stay on trunk; heavy regenerable binaries (3-D models, fabrication archives, PDFs) are kept out of git by `.gitignore` and `reference_files: ignore` and attached to a release by the repo's own `publish.sh`. Git LFS is an escape hatch, named, not built.
  - **Tags.** A hand-made spin tag must not be one `jig release` reads as "the last tag" (`rules-release.md:30`); the job confirms how it reads it and the template names a prefix that cannot be mistaken for a release. The docs rules' section on a docs-only repo binds that repo only.
- `Interpreted:` **No names in the tool.** `jig.py` reads `archetype.json` generically. A smoke check proves a fixture archetype with invented layer names works end to end.

## Done when

- [ ] `plugin/templates/jig/archetypes/` holds the four templates, each with `archetype.json` (valid against the `layers` schema) and `process-section.md`.
- [ ] `jig init --archetype <name>` writes the template's `layers` and `not_docs` into `systems.json` and its section into `process.md`, creates nothing else, and refuses an unknown name listing the available ones (smoke).
- [ ] A fixture archetype with invented names, added as a template file only, works with no change to `jig.py` (smoke).
- [ ] A smoke check validates the shipped `embedded-platform` template against the layer rules: no ring, `roles` lists neither `boards` nor `targets`, and its `archetype.json` sets `"firmware": true`. Its `process-section.md` documents Option B with the full non-transitive `targets` list.
- [ ] `jig init` with no `--archetype` is byte-for-byte what it is today (smoke).
- [ ] The `embedded-platform` section covers roles and mods, system patterns, generations and validation, binary artifacts and tags as above, with no repo name and no tool vendor's name outside commands a repo may run.
- [ ] `jig update`'s dry run names an archetype as an available hand step in a repo with none, and never applies it (smoke).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `init` and `update` smoke sections pass while building.

## Out of scope

- Any layer-aware lint, check or freezing logic: the three specs it builds on.
- Creating systems, pages or code for a project; mapping an existing repo to an archetype.
- Building release attachments or LFS support.

## Touches

- `plugin/templates/jig/archetypes/` (new: four folders)
- `plugin/templates/jig/jig.py` (`cmd_init`, the `update` dry run)
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (`init`, `update`)

## Alternatives considered

- `Interpreted:` **Archetypes as code in `jig.py`.** Rejected: every project type would need a release of the tool.
- `Interpreted:` **A ruleset per archetype.** Rejected here: layout guidance is a seed, and a rule belongs in a ruleset only where something holds it.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
