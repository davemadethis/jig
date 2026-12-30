---
id: 01MANGK3E2QP1S1JEZE2RHKE8N
target: jig
kind: spec
change: new
destination: .jig/project/specs/interop-feedback-contract.md
source: the owner / 2026-12-22
after: interoperability-contract-doc.md
---
# interop-feedback-contract: every jig flavor reports a tool bug the same way, through `/<flavor>:feedback` and `/<flavor>:fix`, into the owning flavor's staging

Source:
- The owner, 2026-12-22: "add feedback to the interop list, fjig needs it, too."

Build after `interoperability-contract-doc`

Build after `jig-modules`

## Intent

Add one shared feedback contract to `docs/interoperability.md` (the page `interoperability-contract-doc.md` creates), so a session working in a repo on any jig flavor can report a bug in that flavor's own tool to the repo that owns the tool, and that repo's owner can triage it. The contract names two slash skills, the staged report's header, where a report is delivered and where it waits when its target isn't registered, and what `jig staging check` must accept. Regular `jig` already works this way for itself; this spec states it as the contract every flavor meets and adds the routing a report needs to reach a flavor other than `jig`.

## Givens

- `[seen]` `/jig:feedback` reports a bug in the tool itself (`jig.py`, its rulesets, hooks or a skill), runs only when the owner asks (`disable-model-invocation: true`; "Runs only when the owner asks for it"), and "changes nothing in the repo" (`plugin/skills/feedback/SKILL.md:3–8`). It wraps `/jig:investigator` pointed at the tool and stages the result (`:10–16`).
- `[seen]` The report is `feedback-<date>-<slug>.md`, one section per issue, its slug naming "no repo, person or session" because a spec's `Source:` line quotes the file name (`SKILL.md:20–23`). Its header is `target: jig`, `kind: feedback`, `change: new`, `destination: a fix in jig`, `source`, `from:` (the reporting repo's token, from `jig repos`, unless it is of jig's family) and `jig_version` (the first 12 hex digits of `git hash-object .jig/jig.py`) (`SKILL.md:25–36`).
- `[seen]` It finds the `jig` repo through `jig repos` (the entry named `jig`, or the one whose own `name` is `jig`) and writes into `<its path>/.jig/project/staging/`; if that repo isn't registered it writes into `feedback/` beside `repos.json`, "never a temp folder" (`SKILL.md:38–49`; `plugin/templates/jig/jig.py:15802–15804`). It prints the path and stops, with no edit, workaround or commit (`SKILL.md:50–51`).
- `[seen]` `/jig:fix` runs in the jig repo only, groups the staged and fallback `feedback` reports by root cause, investigates each against jig's own code, applies a **General?** filter, and ends each as a spec, a `jig staging drop` with its reason, or "can't reproduce" left staged with what is missing (`plugin/skills/fix/SKILL.md:1–55`). It edits nothing in the reporting repo (`:57–58`).
- `[seen]` There is no `jig feedback` command (no parser for it in `jig.py`). `feedback` exists as a staged kind (`jig.py:15451`), and `jig staging check` refuses a feedback report with no `from:` (`jig.py:15871–15872`) and, for every kind, a missing key (`rules-staging.md:94`). `jig release` refuses while anything is staged, a report waiting in `feedback/` included (`rules-staging.md`, Staging).
- `[seen]` A repo's registry entry may carry `aliases`, and lookup tries exact name, then exact alias, and otherwise fails closed listing the registered names, with no folded match (`interoperability-contract-doc.md`, the registry item).

## Decisions

- `Interpreted:` **Two slash skills, every flavor.**
  1. `/<flavor>:feedback`: owner-triggered only (`disable-model-invocation: true`); a session that finds a tool bug says what broke and tells the owner, and never starts it on its own. It runs the flavor's investigator against the tool's own files, rules, hooks and skills. It leaves the reporting repo exactly as it found it (`git status` unchanged) and stages one `kind: feedback` report.
  2. `/<flavor>:fix`: run on trunk in the repo that owns the tool, and nowhere else. It reads the staged reports and the fallback folder, verifies each claim locally with the investigator, applies the General? filter (would another repo using the feature as its rulesets describe it benefit?), and ends each report as a spec, a drop with its reason shown, or a "can't reproduce" note. It edits nothing in the reporting repo, which gets the fix through its own update.
