# bug-staged-attachments: a staged doc's folder of attachments is held, landed and dropped with the doc

Source: the owner, 2026-12-11, in a repo on jig: "Yes, file it", answering "File jig feedback that staging can't hold a doc's attachments?" The report: "A staged doc can't keep its attachments: a folder beside it is refused file by file"
Source: a repo on jig / 2026-12-11 (staged as feedback-2026-12-11-staged-attachments.md)
Scope: 1.0.0/release-0-21-1

## Why
1. Why was the reporting repo's commit refused? Under its 0.20.0 `jig.py` the hook read each file in a folder beside a held doc as a staged doc of its own, by its bare name, and none was held.
2. Why does it still go wrong on trunk? Since d748065 nested files are no items, so the hook says nothing of them; but `jig staging resolve` and `drop` move only the doc, and the folder stays behind in staging, tracked, with no doc.
3. Why? Staging knows one shape, a lone `.md` file: `staged_files`, `is_item`, resolve and drop all name `<STAGING>/<name>.md` and nothing beside it.

## Givens
- [seen] The report's jig was `72ef03a5e345`, which the report names as 0.20.0. Trunk's `is_item` counts only a `.md` directly in staging (d748065, 2026-12-09, in v0.21.0), so the refusal file by file, under bare names, no longer happens.
- [seen] Reproduced here on trunk's `jig.py` in a throwaway repo: `staging/x.md` held in No phase with `staging/x/{report.md,session-1.png}`; the folder needed `git add -f` (staging's `.gitignore` is `*`), then the commit passed. `jig staging resolve x.md` moved `x.md` to `specs/x.md`, committed, and left `staging/x/` tracked; the next commit passed with the orphan folder still there.
- [seen] `jig roadmap hold` force-adds the held doc only, not a folder beside it.
- [assumed] Other repos that stage on-screen feedback (screenshots, a report) meet the same need.

## One layer up
- Sibling: a decision record or a handoff note may cite any file in the repo; only a staged doc can't carry its own evidence.
- The same shape is solved for pages: "a page holding other files moves into a folder named for it". A staged doc's folder of the same name follows that pattern.

## Correction
A correction: a staged doc `x.md` may have a folder `x/` beside it. `jig roadmap hold` on the doc adds the folder with it; `jig staging resolve` moves the folder beside where the doc lands (a spec's into `specs/x/`), rewriting the doc's links to it; `drop` removes it; all in the same commit as the doc. A folder in staging with no doc of its name is listed by `jig staging` and refused by the hook under its real path.

## Intent
A staged doc keeps its attachments from staging through landing or dropping, with nothing left behind.

## Done when
- [ ] In a scratch repo, `staging/x.md` with `staging/x/` holding a PNG and a `.md`: `jig roadmap hold … x.md` stages both, and the commit passes; the hook reads neither file in the folder as an item (smoke).
- [ ] `jig staging resolve x.md` to a spec moves `x/` to `specs/x/` in the same commit, and a link in the doc to `x/session-1.png` still resolves (smoke).
- [ ] A `.md` in `specs/x/` is no spec: `is_spec` counts only a file directly in the specs folder (today it counts any `.md` under it, so `specs/x/report.md` would read as a waiting spec) (smoke).
- [ ] `jig staging drop x.md` removes `x/` in the same commit (smoke).
- [ ] A tracked folder in staging with no doc of its name is refused by the hook, naming `staging/x/session-1.png`, its real path (smoke).
- [ ] `rules-staging.md` says a staged doc may carry a folder of its name, and what happens to it.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh staging` pass while building.

## Out of scope
- Reading or checking the attachments' content.
- The reporting repo's files on its other machine's branch: that repo's own sessions restore them once it runs the fix.

## Touches
- `plugin/templates/jig/jig.py` (`roadmap hold`, `staging resolve` and `drop`, the hook's staging check, `jig staging`'s list)
- `plugin/templates/jig/process/rules/rules-staging.md`
- `plugin/skills/stage/SKILL.md` (where a stager puts attachments)
- `docs/commands.md`
- `tests/smoke.sh` (`staging`)

## Alternatives considered
- A hold may name any file (`staged:x/report.md`) — rejected because each attachment would need its own hold and its own landing, and a hold is one piece of work — this reason is [seen].
- Keep attachments outside the repo and link them — rejected because the drafter splitting the doc needs them in the repo, and the report's workaround (an untracked folder on one machine) lost them to the other — this reason is [seen].

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-trunk-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-wrapped-invariants: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cards-every-turn: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from check-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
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
- Kept separate from reported-fixes: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from retire-consolidate: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from roadmap-waits: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from setup-config-access: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from skills-point-only: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from source-provenance: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from standards-rulesets: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from superseded-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from survey-page-paths: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from tests-by-module: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from trim: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from update-1-0: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from worker-chain: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Interpreted: a spec's attachments land in `specs/<name>/`, a folder named for it, following pages' rule for a page holding files.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
