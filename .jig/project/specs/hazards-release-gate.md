---
id: 01MANGK6EXS7HX5D3VW46B1YDW
target: jig
kind: spec
change: new
destination: .jig/project/specs/hazards-release-gate.md
source: the owner / 2026-12-19
---
# hazards-release-gate: enforce `hazards` and `exposure` risk-assessment gates in `jig release`

Source:
- The owner, 2026-12-19: "What specs would you stage to the repo to improve its score (and it's quality as a tool)" — selected `hazards-release-gate` from the proposed specs.

Build after `cites-list`

## Intent

Complete `jig`'s `hazards` and `exposure` governance loop by wiring `jig release` to block a repo's first release — and any later increase in `exposure` — until the owner has recorded the repo's risk assessment in `.jig/process/config.json` and satisfied every active gate for its declared hazards.

## Givens

- `[seen]` `v0.21.0` added `hazards` (`private data`, `credentials`, `money`, `legal limits`, `a physical device`, `an open network port`, `deleting what cannot be restored`) and `exposure` (`the owner`, `invited people`, `the public`) to `.jig/process/config.json` and documented them in `plugin/templates/jig/process/rules/rules-data.md:19–26`.
- `[seen]` `.jig/project/specs/standards-rulesets.md:13, 31` records the owner's 2026-12-05 ruling (*"I like hazards and exposure. I dont think it has to be done at day one. I'd say before the first release, the owner needs to do a risk assessment and fill those out with the model."*) while leaving the `hazards` and `exposure` refusals in `jig release` out of `standards-rulesets.md`.
- `[seen]` Currently `jig release` enforces `D24` (backup restore before raising `exposure`) for `rules-data.md` repos and records `--force` overrides in the release commit message, but does not require `hazards` and `exposure` before a repo's first release or gate non-database hazards when `exposure` rises.
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row per feature and defines `check.sh` / `tests/smoke.sh` as `jig`'s quick and complete checks.

## Decisions

- `Interpreted:` Day-one prototyping stays zero-ceremony: `jig init` leaves `hazards` and `exposure` unset, and normal job commits/merges never prompt for them.
- `Interpreted:` At `jig release`:
  1. **First-release assessment gate:** Refuse `jig release` if `hazards` or `exposure` is missing from `.jig/process/config.json` (explicitly allowing `"hazards": []` when the owner assessed zero hazards), naming the missing key and asking the owner to record the risk assessment.
  2. **Exposure-escalation baseline:** Compare current `exposure` (`the owner` < `invited people` < `the public`) against the previous release tag's `config.json`. On a repo's **first release** (no prior tag) to `invited people` or `the public`, treat `exposure` as rising from unset $\rightarrow$ declared level; if a prior release tag predates the `exposure` field, treat the prior level as `"the owner"`.
  3. **Active hazard gates when `exposure` rises (including first release above `"the owner"`):**
     - `private data` / `credentials` (or `exposure == "the public"`): require `jig`'s existing privacy/secrets check (`jig privacy` / pre-push privacy rules) to pass cleanly—**failing closed and never echoing the matched secret or PII value** in stderr/logs (reporting only file path, line number, and rule class)—plus `D24` backup-restore date when `data` is configured.
     - `a physical device`, `money`, `legal limits`, `an open network port`, `deleting what cannot be restored`: until a dedicated mechanical checker exists for a hazard, require a dated owner sign-off entry in `config.json` (e.g. `hazard_signoffs: {"<hazard>": "<YYYY-MM-DD>"}`) at or after the previous release, keeping every hazard accounted for without inventing heavy machinery.
     - `Interpreted:` `credentials` takes both, the privacy check and the dated sign-off: that check knows no key or password by its look, so it is no mechanical checker for the hazard. Seen in review: a repo listing `credentials` and tracking a cloud provider's secret and a private-key header was released to the public with no refusal.
     - `--force` overrides any hazard refusal and records the bypassed hazard(s) in the release commit message (`[seen]` matching existing `--force` staged-file behavior).
- `Interpreted:` **Registry note:** release and privacy checks read the machine's repo list, which holds each repo's name, path and aliases only; they keep unknown keys, use `/` paths, and find a repo's dotfolder by the contract's read-only look (`interoperability-contract-doc.md`), never by a registry field.
- `Interpreted:` **One ordered refusal list.** `jig release` prints every refusal in one list, in this order: the `cites` rows that are changed, missing, behind or not reached (`cites-list.md`), then the first-release assessment, then the escalation gates for each hazard, so the owner reads one set of reasons, not two reports. `--force` covers only the hazard refusals and says so.
- `Interpreted:` Document the gate concisely in `rules-release.md` (keeping `rules-release.md` well under `RULES_CAP = 200`).

## Done when

- [ ] `jig release` refuses a repo's first release when `hazards` or `exposure` is missing from `.jig/process/config.json` (`Interpreted:` allowing `"hazards": []` when explicitly assessed).
- [ ] `jig release` enforces active hazard gates both on a first release above `"the owner"` and whenever `exposure` increases over the previous release tag (`Interpreted:` treating a prior tag without `exposure` as `"the owner"`, failing closed without echoing matched secret/PII strings on privacy/secrets refusal, and recording any `--force` bypass in the release commit message).
- [ ] `rules-release.md` documents the gate concisely while staying under 200 lines.
- [ ] `marketing/FEATURES.md` reflects the `jig release` hazards/exposure gate (`[seen]` `AGENTS.md` rule).
- [ ] Smoke tests cover: unassessed first-release refusal, `"hazards": []` + `"exposure": "the owner"` passing, first release to `"the public"` and `exposure` escalation refusal + pass, canary-token refusal verifying stderr does not echo the canary value, and `--force` commit-message audit line.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and touched smoke tests pass.

## Out of scope

- Requiring `hazards`/`exposure` during `jig init` or normal feature-branch work (`[seen]` per the owner's 2026-12-05 ruling in `standards-rulesets.md:13`).
- Adding new domain rulesets (handled by `rules-data.md`, `standards-rulesets.md`, and `firmware-domain-ruleset.md`).

## Touches

- `jig`'s release module (`plugin/templates/jig/jig.py` or post-`jig-modules` release module)
- `plugin/templates/jig/process/rules/rules-release.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/` (`release` smoke section)

## Alternatives considered

- `Interpreted:` **Require `hazards` and `exposure` at `jig init` (day one)** — rejected: conflicts with the owner's 2026-12-05 ruling (*"I dont think it has to be done at day one. I'd say before the first release..."*, `[seen]` in `standards-rulesets.md:13`).
- `Interpreted:` **Keep `hazards`/`exposure` enforced only in `rules-data.md`** — rejected: repos without PostgreSQL (firmware devices, CLIs, web frontends with credentials/open ports) still have real hazards that should be assessed before raising exposure.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
