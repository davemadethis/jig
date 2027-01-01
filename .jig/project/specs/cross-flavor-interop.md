---
id: 01MANGK4ECZQZ76Q1HKEY4V10M
target: jig
kind: spec
change: new
destination: .jig/project/specs/cross-flavor-interop.md
source: the owner / 2026-12-19
after: interoperability-contract-doc.md
joined-from: 01MA26XHVRYY7V8RY2Q4M8HSE7
---
# cross-flavor-interop: cross-flavor repo lookup, `interop-v1` JSON, target-launcher delegation, and a mechanical `docs/` boundary guard

Source:
- The owner, 2026-12-03 (from `cross-variant-staging`): "can hubs register repos in a .config file and can other hubs stage files to other repos simply by finding them through config, the way jig can? will it work on mac, windows, and pc? Ultimately I want version of jig to be cross-compatible in that they can both access the same repo list and use it to stage docs."
- The owner, 2026-12-07 (from `cross-variant-staging`): "so they share one registered list, cjig needs fixes for windows, but jig hardcodes staging so may not find where cjig keeps it?", then "(1) settled" and "stage a spec to jig to design it's own method for compatibility in staging to cjig repos (or other future jig variants)".
- The owner, 2026-12-26: "fold cross-variant-staging into cross-flavor-interop and drop its repo-list key".
- The owner, 2026-12-28: "start cross-flavor-interop once the interop wave has merged".
- The owner, 2026-12-19: mandated 4 cross-flavor interoperability requirements across every jig variant: (1) find any registered repo by `reponame` regardless of flavor, (2) stage across flavors, (3) store owner notes and reports in `<dir>/project/notes/` and `<dir>/project/documents/` (never `docs/`), and (4) pick up and finish each other's jobs, roadmaps, and waves with a read-only JSON envelope and the target's own launcher.
- The owner, 2026-12-23/24, in the Second Trim session: "We just want jig to lack the old way and define the new way and test after update that the new way is followed" (so no legacy shape is read).
- The owner, 2026-12-23: "For the two smaller ones, I think you have enough context to know how to rule on these: new design supersedes, the fallback gets ruled out like 6." (so the registry holds names and paths with no fallback read).
- The owner, 2026-12-24: "2. I did rule on those three, challenge them if you'd like, I'm open to your opinion". This confirms the owner ruled on the one-name-per-command, no-fuzzy-match and export-list-leaves-config items; it is not the wording of those rulings.
- `Interpreted:` That the registry holds names and paths only comes from `family-declaration.md:45` and the coordinator's brief; the owner's typed words do not state it.

Build after `interoperability-contract-doc`
Build after `family-declaration`
Build after `three-folder-boundary`
Build after `interop-feedback-contract`
Build after `unified-exports`

## Intent

Make `jig` meet the contract in `docs/interoperability.md` (from `interoperability-contract-doc.md`): any `jig` session can find a registered repo by name, stage into it, inspect it, and finish its jobs, roadmap items and waves through a read-only `interop-v1` JSON envelope and the target's own launcher, while the commit hook refuses newly added unmapped `.md` files (reports, audits, owner notes) under `docs/` that have no Invariants section.

## Givens

- `[seen]` `jig.py:load_repos()` keeps every key an entry holds that it does not know, so a save never drops what another command wrote.
- `[seen]` `docs/interoperability.md` (from `interoperability-contract-doc.md`) is the canonical contract for the registry, the declaration, staging, the `docs/` boundary and the command surface.
- `[seen]` The `.jig/project/{notes,documents}` homes and `documents.json` are built (`rules-docs.md`, Homes). `jig survey` lists a stray, as a notice, and does not refuse.
- `[seen]` Every spec this one waited on is merged. `family-declaration.md` gave a repo's config its keys and left the registry each repo's name, path and aliases.
- `[seen]` `docs/interoperability.md` rules where it and this spec disagree, and its Differences in jig is the work list: a line goes as it is built.
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row per feature before the code lands.

## Decisions

