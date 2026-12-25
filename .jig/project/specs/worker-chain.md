---
id: 01MA26XHW00PF09JAVG5FT39Y0
kind: spec
target: this
change: new
destination: .jig/project/specs/worker-chain.md
source: the owner, jig hubnode session, 2026-11-30 (staged as worker-chain.md)
---
# worker-chain: a worker until its third strike, the investigator's one fix round, and a review in a fresh context the worker starts

Source: the owner, jig hubnode session, 2026-11-30 (staged as worker-chain.md)

Source: the owner, 2026-11-30, in jig's hubnode session, on what makes a job's build time go up: "Perhaps subsequent fixes should use the remaining context to set up the next worker with what they need to fix in a fresh session?" Then, replacing the one-round-per-worker design first staged here: "I think our new shape is worker 1 goes until it hits a bug, which runs in a new session to find the problem, then instead of handing back to worker 1 it should either fix it itself since it has the context or set up worker 2 to fix it, who then runs 3 rounds before starting another bug session. I think the cycle of one review fix then pass probably leaves compaction on the table and slows down overall work because I'm required for a start." Asked whether the bug session should get one fix round before opening the next worker, the owner answered: "yes, rewrite worker-chain with this design". On subagents: "yes run those as subnodes from now on". Split from the staged `systems-and-modules` spec, 2026-11-30: "Go ahead and split into 5 jobs in that order." This was job 1 of 5, now second, after `systems-map`.

Source: the owner, 2026-12-24: "amend worker-chain: a worker is a session, other roles may be subagents"; "the worker starts its reviewer as a subagent"; "the investigator stays a new session".

Source: the owner, 2026-12-23 (staged as fresh-context-wording.md): "A subagent with only the packet a session would get is "a fresh session" for all intents and purposes, but to avoid confusion I agree you should update the wording so it's explicit." Then: "Now that it's fixed here, please check jig and cjig for the same phrasing that could lead to the same misunderstanding. If found, /jig:stage to each one it's version of the fix you did here." And: "No I want workers in a subnode because they start a job, everything else can be a subagent started by that worker so that a single start can finish a job, make sense?" All three were said in the hubnode session of a sibling variant of jig, about that variant's own rules; the second asked for this check of jig's.

## Intent
A worker keeps its job until its third strike. The investigator then runs in a new session, finds the cause, and takes one fix round itself. If that round is blocked, it briefs a fresh worker, who gets three strikes of its own. A worker is a session; the other roles may be subagents, and the worker starts its reviewer as a subagent, so one start can finish a job. jig says one thing about who reviews: a review needs a fresh context, which a subagent or a session gives when it gets only the inputs `/jig:reviewer` names and none of the conversation.

## Done when
- [ ] **A worker's three strikes.** A worker keeps its job through its build and every fix round until its third strike, as today. Strikes stay as `rules-workflow.md` counts them, with should-fix, optional and evidence findings costing none. Nothing says a worker hands off after one round.
- [ ] **The investigator's one fix round.** At a worker's third strike, the investigator runs in a new session in the job's worktree, as today, and writes the bug spec (`Bug-for: <job>`). The owner rules on each of its findings before any fix. Then the investigator fixes on the job's branch, and its fix goes to a review-change, by a reviewer it starts as a worker does.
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
  - "fix, continue work <n>" otherwise;
  - for a review-work or a review-change, "reviewer, fresh context, the worker starts it" ("the investigator starts it" in its fix round), and no `start it now`, which is the hubnode's cue;
  - for a draft's read, which the hubnode starts, "reviewer, fresh context, start it now" (smoke on each).
