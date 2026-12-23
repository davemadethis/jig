---
id: 01MA26XHW00PF09JAVG5FT39Y0
kind: spec
target: this
change: new
destination: .jig/project/specs/worker-chain.md
source: the owner, jig hubnode session, 2026-11-30 (staged as worker-chain.md)
---
# worker-chain: a worker until its third strike, the investigator's one fix round, and every role a subnode

Source: the owner, jig hubnode session, 2026-11-30 (staged as worker-chain.md)

Source: the owner, 2026-11-30, in jig's hubnode session, on what makes a job's build time go up: "Perhaps subsequent fixes should use the remaining context to set up the next worker with what they need to fix in a fresh session?" Then, replacing the one-round-per-worker design first staged here: "I think our new shape is worker 1 goes until it hits a bug, which runs in a new session to find the problem, then instead of handing back to worker 1 it should either fix it itself since it has the context or set up worker 2 to fix it, who then runs 3 rounds before starting another bug session. I think the cycle of one review fix then pass probably leaves compaction on the table and slows down overall work because I'm required for a start." Asked whether the bug session should get one fix round before opening the next worker, the owner answered: "yes, rewrite worker-chain with this design". On subagents: "yes run those as subnodes from now on". Split from the staged `systems-and-modules` spec, 2026-11-30: "Go ahead and split into 5 jobs in that order." This was job 1 of 5, now second, after `systems-map`.
Source: the owner, 2026-11-24, in a repo on jig, from the waiting spec `bug-tier-model-family`: "tiers refer to the ranking of model at any model version. opus 5 and 5.5 are both tier 2. We dont need to have a 5-5 or a 5 key to know that, that's overcomplicating it." Folded in here on the owner's word, 2026-11-30 ("Batch 2: agreed on all, settled"), since both rewrite the briefs' `running` line, and removed from trunk.
Source: a repo on jig, 2026-12-22, issue 1: "A checker on the next minor version of its family stops every gate" (staged as feedback-2026-12-22-model-version-stop-and-deferred-row-review.md)

## Intent
A worker keeps its job until its third strike. The investigator then runs in a new session, finds the cause, and takes one fix round itself. If that round is blocked, it briefs a fresh worker, who gets three strikes of its own. Every role runs as a subnode session, and a model's tier is read from its family at any version.

## Done when
- [ ] **A worker's three strikes.** A worker keeps its job through its build and every fix round until its third strike, as today. Strikes stay as `rules-workflow.md` counts them, with should-fix, optional and evidence findings costing none. Nothing says a worker hands off after one round.
- [ ] **The investigator's one fix round.** At a worker's third strike, the investigator runs in a new session in the job's worktree, as today, and writes the bug spec (`Bug-for: <job>`). The owner rules on each of its findings before any fix. Then the investigator fixes on the job's branch, and its fix goes to a review-change in a new reviewer subnode.
  - **Review clean:** the investigator carries the job on like a worker, through the should-fix round and the handoff.
  - **Review blocked:** that strike is its one. It writes a fix brief, `.git/jig/briefs/<job>-work-<n>.md`, listing:
    - the review's findings;
    - the bug spec's path;
    - what it learned: where the readers are, what failed;
    - where to look.

    The hubnode starts worker `<n>` as a new subnode, `<job> work <n>`, from that brief.
- [ ] **Counting.** After a bug spec, the investigator's review is its one strike, and the next worker gets three more. So `jig reviewed` refuses a fourth blocking review after a bug spec until a new bug spec is committed, and the cycle repeats. A bug spec still lifts the limit only for the part it was written in (smoke).
- [ ] **`jig next <job>` names the step and the session:**
  - "investigate, new session" at a worker's third strike;
  - "bug fix, continue <investigator>" after the owner's rulings;
  - "work <n>, new session, from <brief>" after a blocked bug round;
  - "fix, continue work <n>" otherwise (smoke on each).
