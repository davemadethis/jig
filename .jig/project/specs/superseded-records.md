# superseded-records: a superseded decision record is deleted, kept only in git, and the hook and update agree

Source: the owner, 2026-12-14, in jig's hubnode session: "I'd rather delete the old record, kept only in git, and keep only the new superceding decision. Make sure hook and update agree on that after this spec gets built."
Source: a repo on jig, 2026-12-14: "`jig update` still tells the owner to remove a superseded decision record that M2 refuses to delete"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-update-still-lists-superseded-records.md)
Source: a repo on jig, 2026-12-08: "`jig update` tells the owner to delete decision records that the hook refuses to delete"
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-superseded-records-removal.md)
Source: a repo on jig, 2026-12-04, §1: "Update tells you to remove a superseded decision record, then the hook refuses the removal"
Scope: 1.0.0/release-0-21-1

## Intent
A decision in force has one record. When a new record replaces an old one, the old one is deleted, and git's history keeps its text. M2 accepts that deletion, and `jig update` lists every superseded record still on disk for removal, so the two say the same thing.

## Done when
- [ ] M2 accepts deleting record A in the commit that adds a record B whose `## Replaces` names A, or in any later one where A's status line said `superseded by B` and B is on disk or in git's history, so a chain of superseded records leaves in one commit (smoke).
- [ ] M2 still refuses deleting a record that no record's `## Replaces` names, unless the changelog's move line names it (smoke).
- [ ] A record whose `## Replaces` names a deleted record passes M2: Replaces may name a number with no file, since git's history holds it. A Replaces naming a number the folder has never held is still refused (smoke).
- [ ] Writing a supersession needs no status edit: B with `## Replaces` naming A, and A deleted, in one commit. A record whose Replaces names another that is still on disk with no `superseded by` status amends it, as now (smoke).
- [ ] `jig update` lists each record on disk whose status says `superseded by` a record, on disk or in git's history, as "D-NNNN is superseded by D-MMMM: remove it; git keeps it". On a repo with such a record, the dry run lists it, `git rm` of it commits, and the next dry run lists nothing (smoke). It lists nothing for the single log's entries any more: STAMP 17 converted every log to records.
- [ ] `jig merge`'s `.jig/product/decisions/README.md` lists only records on disk, and its numbering still never reuses a number git's history holds (smoke).
- [ ] `rules-decisions.md` ("Never edited, never deleted" and the opening paragraph), `rules-docs.md` (Homes: `.jig/product/decisions/`), the update skill's "A record is never deleted", `docs/records.md`, `docs/glossary.md` (record), and `jig.py`'s README text and comments say: a record is never edited but on its status line, and is deleted once a later record replaces it, kept in git.
- [ ] `trim.md` no longer carries the `superseded_kept` removal or its reports' Source lines; `update-1-0.md` still carries the 12-04 report's other sections.
- [ ] `marketing/FEATURES.md`'s decision-records row says superseded records are deleted, and why (one record per decision in force; git keeps the rest). `CHANGELOG.md` under `## Unreleased`, Changed: superseded records are removed; `jig update` lists those to remove.

## Out of scope
- Ideas: an idea's Supersedes is a proposal's and retires nothing, so ideas keep their rule.
- Records that move to another repo of the family: the move line stays as it is.

## Touches
- `plugin/templates/jig/jig.py` (`record_rules` M2, `superseded_kept`, `files_to_review`, the decisions README writer, the records comments)
- `plugin/templates/jig/process/rules/rules-decisions.md`, `plugin/templates/jig/process/rules/rules-docs.md`
- `plugin/skills/update/SKILL.md`, `plugin/skills/worker/SKILL.md`, `plugin/skills/stage/SKILL.md`
- `plugin/templates/jig/process/rules/rules-jobs.md`, `plugin/templates/jig/process/rules/rules-metarepo.md`, `plugin/templates/jig/process/rules/rules-pararepo.md`, `plugin/templates/jig/process/templates/decision.md`
- `docs/records.md`, `docs/glossary.md`
- `tests/smoke.sh`
- `marketing/FEATURES.md`, `CHANGELOG.md`
- `.jig/project/specs/trim.md`
- Process work: rules (`rules-decisions.md`), by the Homes test in `rules-docs.md`.

## Alternatives considered
- Delete `superseded_kept`, keep every record (trim's plan and both reports' fix): rejected by the owner, 2026-12-14, who wants only the decision in force kept. [seen]
- Keep superseded records and hide them from the README: rejected. The folder would still hold two records for one decision, which is what the owner asked to end. [assumed]

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-wrapped-invariants: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cards-every-turn: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from check-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from coordinator-subnode: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-system-guides: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-variant-staging: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from empty-check: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from handoff-review-flow: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from hubnode-guardrails: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from jig-modules: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from lighter-pinning: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from links: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from meta-para-shape: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from one-header-reader: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from per-repo-mcp: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from privacy-job-branches: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from promises: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from record-and-handoff: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from release-and-rollout: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from roadmap-waits: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from setup-config-access: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from skills-point-only: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from source-provenance: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from standards-rulesets: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from survey-page-paths: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from tests-by-module: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from trim: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from update-1-0: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from worker-chain: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Interpreted: B's `## Replaces` is the record of what it replaced, so a deleted A needs no tombstone file, and `jig decision <A's number>` may say "superseded by B, in git's history" from B's Replaces.
- The owner, 2026-12-03, ruled "drop the wrong remove line in trim". The owner's 2026-12-14 words supersede that: the remove line is right, and the hook changes to match it.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