- `Interpreted:` Build after `family-declaration.md`, so the registry's shape is settled first.
- `Interpreted:` **Registry (`R9a`).** An entry holds `path` and `aliases`, written with `/`; unknown keys are kept. `jig repos` resolves a name by exact name, then exact alias, and otherwise fails closed listing the registered names. There is no fold and no probe of names.
- `Interpreted:` **Dotfolder and launcher.** For a resolved repo, `jig` reads, at its path, exactly one of `.jig`, `.cjig`, `.fjig` holding `process/config.json` (two or more is refused naming them; none is skipped, not failed). The launcher is `<dir>/<flavor>.py`, with `flavor` read from that config. A public clone with no dotfolder is a plain repo, treated as `public`.
- `Interpreted:` **Staging (`R9b`).** Cross-flavor staging uses the contract's layout (`<dir>/project/staging/<slug>.md` and optional `<slug>/`): through the target's launcher when it can be run, directly into `<target>/<dir>/project/staging/` otherwise, the file's `destination:` written under the target's own folder (`.cjig/project/specs/…`) and its header the one item template every flavor reads, with `hold`, `unhold`, `drop`, `resolve` (which forwards) and the orphan check as the contract says.
- `Interpreted:` **Envelope and delegation (`R9c`).** Add `interop_version: 1`, `flavor`, `repo`, `open_jobs`, `waves`, `notes` and `documents` to `rig --json`, `status --json`, `roadmap --json` and `next --json`, additively; `roadmap --json` also carries, where `links-report.md` and `cites-list.md` have landed (the contract's second step, `interoperability-contract-cites-links.md`, states them), each wait on another repo's item (written `<repo>:<item id>` in the item's `after:`) and each `cites` row with its state, and, for a family roadmap, each entry's state read straight from the member that holds the item on this machine (an absent member's entries read `not reached`), with `open_jobs` carrying each job's state; no end-message command, route or branch is added or kept (`roadmap-entries.md`). `jig delegate <reponame> -- <args…>` resolves the repo, runs its launcher with a bounded timeout, and passes mutations (`open`, `check`, `reviewed`, `handoff`, `gate`, `merge`, roadmap and wave steps) to it, so the target's hooks stay authoritative. It follows the file-length ladder in `code-and-test-holders.md`.
- `Interpreted:` **Same-head reach and schema.** `jig links` reaches every repo on the machine naming the same `head` as a repo it reached (`links-report.md`), and the commit hook refuses a member whose `data.schema` differs from its head's when the head is on the machine (`family-declaration.md:47,58`); `rules-data.md`'s existing check is reused, not copied.
- `Interpreted:` **Command names.** The contract's single names are the ones `jig` uses (`reviewed`, `hubnode`); this spec adds no alias.
- `Interpreted:` **Skill dispatch.** `/jig:rig`, `/jig:decide` and `/jig:stage`, run in a repo whose only dotfolder is `.cjig` or `.fjig`, find it and dispatch to its launcher instead of failing.
- `Interpreted:` **The `docs/` guard (`CS-17`).** The commit hook refuses a newly added `.md` file under `docs/` that has no Invariants section and is not a system's, a board's or a guide's page in the systems map, not `docs/glossary.md`, not under `datasheets/` or `not_docs`, and not inside a layer or genre folder (a namespace folder is not a stray). A job can't edit the map, so the section is how a new page shows it is one, wherever under `docs/` it sits. A page with no invariants is named by its system in the map first, by the hubnode on trunk; the job syncs, and its commit passes. The refusal names `not_docs`, `.jig/project/notes/` and `.jig/project/documents/`. It also refuses a newly added unmapped root `*.md` outside the root allowlist (`README.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CHANGELOG.md`, `LICENSE*`). The check uses the one helper that knows namespace folders for `genres`, `layers` and this guard (`layers-and-layer-lint.md`).
- `Interpreted:` **Four parts**, the first three handed off `--partial`: (1) exact lookup, and any flavor's config read for family lines, para or ortho, the schema rule and the trunk name; (2) the reads: the launcher call, the envelope, waits, moves, links and family entries across flavors, and a `--json` that commits nothing; (3) the writes: `stage --to`, `delegate` and the skills' dispatch; (4) the docs guard. Parts 3 and 4 are one handoff. `staging list` and `staging forward` aren't built: they would be second names for plain `staging` and `staging resolve`, a command has one name, and no flavor calls either on another repo. Both stay under Differences in jig.
- `Interpreted:` **How a launcher takes a file.** By `staging intake <file>`, its attachments beside it, which the contract now says. jig has none of its own: a flavor whose file it doesn't take writes into jig's staging folder directly.
- `Interpreted:` **What `delegate` may run.** Anything: there is no list of allowed commands, since the target's own hooks judge the change. Its time limit is fixed, 600 seconds.
- `Interpreted:` **A repo's items.** `roadmap --json` carries `items`, this repo's own only, as `{"<id>": {"name", "state"}}`, the state one of `staged`, `specced`, `under way`, `done`, `cancelled`, `unknown`.
- `Interpreted:` **No launcher asks without end.** A launcher asked by another runs with `JIG_ASKED=1` and asks no other: others' items read `not reached` there. A launcher hands its environment on to what it runs. `delegate` doesn't set it.
- `Interpreted:` **A member of another flavor is asked through its launcher**, once per command, for 30 seconds at most, and reads `not reached` with the reason on any failure. There is no second way to its state. The launcher is trunk's copy: one taken out of its checkout works.
- `Interpreted:` **Two configs on two branches.** Which of a repo's branches says its family, and which names the search refuses, is `bug-names-and-trunk.md`'s, with the owner's ruling of 2026-12-31.
- `Interpreted:` **Who is asked for the links count.** `jig links` asks every listed repo on another flavor. `jig rig` and `jig status` ask only those that something read here ties to this repo, because each answer takes seconds and every status would wait for all of them. Their line says how many weren't asked and points at `jig links`.
- `Interpreted:` **Shapes.** `open_jobs` lists `{job, state, spec}`, `waits` lists `{from, target, target_state}`, `cites` lists `{cite, state}`.
- `Interpreted:` **Command surface.** Top-level `drop` leaves the contract; `open`, `reviewed`, `handoff`, `gate` and `merge` stay. `check [--full]` isn't built here.
- `Interpreted:` **A repo's own name** (`name` in its config) finds it only where it is also its entry's name or an alias. A privacy token still finds its repo. A name that differs from its entry's only in case can be an alias, since the lookup tells them apart.
- **A family is whoever names the same head, on any flavor**, in the privacy search too: a member on another flavor may be named in its family's commits and pushes, and a repo that names another head, or none, is refused as before. The owner, 2026-12-30, asked whether a repo on another flavor of jig counts as family when it names the same head repo: "yes they're a family, any model should be able to use any flavor of jig."
- `Interpreted:` No registry key, fallback read or conversion code for an older shape is added; `jig update`'s check lists a leftover (A7 of the Second Trim).

## Done when

- [ ] `jig repos` resolves by exact name then exact alias, fails closed listing names on a miss, keeps unknown keys and writes `/` paths on every OS (smoke, isolated `JIG_CONFIG`); a differently cased or punctuated name does not match.
- [ ] The dotfolder is found by the read-only look above: one match is used, two are refused naming both, none is skipped (smoke).
- [ ] Cross-flavor staging works through a target launcher and by direct write, with attachments moving as the contract says and `destination:` under the target's folder (smoke, a stock repo with `.cjig/` and no `.jig/`).
- [ ] `jig staging check`, the forward in `jig staging resolve` and `/jig:stage` refuse a registered repo that has no dotfolder, or whose dotfolder has no `project/staging/`, naming the path and what is missing (smoke).
- [ ] `rig`, `status`, `roadmap` and `next` with `--json` carry the `interop-v1` fields, additive to the existing fields, and `roadmap --json` the cross-repo waits, the `cites` rows with states, and each family entry's state read from its member (`not reached` when the member is absent), with no end-message route (smoke).
- [ ] `jig delegate <reponame> -- <args…>` runs a mutating command through the target launcher with a bounded timeout and a fail-closed error; the three skills dispatch as above (smoke).
- [ ] The hook refuses a new unmapped `.md` under `docs/` with no Invariants section and a new unmapped root `*.md`, and passes a mapped page, a layer or genre page, a document and a note (smoke: `docs/research/audit.md` and root `OWNER-NOTES.md` refused).
- [ ] `rules-docs.md`, `rules-staging.md`, `docs/commands.md` and `marketing/FEATURES.md` describe it, the stage and repos skills say how a repo of another flavor is found, and no ruleset ends longer than it began.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass.

## Out of scope

- Another flavor's internal jobs, worktrees or wave storage: each exposes the envelope and a launcher.
- Refusing strays already on trunk: `jig survey` and `/jig:update` list them.
- Any registry field other than name, path and aliases.
- A flavor's flat layout (`.<flavor>/staging/`): that flavor moves to the three folders in its own spec, and jig reads only those.
- Pins and metarepo caches across flavors: nothing asks for them.

## Touches

- `jig`'s registry, staging, JSON and hook code, with `delegate` as its own module (the file-length ladder in `code-and-test-holders.md`)
- `plugin/templates/jig/process/rules/rules-docs.md`, `rules-staging.md`
- `plugin/skills/hubnode/SKILL.md`, `repos/SKILL.md`, `stage/SKILL.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`repos`, `staging`, `interop`, `delegate`, `docs`)

## Alternatives considered

- `Interpreted:` **Keep `flavor`, `dir`, `intake` and `cli` in the registry.** Rejected: the owner's declaration lives in each repo, and a registry that stores facts the repo can state travels badly across machines.
- **A separate repo list per flavor.** Ruled out by the owner, 2026-12-03 ("both access the same repo list").
- **A `dir` key on each registry entry** (`cross-variant-staging`). Dropped by the owner, 2026-12-26: the registry holds names, paths and aliases, and the read-only look finds the folder.
- **A `.jig/project/staging` symlink in the other flavor's repo.** Rejected: jig's session-start hook checks for `.jig/` and would start there, and symlinks need privileges on Windows [seen: `plugin/scripts/session-start.sh`].
- `Interpreted:` **Command-only delegation with no shared layout.** Rejected: discovery of notes, documents and staging then needs the other flavor's launcher.
- `Interpreted:` **A fuzzy name match.** Rejected (stager's reasoning, no typed owner words): a name is exact or an alias, and a miss fails closed.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