- [ ] **A worker is a session; other roles may be subagents.** The worker starts its reviewer as a subagent:
  - Once its checks pass, the worker runs `jig checkout review <job>` and starts the reviewer there, at the reviewer's settings, with `/jig:reviewer`'s Brief and nothing of its own conversation. A review-change gets a new one each time.
  - It records the result with `jig reviewed` in the job's worktree, then fixes or hands off, with no message to the hubnode in between.
  - Where the host has no subagents, the worker reports, and the hubnode starts a new session for the review.
  - A session the host refuses to start goes as the hubnode skill says on trunk: an idle session of its role, else the head of the owner's next turn, never a question.
- [ ] **"Fresh context" is the one term.** `rules-workflow.md` says once what it means: a subagent or a session given only the inputs `/jig:reviewer` names, which has seen none of the conversation. That holds for a draft's read as for a review. Each of these says "fresh context" for a review or a read, and names who starts it where it names anyone:
  - `jig.py`: the fixed rule, "a fresh context for every review"; the reviewer's `session` value and its comment in `ROLES`; `owner_said`'s line;
  - `rules-workflow.md`: the roles table; the Fixed paragraph; session rule 3, where the reviewer's fresh context is a subagent, or a new session where the host has none;
  - `plugin/skills/hubnode/SKILL.md`: Assigning a step (when a new session starts; A draft's read; **review**, which the worker starts) and Reconfiguring;
  - `plugin/skills/worker/SKILL.md`: the end of Evidence, Handoff's step 1 (the worker records the review) and Fix; `plugin/skills/reviewer/SKILL.md`: Brief ("The hubnode starts this role");
  - `README.md`, step 5; `docs/workflows.md`: the roles table, the paragraph on what is fixed, `start it now` and the drawing's alt text; `docs/jobs.md`: the draft's read and Handoff; `docs/commands.md`: `jig next`'s line;
  - `assets/roles-and-flows-light.svg` and `-dark.svg`, redrawn by `scripts/roles_svg.py`;
  - `tests/smoke.sh`: the four lines that hold the old words (sections `workflow`, `svg`, `help`).

  `git grep -niE "fresh session" -- plugin README.md docs assets scripts tests` prints nothing, and `python3 scripts/roles_svg.py --check` passes.
- [ ] The fixed rule holds what it held: a config that sets the reviewer's `fresh` or `session` is still refused, naming the rule in its new words (smoke).
- [ ] The hubnode, subnode, worker, investigator and reviewer skills and `rules-workflow.md` (the Fix and Bug rows, Contracts) say the above, each rule once.
- [ ] `marketing/FEATURES.md` has a row for the worker chain, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs at this job's own gate.

## Out of scope
- Handing off when a session's context is X% full: a session can't read its own percentage.
- A rule against editing tests while a run of them is queued: smoke's copy (`fix-2026-12-23`) makes it unneeded in jig. Another repo's own runner is that repo's.
- The other four jobs: `systems-map`, `jig-modules`, `tests-by-module` and `skills-point-only`.
- The reviewer sessions a wave starts (`WAVE_PER_JOB`): `wave-plan` keeps that pool as the fallback for a host with no subagents, and prints the smaller count for one that has them.
- What a reviewer is given, its tier and its effort: none of the owner's words change them.
- The wording of jig's sibling variants: each is its own repo's.

## Touches
- `plugin/templates/jig/jig.py` (`jig next`, `jig reviewed`'s strike count, `ROLES`, `FIXED_RULES`, `owner_said`)
- `plugin/templates/jig/process/rules/rules-workflow.md`
- `plugin/skills/hubnode/SKILL.md`, `subnode/SKILL.md`, `investigator/SKILL.md`, `worker/SKILL.md`, and every role skill's Brief (drafter, investigator, worker, reviewer, checker)
- `tests/smoke.sh`
- `README.md`, `docs/workflows.md`, `docs/jobs.md`, `docs/commands.md`, `marketing/FEATURES.md`
- `assets/roles-and-flows-light.svg`, `assets/roles-and-flows-dark.svg`
- Shared with `stubnodes-go`, which edits `plugin/skills/hubnode/SKILL.md`, `subnode/SKILL.md`, `rules-workflow.md`, `docs/workflows.md` and `docs/jobs.md` and merges first: find each place by its words.

## Alternatives considered
- One build and one fix round per worker, then a fresh worker from a brief: the first design staged here, rejected by the owner. It "leaves compaction on the table and slows down overall work because I'm required for a start". [seen: of 38 merged jobs, 16 had two or more blocking reviews, so most fix rounds would have needed a new session and the owner's click]
- The fix after a bug spec goes back to worker 1, as today: rejected. It hands the problem to the context that failed at it three times, and has compacted most. [seen: the 10 jobs with three or more blocking reviews ran 4 to 19 reviews each]
- The investigator always hands the fix to a new worker: rejected. The investigator holds the freshest context on the cause, and a pass needs no new session. [seen: the owner chose "fix it itself since it has the context or set up worker 2"]

## Decisions
- The owner, 2026-12-24: "amend worker-chain: a worker is a session, other roles may be subagents", and "the worker starts its reviewer as a subagent". This replaces the 2026-11-30 "yes run those as subnodes from now on".
- The owner, 2026-11-30: the investigator gets one fix round (one strike) before a new worker opens.
- Seen: the investigator runs at tier 2, effort 1, and a worker at tier 2, effort 3 (`jig roles`). The bug fix round costs more per round, on the hardest problem in the job.
- The owner, 2026-11-30, on the order: this job first, "Go ahead and split into 5 jobs in that order." Then, on 2026-11-30, the owner moved `systems-map` ahead of it ("Could systems-map go before worker-chain?", then "Let's start systems-map on my PC"): nothing in systems-map needs this job's code. This job runs second.
- The owner: no release when records-and-ledgers merges. This job and the four after it ship together, in one later release.
- The model-family item moved to `fix-2026-12-23` on the owner's word, 2026-12-23 ("move the model-family fix into fix-2026-12-23"), with its two `Source:` lines.
- `[seen]` On trunk the hubnode starts the reviewer, as a subagent where there is one (`plugin/skills/hubnode/SKILL.md`, **review**; `plugin/skills/reviewer/SKILL.md`, Brief), while the fixed rule, the roles table, the README and the docs say "a fresh session", and `jig next` says "new session, start it now". So every item above is still to build.
- The staged fresh-context-wording.md said the hubnode starts jig's reviewer and that nothing about who starts it changes. The owner's words of 2026-12-24 replace that. Its term stays.
- `[seen]` The worker records its reviewer's result, since on trunk whoever dispatched a review records it (`docs/jobs.md`, Handoff). `wave-plan`, a later spec, moves that record to the reviewer.
- `[seen]` A start the host refuses is never a question: the merged `start-unasked` says so, from the owner's words of 2026-12-23 ("WHY DO YOU ASK"). This replaces this spec's older lines, that it becomes a proposal card or a question, which the owner had answered "Noted" on 2026-11-30.
- `Interpreted:` the investigator starts its own fix round's reviewer, because it does a worker's work in that round and the owner allows the other roles to be subagents.
- `Interpreted:` the hubnode still starts a draft's reader and the checker. The owner's words name only the worker's reviewer, and a draft or a gate has no worker waiting on it.
- `Interpreted:` Counting's "a fourth blocking review" is the new worker's fourth. After a bug spec jig takes one blocking review from the investigator and three from the new worker, then refuses the next, as the owner said: worker 2 "runs 3 rounds before starting another bug session".
- `Interpreted:` the words `jig next` prints for a review, above. Trunk's `start it now` would have the hubnode start a second reviewer.
- The "Smoke runs from its own copy" item and the owner's "I agree fix it in the smoke" moved to `fix-2026-12-23` on the owner's word, 2026-12-23 ("move worker-chain's smoke-copy item into smoke-run-steady; and fold smoke-run-steady into fix-2026-12-23's job"), folded into its run's-copy item.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
