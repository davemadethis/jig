---
id: 01MANGK2YEFEZJW0YZPQYHYE2C
target: jig
kind: spec
change: new
destination: .jig/project/specs/three-folder-boundary.md
source: the owner / 2026-12-21
after: interoperability-contract-doc.md
---
# three-folder-boundary: mandate the `<dir>/{product,project,process}` layout, with `<dir>/process/config.json` the only standardized process file

Source:
- The owner, 2026-12-21: mandated a 3-folder top-level boundary (`<dir>/product/`, `<dir>/project/`, `<dir>/process/`) for every jig flavor, with only `<dir>/process/config.json` standardized across flavors and all other `process/` engine internals kept flavor-private.
- The owner, 2026-12-23/24, in the Second Trim session: "We just want jig to lack the old way and define the new way and test after update that the new way is followed" (so no old location is read).
- The owner, 2026-12-24, as quoted in `family-declaration.md:41`: "keys are docs_only, head, family and held".
- The owner, 2026-12-23: "1. this should be superseded by our new design in jig and the other flavors" (the config carries no `kind`).
- `Interpreted:` That the four required keys are `name`, `flavor`, `version` and `trunk`, and that `kind` is dropped, is the coordinator's brief; the owner's typed words do not name them.

Build after `family-declaration`

Build after `interoperability-contract-doc`

Build after `jig-modules`

## Intent

Amend the canonical interoperability contract (`docs/interoperability.md`, from `interoperability-contract-doc.md`) so every jig flavor organizes its dotfolder into the same three buckets, and have `jig init`, `jig repos` and `jig survey` verify that shape and read each registered repo's identity from `<dir>/process/config.json`. Everything else under `<dir>/process/` stays private to its flavor.

## Givens

- `[seen]` `family-declaration.md` (queued) gives the config's family keys (`docs_only`, `head`, `family`), keeps `visibility`, refuses `kind`, `type` and `members`, and has the registry hold a name and path only (`family-declaration.md:41,45`).
- `[seen]` `cites-list.md` (queued) adds an optional `held` key to the config, and the systems map already lives at `.jig/product/systems.json`.
- `[seen]` `tuneup-advisory-trigger.md` (queued) reads an optional `tuneup_snooze_until` from the config.
- `[seen]` `jig` has no `flavor` key in its config today (a search of `jig.py` for `"flavor"` finds none), and no queued spec adds one; this spec does.
- `[seen]` `load_repos()` already preserves every key an entry holds that it does not know.
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row per feature before the code lands, and defines `check.sh` and `tests/smoke.sh` as the quick and complete checks.

## Decisions

- `Interpreted:` This spec amends `interoperability-contract-doc.md` rather than editing it, and waits for `family-declaration.md` so the key list is settled first.
- `Interpreted:` **The three buckets** every flavor's `<dir>` (`.jig`, `.cjig`, `.fjig`) holds:
  1. `<dir>/product/`: durable product truth. Standardized: `decisions/`, `ideas/`, and, where kept, `systems.json`, `exports.json`, `cites.json` and `promises.md`. No old location of any of these is read.
  2. `<dir>/project/`: active work and inbox. Standardized: `staging/<slug>.md` with an optional sibling `<slug>/` folder, `notes/<slug>.md`, and `documents/<slug>.md` with `documents/documents.json`. Flavor-private work files (`specs/`, `jobs/`, `roadmap.json`, `jobs.json`) may also live here, and no cross-flavor reader depends on them.
  3. `<dir>/process/`: harness configuration and engine internals. Standardized: `config.json` only. Everything else (`rules/`, `rules.md`, `roles/`, `scripts/`, `templates/`, `state/`, handoffs, and similar) is flavor-private, and no cross-flavor reader may depend on any of it.
