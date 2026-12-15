# reported-fixes: four small faults other repos reported, fixed in one job

Source: a repo on jig, 2026-12-04 (jig-?feedback-2026-12-04-staged-index-false-m2): "`jig check` flags a correct, uncommitted decisions index as hand-edited"
Source: a repo on jig / 2026-12-04 (staged as feedback-2026-12-04-staged-index-false-m2.md)
Source: a repo on jig, 2026-12-04 (jig-?feedback-2026-12-04-holder-names-check-path): "An invariant held by a check in check.sh can't name its holder on its page"
Source: a repo on jig / 2026-12-04 (staged as feedback-2026-12-04-holder-names-check-path.md)
Source: the owner, 2026-12-03, in a repo on jig (jig-?feedback-2026-12-03-leftover-not): "We need a generalized way of naming this, recognizing it, and preventing it from entering our docs or our thinking."
Source: a repo on jig / 2026-12-03 (staged as feedback-2026-12-03-leftover-not.md)
Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-replaces-cannot-name-pending-idea): "A record's Replaces cannot name a `?-<slug>` idea"
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-replaces-cannot-name-pending-idea.md)
Scope: 1.0.0/release-0-21-1

## Intent
`jig check` reads the decisions index the same way staged or not; an invariant's holder may be a check in the repo's check script; text that replaces a corrected claim says only what is true now; and a record may replace an idea opened and decided in the same job.

## Done when
**The index** (main, `jig.py` `in_index` and M2's index line):
- [ ] M2 compares the decisions index stripped on both sides. In a throwaway repo, with a changed record and the index `jig merge` would write left uncommitted, `jig check` prints no M2 line for the index; an index edited by hand still gets it, staged or not (smoke).

**The holder** (main: `holder_names_review` strips inline code from the holder clause, `process_lines` reads every `.jig/` path on a page's line):
- [ ] `rules-docs.md` (Invariants) names a fourth holder: a check in the repo's check script, named by its step, beside a named test, what is seen on screen and a board. The contract finding's text names all four (smoke).
- [ ] In a throwaway repo with a `check.sh` that runs a non-test check and a page whose invariant is held by it, written as the rule says, `jig update` lists neither the page-contract finding nor the "names how the repository is worked" line for that page, and the hook accepts the commit (smoke).

**Leftover not:**
- [ ] `rules-docs.md` names a **leftover not** in a few lines: text that denies something only a reader of the old mistake would think of. Its test: read the sentence as someone who never saw the old version; if they would ask "okay, and?", cut it. A "not" stays when a reader with no history would really make the mistake, when it is a rule people must follow, or when it marks what is open. The history goes to a record's Context, a spec's Alternatives considered, or git. `rules-decisions.md` points to it once.
- [ ] The reviewer skill asks it as one question, blocking when the owner's ruling removed x and the change still names x; the drafter and worker skills say, in one line each, when the owner removes x, delete x.

**Replaces a job-new idea:**
- [ ] `## Replaces` accepts a job-new idea's placeholder, and `jig merge` numbers it as it numbers a record's: a record with `Replaces: idea ?-foo` passes check and, after merge, reads `idea NN (<sha>)` (smoke). `rules-decisions.md` (Ideas) lists it among the ways an idea leaves.

**Every part.**
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `decisions`, `docs` and `update` smoke sections pass while building.

## Out of scope
- Offering other repos' existing text for a leftover-not clean-up (the report's retro step): each repo's own sessions, on its owner's word.
- Refusing a leftover not by pattern: no command can tell one from a real rule.

## Touches
- `plugin/templates/jig/jig.py` (`in_index` or M2's index line, the page-contract finding's text, `REPLACES_IDEA`, `number_placeholders`)
- `plugin/templates/jig/process/rules/rules-docs.md` (Invariants, a leftover not), `rules-decisions.md` (Ideas, a pointer)
- `plugin/skills/reviewer/SKILL.md`, `drafter/SKILL.md`, `worker/SKILL.md`
- `tests/smoke.sh` (`decisions`, `docs`, `update`)

## Alternatives considered
- Holder option 1, `process_lines` skipping a `.jig/process/scripts/` path in the holder clause: rejected for option 2, which keeps "how the repo is worked never goes to a page" whole and names the holder by its step. [seen: `rules-docs.md`; the staged code ruleset and the promises report both treat a check as a holder]
- A hook against leftover nots: rejected, since a pattern can't tell a leftover from a real rule or an open item. [seen: the report's own exceptions]

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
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
- Kept separate from requirement-sources: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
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
- Interpreted, unanswered (the owner's): the holder fix. (1) `process_lines` skips a `.jig/process/scripts/` path in an invariant's holder clause; (2, recommended) the contract names a fourth holder, a check in the repo's check script named by its step, with AGENTS.md's `check:` line naming the script. Because 2 keeps pages free of the repo's process paths and matches what the code ruleset and the promises report already call a holder.
- Interpreted: the name "leftover not" is the reporter's proposal; the owner asked for "a generalized way of naming this".
- The owner placed this report and the three others in `1.0.0/reported-fixes`; the Replaces report joins them in the roadmap proposal.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
