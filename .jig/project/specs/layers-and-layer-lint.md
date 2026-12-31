---
id: 01MANGK964G91921DKTRWQMTYZ
target: jig
kind: spec
change: new
destination: .jig/project/specs/layers-and-layer-lint.md
source: the owner / 2026-12-22
after: code-and-test-holders.md
---
# layers-and-layer-lint: an optional, repo-declared `layers` DAG in the systems map, with a layer-direction check in `jig lint` and a namespace form for pages

Source:
- The owner, 2026-12-23/24, in the Second Trim session: "layers are their own thing" and "They're not genres".
- The owner, 2026-12-22: approved a project-agnostic, optional layers graph for the repo's own declared layer names (`allow_depends`, `pure`, `default_check`), so dependency direction is checked mechanically, a repo's pages can be grouped by layer without adding a level, and no layer name is ever known to the tool.

Build after `code-and-test-holders`
Build after `system-check`

## Intent

A repo that wants its systems arranged in layers declares them once in `.jig/product/systems.json`, gives each system a `layer`, and gets two things: `jig lint` refuses an import that crosses layers in a direction the declaration doesn't allow, and a layer folder under `docs/` groups pages without counting as a level of the tree. A repo that declares no layers behaves exactly as today. `jig` knows no layer name: every name is the repo's (or an archetype template's, `archetype-templates.md`).

## Givens

- `[seen]` The systems map is `.jig/product/systems.json`, trunk-only (R5). Its top-level keys are fixed by `SYSTEMS_KEYS` (`plugin/templates/jig/jig.py:237`), and "the hook refuses a key jig doesn't know" (`rules-systems.md:52`). So `layers` and a per-system `layer` need a schema change.
- `[seen]` `depends` means "the systems whose change can break this one" (`rules-systems.md:40`), which drives which tests `jig next` names. It says nothing about what a system may import.
- `[seen]` "The tree is two levels deep: systems and their subsystems" (`rules-docs.md:25`; `rules-systems.md:10`). A metarepo's genre folder "adds no depth" and has no page of its own (`rules-metarepo.md:79`, which `family-machinery-goes.md` folds into the docs rules' section on a docs-only repo), but `genres` is refused outside a docs-only repo (`jig.py:1396`). `jig survey` reads a page's level "from evidence, never its path" (`rules-docs.md:33`).
- `[seen]` The opt-in domain pattern: a config key (`data`, `jig.py:175`) installs a small ruleset (`rules-data.md`, 68 lines) only in repos that enable it.
- `[seen]` `RULES_CAP = 200` (`jig.py:108`). `rules-docs.md` is 504 lines, `rules-workflow.md` 311, `rules-systems.md` 102.
- `[seen]` Queued, not merged: `code-and-test-holders.md` adds `jig lint` with a per-system `pure` flag, `forbid_imports`, and a resolver from an import to the system owning the file.
- `[seen]` `family-declaration.md` (queued) gives `jig.py` one function that answers whether a repo is docs-only (`family-declaration.md:55`), and says a family's shared docs live in their own docs-only repo, never in a member that holds code (`family-declaration.md:32`).

## Decisions