- `Interpreted:` **The report.** A flat-header staged file, `feedback-<date>-<slug>.md`, with `kind: feedback`, `change: new`, `target: <the owning repo>`, `source`, `from:` and a tool-version key. `from:` names the reporting repo by the same token rule the target's family applies elsewhere, never its plain name outside the family. A reporting repo is in the target's family when its `head` names the same repo as the target's `head`, or names the target, as `family-declaration.md` defines a family; no registry flavor or family field is read. The version key is `<flavor>_version` (the first 12 hex digits of the hash of the flavor's launcher file; `jig_version` for `jig`). The file name carries no repo, person or session, because a spec's `Source:` line quotes it; where a flavor's own privacy rule allows a repo name there, a reader of the contract must not depend on it.
- `Interpreted:` **Routing and delivery.** The target is the repo that owns the tool of the flavor the reporting repo runs on. It is found with the shared lookup in `R9a`: a registered repo named or aliased for the flavor (`jig`, `cjig`, `fjig`), or the repo named by `--target <reponame>`, which overrides the flavor default. A report is written into `<target>/<dir>/project/staging/` (the unified staging layout from `R9b`), or handed to the target flavor's own staging command where the flavor offers one. When the target isn't registered or its staging folder is missing, the report waits in `feedback/` beside `repos.json` (`~/.config/jig/feedback/` by default), never a temp folder; `staging` and `/<flavor>:fix` in the target repo list that folder too. A folder with no staging is reported, not created.
- `Interpreted:` **Running on another flavor's repo.** `/jig:feedback` invoked inside a repo that runs another flavor detects its dotfolder (as the cross-flavor skill rule in `R9c` says) and reports against that flavor's tool, not `jig`'s, unless `--target` says otherwise. Routing, header and fallback are the same.
- `Interpreted:` **Validation.** `staging check` accepts `kind: feedback` and requires `from:` and `target:`, plus the `<flavor>_version` key; a destination outside the target and an unknown kind are refused as for any staged file.
- `Interpreted:` **CLI helper, optional.** `<cli> feedback` may exist as a standard command that takes the report on standard input (`--slug`, `--target`, `--body-file -`) and writes it by the rules above. A flavor that ships it must behave as the skill does. `jig` doesn't need one: `/jig:feedback` and `staging check` already cover the workflow, and `jig` adds none by this spec.
- `Interpreted:` **Nothing else changes for `jig`.** Its skills, `from:` rule, `jig_version` and fallback folder stay as they are; the contract adds the `--target` routing and the cross-flavor behaviour above.
- `Interpreted:` **A target with no staging folder** (settled with the hubnode, 2026-12-30). The skill says the folder is missing, suggests that repo's update, creates nothing there, and writes the report to `feedback/`.
- `Interpreted:` **The version key is matched by its form** (the same). Any key of the form `<flavor>_version` passes `staging check`, with no list of flavors.
- `Interpreted:` **An unlisted target stays refused by `staging check`** (the same), so a report waiting in `feedback/` for one is listed and doesn't pass it. Differences in jig says so.
- `Interpreted:` **Where the smoke cases are** (the same). The report's cases are in the `feedback` section, not `staging`; the fixtures in `waiting` and `entries` get a version key.
- `Interpreted:` **`/jig:fix` takes jig's own reports only** (the same). Reports on other flavors' tools can now wait in `feedback/`, so its Grouping takes those whose `target:` is jig and leaves another tool's report where it waits, neither grouped nor dropped. Its triage and General? stay as they are.

## Done when

- [ ] `docs/interoperability.md` has a Feedback section stating the two skills, the report's header keys, the routing and fallback rules, the `staging check` requirements and the optional CLI helper, in the page's own form (lead paragraph, noun-named section, unique headings, no project paths).
- [ ] `/jig:feedback` accepts `--target <reponame>` and, run in a repo that runs another flavor, reports against that flavor's tool as above; its existing behaviour (owner-triggered, repo left clean, report path printed, fallback folder) is unchanged (a skill review).
- [ ] `jig staging check` accepts a feedback report with `from:`, `target:` and a version key, and refuses one missing any of them, naming the key (smoke).
- [ ] A report whose target is not registered waits in `feedback/` beside `repos.json`, and `jig staging` lists it (smoke, with an isolated `JIG_CONFIG`).
- [ ] `marketing/FEATURES.md` has a row for the contract, before any code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `staging` smoke section pass while building.

## Out of scope

- Writing `/<flavor>:feedback` or `/<flavor>:fix` for any flavor but `jig`: each flavor's own spec does that.
- Changing `/jig:fix`'s triage steps or its General? filter.
- Adding a `jig feedback` command.
- Editing the reporting repo in any way, or carrying a report's `from:` into a spec or commit.

## Touches

- `docs/interoperability.md` (a Feedback section)
- `plugin/skills/feedback/SKILL.md` (`--target`, cross-flavor behaviour)
- `plugin/templates/jig/jig.py` (the `feedback` kind's version-key and `target:` checks in `jig staging check`)
- `plugin/templates/jig/process/rules/rules-staging.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`staging`)

## Alternatives considered

- `Interpreted:` **A `jig feedback` command as the contract's only surface.** Rejected: `jig` reports through a skill that needs the investigator's judgment, and a command alone cannot run an investigation.
- `Interpreted:` **Put the reporting repo's name in the file name.** Rejected: a spec's `Source:` line quotes the name, and `jig`'s privacy rule keeps repos outside the target's family to their token.
- `Interpreted:` **Send every flavor's reports to `jig`.** Rejected: a flavor's tool is fixed in the repo that owns it, so a report written to another repo only waits there.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
