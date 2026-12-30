---
id: 01MANGK5EEDWTG70YX95NP1B80
target: jig
kind: spec
change: new
destination: .jig/project/specs/interop-growth-contract.md
source: the owner / 2026-12-22
after: interop-feedback-contract.md, interoperability-contract-cites-links.md
---
# interop-growth-contract: add the optional systems-map keys, the exports file and its `--json` result, and cites-based dependence on other repos' text to `docs/interoperability.md`

Source:
- The owner, 2026-12-22: approved carrying the growth design's cross-flavor surface into the shared contract: `<dir>/product/systems.json` with unknown-key tolerance, `<dir>/product/exports.json`, and `<cli> export --check --json`.
- The owner, 2026-12-23: "3. agreed, small tweaks there though".
- The owner, 2026-12-24: "None, drop it". Both quotes are placed here by the coordinator against the cites-based dependence decision; neither names `cites` or `links`.
- `Interpreted:` That a repo's dependence on another repo's text is a `cites` row, and that the contract is tested against `links` and not the old family report, is the coordinator's reading of `cites-list.md` and `links-report.md`; the owner's quoted words above agree but do not state it.

Build after `interop-feedback-contract`
Build after `interoperability-contract-cites-links`

## Intent

`docs/interoperability.md` (created by `interoperability-contract-doc.md`, extended by `three-folder-boundary.md` and `interop-feedback-contract.md`) gains one section. It tells every flavor, and any reader of another flavor's repo, which parts of the product folder they may rely on and which they must ignore, so a flavor can grow its own systems-map keys without breaking a reader, and how a repo says it relies on another repo's text.

## Givens

- `[seen]` `jig` refuses a `systems.json` key it does not know (`rules-systems.md:52`), so a reader of another flavor's map cannot assume a closed key set.
- `[seen]` `three-folder-boundary.md` (queued) standardizes `<dir>/process/config.json` among the process files and says `<dir>/product/systems.json` is the one place the map is read.
- `[seen]` `layers-and-layer-lint.md`, `system-check.md`, `frozen-systems.md` and `unified-exports.md` (queued) add `layers`, `layer`, `check`, `frozen` and `<dir>/product/exports.json`.
- `[seen]` `cites-list.md` (queued) replaces the pointer grammar, the pin and `contract_paths` with `<dir>/product/cites.json`: a row per cited doc or section with `cite`, `hash`, `at`, optional `guards` and optional `hold`. `links-report.md` (queued) adds `jig links`, which replaces `jig family` as the report of what ties a repo to others.
- `[seen]` The contract page follows `rules-docs.md`: a lead paragraph, noun-named sections, unique headings, no project paths.

## Decisions