- `Interpreted:` **The declaration.** `.jig/product/systems.json` may carry `"layers": {"<name>": {"allow_depends": ["<layer>", …], "pure": true, "default_check": "<command>"}}` and each system may carry `"layer": "<name>"`. Every layer key but its name is optional. `default_check` is a command in either form `system-check` gives a system's `check`; a system in the layer with no `check` of its own runs it, and the system's own always wins. A layer name is a lowercase word with digits and `-`; jig reads it as an opaque string.
- `Interpreted:` **The hook refuses:** a `layer` on a system when `layers` is absent; a `layer` or `allow_depends` entry naming a layer not declared; a ring of two or more layers in `allow_depends`, named once with all its members, as a roadmap ring is (a layer listing itself is accepted as redundant, since a layer may always import from itself, and `jig survey` lists it); a system whose `depends` names a system in a layer outside its own layer's `allow_depends` and not its own, when both systems have a `layer` (it needs no import to be wrong); `layers` in a docs-only repo, which holds no code; a value of the wrong type. A system with no `layer` in a repo that declares layers is allowed, exempt from the layer check, and listed by `jig survey`.
- `Interpreted:` **Direction.** An import from a system in layer L into a file owned by a system in layer M is allowed when M equals L or is in `allow_depends` of L, and only then. Not transitive: a layer reaches only the layers it lists. This is separate from `depends`, which stays the propagation list and may still name a system with no import between them, inside an allowed layer; `jig lint` also warns (never refuses) when a system imports one its own `depends` omits.
- `Interpreted:` **Purity.** A layer with `pure: true` applies to each of its systems the same import rules a system's own `pure` flag applies in `code-and-test-holders.md`. A system's `forbid_imports` stays as an extra rule for that system; a layer's `pure` replaces the same list repeated on every system of the layer.
- `Interpreted:` **Where it runs.** A fifth check in `jig lint` (quick level), using the same import resolver, language by language, and the same inline `jig <ID>: <reason>` waiver and unused-waiver check as the other checks. An import into a file no system owns is not judged.
- `Interpreted:` **Pages by layer.** `docs/<layer>/<system>.md`, or `docs/<layer>/<system>/<system>.md`, with a subsystem's page below it, is a home for the page of a system in that layer. The layer folder is a namespace: no page, and no level, so the tree stays two levels deep. It is implemented with the one internal helper that already knows a folder of that kind for `genres` and for the `docs/` stray guard; the keys stay separate (`genres` for a docs-only repo's prose categories, `layers` for a code repo's dependency order). A repo keeps flat paths if it prefers; layers do not force a layout. A page under another layer's folder than its system's is a `jig survey` finding, never a refusal. The level of a page is still read from evidence (`rules-docs.md:33`).
- `Interpreted:` **Where the rules go.** A new opt-in `rules-layers.md` (at most 100 lines, `rules-data.md`'s three-tier, five-part form) is installed by `jig init` and `jig update` only in a repo whose `systems.json` has `layers`. `rules-systems.md` gains the two keys and a pointer within its room (it ends at most 105 lines). `rules-docs.md`, already over `RULES_CAP`, gains the layer form in its Homes list and ends no longer than it began; `ruleset-budget-and-trim.md` trims it.
- `Interpreted:` **No layer name in the tool.** Tests and fixtures use invented names; `jig.py` contains none.

## Done when

- [ ] `systems.json` accepts `layers` and a per-system `layer`, refuses each case above naming the key, and a repo with neither is unchanged (smoke, one fixture per refusal and a clean one).
- [ ] `jig lint` refuses an import against the declared direction, naming both systems and layers, allows one within or toward an allowed layer, warns on an import `depends` omits, and honors the inline waiver and the unused-waiver check (smoke, across Python, TS/JS and C/C++ fixtures).
- [ ] A `pure: true` layer applies the pure rules to each of its systems without a per-system `forbid_imports` (smoke).
- [ ] A page under `docs/<layer>/` is at home, adds no level, and a page under another layer's folder is a survey finding (smoke).
- [ ] `rules-layers.md` is at most 100 lines, is installed only where `layers` exists, and holds each rule at the tier its holder supports; the edited rulesets end as stated above.
- [ ] A layer listing itself is accepted and surveyed; a ring of two layers is refused; a `depends` crossing outside `allow_depends` is refused with no import present; `layers` in a docs-only repo is refused (smoke, one fixture each).
- [ ] `jig check --system` runs the layer's `default_check` for a system with no `check`, a change to it runs that system's check again, and a system's own `check` wins (smoke).
- [ ] No layer name appears in `jig.py` (smoke greps the fixture names out of its output).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `systems`, `lint`, `survey` and `docs` smoke sections pass while building.

## Out of scope

- Default layer sets, folder conventions and doc skeletons: `archetype-templates.md`.
- Changing `depends`, the two-level depth rule, or `genres`.
- Holding a family's shared documents in a member code repo: they stay in their own docs-only repo.

## Touches

- `plugin/templates/jig/jig.py` (`SYSTEMS_KEYS`, the systems-map validator, `jig lint`, `cmd_survey`, `jig init`/`jig update` ruleset installation)
- `plugin/templates/jig/process/rules/rules-layers.md` (new), `rules-systems.md`, `rules-docs.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`systems`, `lint`, `survey`, `docs`)
- Shared with `code-and-test-holders.md`: `jig lint` and its import resolver; this builds after it.

## Alternatives considered

- `Interpreted:` **Reuse `genres` as the key.** Rejected: it is refused outside a docs-only repo and means a category of an ecosystem, not a place in a dependency order. Sharing its internal helper for namespace folders is accepted (Decisions).
- `Interpreted:` **Make `depends` carry direction.** Rejected: it drives test selection, and a system may break another without importing it.
- `Interpreted:` **Name the default layers in `jig`.** Rejected: any name in the tool excludes a project type; templates carry them.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
