# Waves: a scope's jobs and every session they need, started on one word

Source: the owner, 2026-12-14: "Can we batch work such that they go in waves and when a wave starts it opens every session it'll need on my word?" Then, of the per-job and per-wave session table: "I like this." "include waves in 0.21.1, mark 0.22.0 if you must. It should offer to start waves from jig:rig. Should we put limits on it? I'd say for now lets make the max size of a wave a scope... so you can accomplish a scope in one wave"
Scope: 1.0.0/release-0-21-1

## Intent
A wave is one roadmap scope's startable specs, opened as jobs together on the owner's one word, with every session the wave will need started then and held idle until the hubnode briefs it, so no later step waits on the owner to start a session.

## Done when
- [ ] `jig rig` prints, for each scope with two or more specs that can start now (no open job builds them, no unmet `after`), one line `wave: <phase>/<scope>: <N> jobs, <S> sessions (<N> workers, <2N> reviewers, 1 checker, 1 investigator, 2 spare reviewers)`, and `--json` carries `waves: [{scope, specs, sessions}]` (smoke `rig`).
- [ ] A wave never spans two scopes: a scope's specs that can't start yet stay out of its line, and a spec held in no scope is never in a wave (smoke `rig`).
- [ ] The rig skill offers each printed wave as one decision ("start wave <scope>"), and on the owner's yes the hubnode opens each spec as a job and starts the pool the line names.
- [ ] The hubnode skill (Assigning a step) says: a wave's sessions start on the owner's turn, each at its role's settings with the holding prompt (only the `running` line, then wait); each step is a message briefing one idle session of its role; a session briefed for one review is never briefed for another, so every review keeps a fresh context; a used-up pool is topped up on the owner's next message.
- [ ] `rules-workflow.md` names Wave in the flows table beside Batch: trigger "the owner's yes on a rig wave", controls "one scope at most; its sessions start on that word; one batch check". `jig flows` prints it (smoke `workflow`), and the roles-and-flows drawings are redrawn from FLOWS.
- [ ] `marketing/FEATURES.md` has a Waves row, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh rig workflow svg` pass while building.

## Out of scope
- A wave larger than one scope: the owner set one scope as the limit for now.
- Changing a session's model or effort after it starts: a pool session starts at its role's settings, as every session does.
- Gating and merging a wave: it is a batch, as `jig flows` (Batch) already says.

## Touches
- `plugin/templates/jig/jig.py` (`rig_state`, `rig_text`, `FLOWS`)
- `plugin/skills/rig/SKILL.md`, `plugin/skills/hubnode/SKILL.md`
- `plugin/templates/jig/process/rules/rules-workflow.md`
- `docs/workflows.md`, `docs/commands.md`
- `assets/roles-and-flows-light.svg`, `assets/roles-and-flows-dark.svg`
- `tests/smoke.sh`
- `CHANGELOG.md`
- Process: a procedure the hubnode runs, so its home is a skill (`rules-docs.md`, Homes), with the flow in `rules-workflow.md`.

## Alternatives considered
- One session doing every role, so nothing needs starting — rejected because a review needs a fresh context (a fixed rule) and the jobs would no longer run in parallel — reason is [seen].
- Start each session at its step, as now — rejected because the host refuses to start a session on a turn another session's message began, so every review waited on the owner to click a card — reason is [seen].
- Waves across several scopes — rejected because the owner set one scope as the limit — reason is [seen].

## Decisions
- Kept separate from bug-foldin-unticked: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-wrapped-invariants: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cards-every-turn: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from check-records: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from coordinator-subnode: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-system-guides: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-variant-staging: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from empty-check: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from handoff-review-flow: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from hubnode-guardrails: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from jig-modules: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from lighter-pinning: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from links: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from meta-para-shape: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from one-header-reader: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from per-repo-mcp: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from privacy-job-branches: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from promises: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from record-and-handoff: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from release-and-rollout: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from roadmap-waits: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from setup-config-access: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from skills-point-only: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from source-provenance: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from standards-rulesets: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from survey-page-paths: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from tests-by-module: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from trim: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from update-1-0: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from worker-chain: 0.22.0's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- The pool per wave is the owner's table: per job a worker, a review-work reviewer and a review-change reviewer; per wave one checker, one investigator for a Bug, and two spare reviewers.
- `docs/workflows.md` and the drawings are owned by job pairs while it is open; this job shares them once pairs merges (the owner, 2026-12-14: "pairs merges first").

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
