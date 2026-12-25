---
id: 01MANGK2F5JHADTZT4X45FYZYR
target: jig
kind: spec
change: new
destination: .jig/project/specs/interoperability-contract-doc.md
source: the owner / 2026-12-19
---
# interoperability-contract-doc: publish `docs/interoperability.md` as the canonical cross-flavor interoperability contract (step 1: everything that needs no cites or links code)

Source:
- The owner, 2026-12-19: locked regular `jig` as the home of the canonical jig-family interoperability contract (`docs/interoperability.md`), keeping sibling flavors and a private measurement repo as separate repos with no centralized roadmap and no new repo kind for holding contracts.
- The owner, 2026-12-23/24, in the Second Trim session: "We just want jig to lack the old way and define the new way and test after update that the new way is followed" (so the contract describes no old shape and no fallback).
- The owner, 2026-12-24, as quoted in `family-declaration.md:47`: "Every repo with a database keeps a schema, members must match their head".
- The coordinator's decision panel, 2026-12-24 (a button selection, not typed words), `canonical-hub-name`: "hubnode (Recommended)".
- The coordinator's decision panel, 2026-12-24 (a button selection, not typed words), `config-schema-key-name`: "Standardize on data.schema (align cjig & fjig) (Recommended)".
- The owner, 2026-12-24: "2. I did rule on those three, challenge them if you'd like, I'm open to your opinion". This confirms the owner ruled on the one-name, no-alias items; it is not the wording of the ruling.
- `Interpreted:` One name for each command and flag, with no aliases, and `--full` as the complete-check flag, are the stager's reading of the coordinator's brief: `--complete` appears nowhere in `jig`, while `--full` is in `jig.py` and `rules-workflow.md`. The owner's typed words do not name them.

Build after `family-declaration`

## Intent

Publish `docs/interoperability.md` (registered in `.jig/product/systems.json`) as the single contract every jig flavor meets. This is the first of two steps. It holds what exists once `family-declaration.md` has landed: the shared registry, the repo declaration, staging between repos, the product-versus-project boundary, and the read-only JSON and command surface. It names no `cites` or `links` code. The second step, `interoperability-contract-cites-links.md`, adds those once their specs have landed, because a page describes what is built (`rules-docs.md`).

## Givens

- `[seen]` `family-declaration.md` (queued) makes a repo's config say whether it is docs-only (`docs_only`) and which repo heads its family (`head`, `family`), refuses `kind`, `type` and `members`, and leaves the machine's registry with each repo's name and path (`family-declaration.md:41,45`). `meta`, `para` and `ortho` become names read off those facts (`:43`). It also keeps the check that a member's schema matches its head's (`family-declaration.md:47,58`).
- `[seen]` Regular `jig` already owns the machine's repo list `~/.config/jig/repos.json`, the `.jig/project/{notes,documents}` homes, and the staging layout with attachments (`rules-staging.md`).
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row per feature before code lands and defines `check.sh` and `tests/smoke.sh` as `jig`'s quick and complete checks.

## Decisions