- [ ] **Every role runs as a subnode session,** reviewer and checker included, never a subagent. A start the host refuses becomes a proposal card or a question to the owner, never a subagent.
- [ ] The hubnode, subnode, worker, investigator and reviewer skills and `rules-workflow.md` (the Fix and Bug rows, Contracts) say the above, each rule once.
- [ ] **Model family** (from `bug-tier-model-family`).
  - The hubnode skill defines a model's family: its id with the version dropped (the trailing number parts, and any bracketed or date suffix). A tier is a family at any version, read from `tiers.json`'s `model` values. An exact id wins. A family two tiers share maps to the lesser tier, and the floor line says it rests on that guess. No family is named in the text.
  - The hubnode's start maps its own model to a tier by family. The stale branch applies only to a family `tiers.json` doesn't name.
  - Every role's Brief says: "if your own model is another family than this line's (the id with its version dropped), reply with only your `running` line and stop". The subnode skill stops on a different family. The `running` line still reports the exact id, which is what `--ran` records.
  - Evidence:
    - `grep -c claude- plugin/tiers.json` is unchanged, and no per-version keys are added;
    - `grep -rniE 'opus|sonnet|haiku|fable' plugin/skills/` prints nothing;
    - a session on an id `tiers.json` doesn't list, but whose family it does, reports that family's tier;
    - a subnode whose id differs from its brief's only by version is briefed, not stopped.
- [ ] **Smoke runs from its own copy.** bash reads a script as it runs it, so an edit to `tests/smoke.sh` during a run broke the run still reading it. Smoke now copies itself into its run folder at the start and runs every section from that copy. Smoke shows it: a run with `tests/smoke.sh` rewritten mid-run still finishes and reports the old copy's results.
- [ ] `marketing/FEATURES.md` has a row for the worker chain, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs at this job's own gate.
- [ ] The symptom: a checker started with the host's `sonnet` alias, which the host runs as a newer minor version than `tiers.json` names, runs the gate's complete check with no question to the owner. A brief naming `claude-sonnet-5-5`, answered by `claude-sonnet-5-6`, goes on. One answered by `claude-haiku-5-5` stops.

## Out of scope
- Handing off when a session's context is X% full: a session can't read its own percentage.
- A rule against editing tests while a run of them is queued: smoke's copy makes it unneeded in jig. Another repo's own runner is that repo's.
- The other four jobs: `systems-map`, `jig-modules`, `tests-by-module` and `skills-point-only`.

## Touches
- `plugin/templates/jig/jig.py` (`jig next`, `jig reviewed`'s strike count)
- `plugin/templates/jig/process/rules/rules-workflow.md`
- `plugin/skills/hubnode/SKILL.md`, `subnode/SKILL.md`, `investigator/SKILL.md`, `worker/SKILL.md`, and every role skill's Brief (drafter, investigator, worker, reviewer, checker)
- `tests/smoke.sh`
- `docs/workflows.md`, `marketing/FEATURES.md`

## Alternatives considered
- One build and one fix round per worker, then a fresh worker from a brief: the first design staged here, rejected by the owner. It "leaves compaction on the table and slows down overall work because I'm required for a start". [seen: of 38 merged jobs, 16 had two or more blocking reviews, so most fix rounds would have needed a new session and the owner's click]
- The fix after a bug spec goes back to worker 1, as today: rejected. It hands the problem to the context that failed at it three times, and has compacted most. [seen: the 10 jobs with three or more blocking reviews ran 4 to 19 reviews each]
- The investigator always hands the fix to a new worker: rejected. The investigator holds the freshest context on the cause, and a pass needs no new session. [seen: the owner chose "fix it itself since it has the context or set up worker 2"]
- Reviews and checks as subagents: rejected by the owner: "yes run those as subnodes from now on". [seen]

## Decisions
- The owner, 2026-11-30: the investigator gets one fix round (one strike) before a new worker opens.
- The owner, 2026-11-30, on smoke's copy: "I agree fix it in the smoke". Seen 2026-11-30: two of records-and-ledgers' `pointers` runs were void because the worker edited `tests/smoke.sh` while they read it.
- The owner, 2026-11-30, on the host refusing starts on automated turns: "Noted". A new session in the chain may arrive as a card for the owner to start.
- Seen: the investigator runs at tier 2, effort 1, and a worker at tier 2, effort 3 (`jig roles`). The bug fix round costs more per round, on the hardest problem in the job.
- The owner, 2026-11-30, on the order: this job first, "Go ahead and split into 5 jobs in that order." Then, on 2026-11-30, the owner moved `systems-map` ahead of it ("Could systems-map go before worker-chain?", then "Let's start systems-map on my PC"): nothing in systems-map needs this job's code. This job runs second.
- The owner: no release when records-and-ledgers merges. This job and the four after it ship together, in one later release.
- Seen on trunk at 301a064: the hubnode and reviewer skills still run reviews as subagents, no skill defines a model family, and `tests/smoke.sh` doesn't copy itself, so every item above is still to build.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