- `Interpreted:` **`<dir>/process/config.json` standard.** Required keys: `name`, `flavor` (`jig`, `cjig` or `fjig`), `version` (the layout version) and `trunk`. Optional keys: `docs_only`, `head`, `family`, `held`, `visibility`, `tuneup_snooze_until` (`YYYY-MM-DD`, at most 60 days out), `firmware` and `data` (only `data.schema`, the name of a database repo's schema, is standardized; `jig` already keeps it there, and a repo with no database omits it). Every writer preserves keys it does not know. The commit hook refuses `kind`, `type` and `members`, naming each. A public repo shipped from another may carry no config.
- `Interpreted:` **The launcher** is `<dir>/<flavor>.py`, at the `<dir>/` root; the dotfolder's `.gitignore` and a gitignored `worktrees/` folder may sit there too. The contract names no other launcher location.
- `Interpreted:` **`jig` adds the `flavor` key** with the value `jig`, and its hand step (set `flavor`, delete `kind`) is listed by `jig update`'s check, not converted.
- `Interpreted:` **Verification by command:**
  - `jig init` writes the three folders and a `config.json` with the four required keys.
  - `jig repos` reads a registered repo's name and flavor from `<dir>/process/config.json`, refusing one with a required key missing and naming the key. It prints `meta`, `para` or `ortho` as `family-declaration.md` derives them.
  - `jig survey` lists a repo whose `<dir>` lacks one of the three folders, or whose `config.json` lacks a required key, and reads `<dir>/product/systems.json` only.

- `Interpreted:` The specs the Givens call queued have merged, and so has `unified-exports`: the export list is `.jig/product/exports.json`, and an exported public carries no config. The hook already refused `kind`, `type` and `members`, and survey already read the systems map at `.jig/product/` alone and listed the old place, so this spec adds no code for either.
- `Interpreted:` "Refusing" a repo with a required key missing is `jig repos add`. Plain `jig repos` marks that repo's row with the key and its hand step and exits 0, `jig init` run again and `jig update` name the step, and no other command stops, so one repo that is behind never breaks another's commands. The commit hook doesn't ask for the four keys. A listed path with two dotfolders is handled the same way, and a repo with no config is taken as before.
- `Interpreted:` `<dir>` is found by one read-only function in the registry, for `jig repos` alone; `cross-flavor-interop` reuses it.
- `Interpreted:` An item's state in a repo of another flavor is asked through that repo's launcher (`roadmap --json`) and never read from its files. `cross-flavor-interop.md`'s Source reports the owner's mandate of 2026-12-19 that flavors read each other's work through a read-only JSON envelope and the target's own launcher. Private binds commands: a session investigating a flavor's tool may read that tool's files, as `/jig:feedback` does.
- `Interpreted:` There is no `init` smoke section: init's cases are in `board_split` and `rules`.

## Done when

- [ ] `docs/interoperability.md` states the three-folder boundary, the standardized contents of each folder, the `config.json` key list, and that every other file in `<dir>/process/` is flavor-private.
- [ ] `jig init` writes `<dir>/{product,project,process}` and a `<dir>/process/config.json` with the four required keys (smoke).
- [ ] `jig repos` reads name and flavor from `<dir>/process/config.json`, keeps every key it does not know, and refuses a repo whose `config.json` lacks a required key, naming it (smoke, with an isolated `JIG_CONFIG`).
- [ ] A commit to a config holding `kind`, `type` or `members` is refused, naming the key (smoke).
- [ ] `jig survey` lists a missing bucket or missing `config.json` key, and reads only `<dir>/product/systems.json` (smoke: present, absent, and only at the old place, which is listed as a leftover and not read).
- [ ] `marketing/FEATURES.md` has a row for the boundary, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `repos`, `survey` and `init` smoke sections pass while building.

## Out of scope

- Moving any other flavor's existing files into the layout: each flavor's own spec does that.
- Requiring any file in `<dir>/process/` other than `config.json`.
- Reading a legacy location: `jig update`'s check lists leftovers as hand steps.

## Touches

- `docs/interoperability.md`
- `jig`'s init, repos and survey code
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`repos`, `survey`, `init`)

## Alternatives considered

- `Interpreted:` **Keep `<dir>/process/` private to each flavor.** Rejected: every reader would need a per-flavor path for `config.json`.
- `Interpreted:` **Standardize more of `process/`.** Rejected: no cross-flavor operation reads it, and each file would force a flavor to rewrite its engine layout for nothing.
- `Interpreted:` **Keep a one-release read of the old `process/systems.json`.** Rejected. The owner, 2026-12-23/24: "I dont think we need it, we have git".

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