- `Interpreted:` **Systems map, optional and open.** A flavor may keep `<dir>/product/systems.json`. If it does, each system has at least `page`, `code` and `tests` and may have `depends`; anything else is that flavor's own. A reader of another flavor's map **ignores keys it does not know and never fails on them**, and never writes one.
- `Interpreted:` **The four growth keys, shape and meaning.** A flavor need not offer them; one that does follows this meaning, so a gauge's verdict is the same in any flavor:
  - `layers`: a map from a layer name (the repo's own word) to `allow_depends` (the layers it may import from, not transitive; listing itself is allowed and redundant), optional `pure` and optional `default_check`.
  - `layer` on a system: the name of one declared layer. `depends` on a system may name only systems in its own layer or an allowed one.
  - `check` on a system (or `default_check` on a layer): the command that verifies the system, a string or `{cmd, timeout}`, run from the repo root.
  - `frozen: true` on a system: changes to its code are refused unless the owner's waiver is recorded for the job.
- `Interpreted:` **Exports file.** A flavor that exports keeps `<dir>/product/exports.json` in the shape `unified-exports.md` defines (`target`, `visibility`, `root`, `systems` or `paths`, `private`, `allow`, `standalone_check`, `forbid_patterns`), and it is the flavor's only export list. A reader treats its absence as "no exports". No older file is read.
- `Interpreted:` **The exports result.** Every flavor that exports offers `<cli> export --check --json` returning `{"exports": [{"name", "visibility", "target", "ok", "findings": [{"file", "line", "rule"}]}]}`, exit 0 only when all are `ok`, with `rule` naming a kind of finding and never its text. This is what a conformance gauge reads; it reads no file of the export tooling.
- `Interpreted:` **Dependence on another repo's text is a `cites` row.** A repo that relies on a doc or section in another repo has a row in `<dir>/product/cites.json`; a row with `hold` set to a tag reads that tag, and `<cli> cites path <cite>` gives the cited text at the held tag. The contract has no pointer grammar, no pin and no `contract_paths`; a metarepo's index of products, boards and phases is a set of cites rows. A conformance check reads `<cli> links`, not the old family report.
- `Interpreted:` **What the contract leaves out.** Layer names, archetypes, hardware vocabulary and what a frozen system is in a project. A flavor may offer them; no reader may depend on them.

## As built

Checked against trunk, 2026-12-30:

- `Interpreted:` **What has merged.** `cites.json` and `jig links` are built, and the page has a Cites and a Links section, so the new section points at them and restates nothing. `frozen` is built. `layers`, `layer`, `default_check` and `check` are not: `layers-and-layer-lint.md` and `system-check.md` still wait, and jig's hook refuses all four keys. `three-folder-boundary.md` waits too. The page states each key's shape as the contract's, and Differences in jig says jig has only `frozen`.
- `Interpreted:` **What `pure` means.** The page gives it one clause, from the import rules `code-and-test-holders.md` plans for a system's own `pure` flag, which `layers-and-layer-lint.md` applies to a layer. It leaves out that spec's vendor hardware imports, since the section holds no hardware vocabulary.
- `Interpreted:` **Exports.** The entry's keys and the result's shape are `unified-exports.md`'s as its job built them: `systems`, `paths` or both, and `exports` as the file's one key.
- `Interpreted:` **What a reader of the export result must accept.** An empty `file` for a finding about no file, such as a target not exported yet, and a non-zero exit with no JSON from a check that can't run at all, such as on an export list it can't read. Both are how `unified-exports.md` was built; the page states them for any flavor.
- `Interpreted:` **No reader of another repo's map.** Neither `jig links` nor `jig reading-list` reads one: each reads its own repo's map, through the one loader, which drops a top-level key it doesn't know and reads only the keys it needs of a system. So no code changes. The smoke cases put invented keys in both repos' maps for `links`, and in the repo's own for `reading-list`.
- `Interpreted:` **Where the smoke cases are.** There is no `docs` section: `reading-list`'s case is in `systems`, and `links`' in `links`.

## Done when

- [ ] `docs/interoperability.md` has a section on the product folder with the points above, in the page's own form, and no project path, repo name or hardware vocabulary.
- [ ] The section states, for each of the four growth keys, its shape and one generic sentence of meaning, and says a flavor may omit them.
- [ ] The section names `cites` and `links` as the way a repo depends on another's text and reports on it, and names no pointer, pin or `contract_paths`.
- [ ] `systems.json` readers in `jig`'s own commands that read another repo's map (`jig links`, `jig reading-list`) ignore unknown keys (smoke, a fixture map with an invented key).
- [ ] `marketing/FEATURES.md` mentions the contract section, before the change.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `docs` and `links` smoke sections pass.

## Out of scope

- Implementing any key (the specs above) or the gauges that read the contract (a private measurement repo).
- Requiring other flavors to adopt the keys.
- Citing the contract page itself: a held `cites` row does that, in the citing repo.

## Touches

- `docs/interoperability.md`
- `jig`'s cross-repo map readers
- `marketing/FEATURES.md`
- `tests/smoke.sh` (`docs`, `links`)

## Alternatives considered

- `Interpreted:` **Standardize all four keys for every flavor now.** Rejected: adoption is the flavor's choice; unknown-key tolerance keeps readers safe for any that do not.
- `Interpreted:` **Keep pointer-only indexing.** Rejected: `cites` rows carry a hash and a hold, which a pointer does not.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