- `Interpreted:` Build the page after `family-declaration.md`, not after the links work, so the specs that need it (`three-folder-boundary.md`, `interop-feedback-contract.md`, `unified-exports.md`, `cross-flavor-interop.md`) are not held behind the whole Second Trim chain.
- `Interpreted:` Author `docs/interoperability.md` as `rules-docs.md` asks: a lead paragraph, noun-named sections, an Invariants section, unique headings, no project path. It carries no version line and no hash convention; how another repo pins the contract is the second step's.
- `Interpreted:` Specify these capabilities normatively:
  1. **Registry (`~/.config/jig/repos.json`, `$JIG_CONFIG` or `$XDG_CONFIG_HOME/jig/repos.json`).** One entry per repo: its name, `path` (written with `/` on every OS) and optional `aliases`; unknown keys in an entry are kept on every write. It holds no flavor, folder, intake or command. A name is found by exact name, then exact alias; no match fails closed and lists the registered names. No fuzzy or folded match.
  2. **Finding a repo's dotfolder.** Read-only, at the repo's path: exactly one of `.jig`, `.cjig`, `.fjig` that holds `process/config.json`. Two or more is refused, naming them; none means the path is not a flavor repo and is skipped, never failed. This look is the only locator and is not a fallback for anything.
  3. **The declaration (`<dir>/process/config.json`).** Required keys: `name`, `flavor` (`jig`, `cjig` or `fjig`), `version` (the layout version) and `trunk`. Optional: `docs_only`, `head`, `family`, `held`, `visibility`, `tuneup_snooze_until`, `firmware` and `data`; every writer keeps keys it does not know. Of `data` only `data.schema` is standardized: the name of the database schema, present only in a repo that has a database and omitted otherwise (`jig` already keeps it there, so there is no second name). When a member's `head` is on the machine, the commit hook refuses a member whose `data.schema` differs from its head's, naming both. `kind`, `type` and `members` are refused. A docs-only repo is a meta, a repo whose `head` is docs-only is a para, any other repo is an ortho, and tools print those names without storing them. A public repo shipped from another may carry no config.
  4. **The launcher.** A flavor's trunk-cached launcher is `<dir>/<flavor>.py`. Delegation runs it with the target repo as the working directory.
  5. **Staging.** `<dir>/project/staging/<slug>.md` with an optional sibling `<slug>/` attachment folder. `hold`, `unhold`, `drop` and `forward` move both; `resolve` moves `<slug>/`, rewrites Markdown links and refuses overwrites; the hook refuses an orphan `<slug>/`. Cross-flavor staging uses `stage --to <reponame>` through the target's launcher, and writes `<dir>/project/staging/` directly only when no launcher is reachable. Every staged item passes the non-echoing privacy scan and the target's own check.
  6. **The `docs/` boundary (`CS-17`).** `docs/` holds product documentation only (a system's page, registered guides, `docs/glossary.md`, `datasheets/`, and pages in a layer or genre folder); owner notes go in `<dir>/project/notes/<slug>.md`, reports and their data in `<dir>/project/documents/<slug>.md` or `<slug>/` with `documents.json`. The commit hook refuses a new unmapped `.md` file under `docs/` (a layer or genre folder is a namespace, not a stray) and a new unmapped root `*.md` outside the root allowlist.
  7. **Read-only JSON.** `rig --json`, `status --json`, `roadmap --json` and `next --json` carry the `interop-v1` envelope: `interop_version: 1`, `flavor`, `repo`, `open_jobs`, `waves`, `notes`, `documents`. Mutations go through `delegate <reponame> -- <args…>`, so the target's own hooks stay in charge.
  8. **One name for each command and flag, no aliases, and no `sync` on the surface.** CLI: `rig`, `status`, `roadmap`, `next` (each with `--json`), `repos`, `staging` (`list`, `check`, `resolve`, `forward`, `drop`), `stage --to <reponame>`, `delegate <reponame> -- <args…>`, `open`, `check` (`--full` for the complete level), `reviewed`, `handoff`, `gate`, `merge`, `drop`, `decision`, `survey --json`, `update`. Slash skills `/<flavor>:*`: `rig`, `decide`, `hubnode`, `stage`, `worker`, `reviewer`, `investigator`, `init`, `feedback`, `fix`. A flavor whose own name differs renames it. `sync` is not part of the surface: a job's catch-up with trunk is a job step inside one repo and not an interoperability operation. `/<flavor>:rig`, `/<flavor>:decide` and `/<flavor>:stage` run in another flavor's repo by finding its dotfolder and dispatching to that repo's launcher.
- `Interpreted:` One short optional paragraph, taken from `usher-skill.md`, which builds beside this job: a flavor may ship an `usher` skill, which is not in the required list. It reads `usher.json`, beside `repos.json`, with the keys `template` and `secrets_cli`; every writer keeps keys it does not know; a flavor without the skill loses nothing else; and `repos.json` and every config stay as they are.
- `Interpreted:` `/<flavor>:decide` draws one card of open and held owner decisions, only when the owner calls it or `/<flavor>:rig` does, as `plugin/skills/decide/SKILL.md` says; `decision` is the read-only query of records and ideas and their history.

## Done when

- [ ] `docs/interoperability.md` exists, passes the `rules-docs.md` page checks, carries no version line or hash convention, and specifies items 1 to 8 above and no `cites`, `links`, wait or `moved-from:` content.
- [ ] It holds the one optional paragraph on `usher.json` and the optional skill, as Decisions words it.
- [ ] `.jig/product/systems.json` registers the page with no `jig survey` stray or warning.
- [ ] `marketing/FEATURES.md` documents the contract, before the page lands.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `docs` smoke section pass.

## Out of scope

- The second step: `cites.json`, `cites`, `links`, the `<repo>:<item id>` wait form, `moved-from:` and the waits and `cites` rows of the envelope (`interoperability-contract-cites-links.md`).
- Implementing any item: `family-declaration.md` and `cross-flavor-interop.md`, `three-folder-boundary.md` and `unified-exports.md` do that.
- A separate contracts repository, or a new repo kind for holding contracts.
- What any flavor does inside its own `process/` folder.

## Touches

- `docs/interoperability.md` (new)
- `.jig/product/systems.json`
- `marketing/FEATURES.md`

## Alternatives considered

- `Interpreted:` **One page, landed after `links-report.md`.** Rejected: every spec that waits on the contract would wait behind the whole chain, for text that needs no links code.
- `Interpreted:` **Host the contract in the private measurement repo.** Rejected: that repo is a private test harness; the protocol's owner stays separate from its referee.
- `Interpreted:` **A repo kind for holding contracts.** Rejected: a docs-only repo already holds shared text.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
