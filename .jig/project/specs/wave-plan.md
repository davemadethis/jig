---
id: 01MANGK0YN6QA4YE579RJGJ38D
target: jig
kind: spec
change: new
destination: .jig/project/specs/wave-plan.md
source: the owner / 2026-12-21
after: queue-slot-env.md
---
# wave-plan: one read-only wave-time planning step, `jig wave plan`, so a wave's optimizations are decided when the wave starts and no spec is touched before

Source:
- The owner, 2026-12-24: "the worker starts its reviewer as a subagent".
- The owner, 2026-12-24: "the worker passes scope questions to the hubnode, which cards them to me".
- The owner, 2026-12-25, on a job's investigator: "Is there a way we can let them start one, then try it's fixes, but ask it to start the second in a new session, leading to a stall that I have to check? That's a good way for me to prevent churn." Told it as one automatic investigator after a third failed review, then a stall until they say go on a second, and asked about it and a merge, the owner, the same day: "Both". It replaces their 2026-12-24 line that the investigator stays a new session.
- The coordinator's decision panel, 2026-12-24 (a button selection, not typed words), `update1-worker-reviewer-scope`: "Unify across all 3 flavors (worker starts reviewer)".
- The owner, 2026-12-21: approved folding a multi-model wave design's optimizations into one planning step run at wave time, because specs change right up until a wave is planned. Approved Topology A: one worker session per job, with allowed subagents for checks and for adversarial reviews, and pre-started session pools only as a fallback on hosts without subagents.

Build after `queue-slot-env`
Build after `worker-chain`

## Intent

`jig rig` already shows each roadmap scope whose entries include two or more specs that can start now as one `wave:` line, and on the owner's yes the hubnode opens the specs and starts the sessions. Add one read-only step before that yes, `jig wave plan <phase>/<scope>`, that works out how this wave should run from the specs as they are right now: what would collide, which role runs at which settings, who reviews whom, which queue slot each job's runs use, and which shared files the jobs append to. It writes nothing tracked, so a spec stays exactly as drafted until the wave is planned.

## Givens

- `[seen]` `rig_waves()` (`plugin/templates/jig/jig.py:25592`) derives waves live from the specs that can start now, one scope at most per wave. `rules-workflow.md:55` and `:184–188` describe the `wave:` line and the `waves` array in `jig rig --json`. `WAVE_PER_JOB` (`jig.py:319`) gives the pool for hosts that start sessions up front.
- `[seen]` `/jig:rig` offers each wave as one decision and on the owner's yes opens each spec as a job and starts the sessions (`plugin/skills/rig/SKILL.md:114–115`, `:172–173`; `plugin/skills/hubnode/SKILL.md:140–149`). There is no `jig wave` command and no `/jig:wave` skill today.
- `[seen]` `jig rig` never edits the roadmap and keeps its model-made judgments in `.git/jig/rig.json`, never committed (`rules-workflow.md:210`). A spec's `owns` and `shares` are worked out from its Touches when the job opens, not when the spec is written (`rules-jobs.md:92–96`).
- `[seen]` Two waiting specs whose Touches meet open as two jobs sharing those files, and `jig catch-up` (the job half of today's `jig sync`, renamed by `skills-point-only`) settles them (`rules-jobs.md:116–118`). A lockfile is committed by the job whose build needs it (`rules-jobs.md`, Keeping merges mechanical), so two jobs that both touch one lockfile collide.
- `[seen]` Role settings come from `jig roles` and `plugin/tiers.json`, which maps tiers to models; a spec's `## Roles` section may set its own tier and effort for each role. `jig reviewed --tier --effort --ran` records what a review ran at (`jig.py:4056–4060`).
- `[seen]` The session rules: one session per role per job, the worker's session keeps the build, and a session never changes model once it holds context (`rules-workflow.md:88–92`). A review is "a fresh session" (`rules-workflow.md:81–82`), run as a subagent where the host has one and as a raised session otherwise (`plugin/skills/hubnode/SKILL.md:171–173`; `plugin/skills/reviewer/SKILL.md:18`). Specs merge only by what they build (`rules-jobs.md:118`).
- `[seen]` `jig queue` will export the slot it holds as `JIG_QUEUE_SLOT` once `queue-slot-env.md` lands.
- `[seen]` The host lets a hubnode start a session only on a turn the owner began (`hubnode/SKILL.md:140–141`), which is why a wave starts its sessions on the owner's yes.

## Decisions

- `Interpreted:` **One entry point.** `jig wave plan <phase>/<scope>` is the single wave-time planning step. `jig rig` keeps its one `wave:` line and adds a pointer to the command. `/jig:rig`'s "start wave" card still carries the owner's yes. A thin `/jig:wave` skill runs the command and shows the plan. `jig flows` lists the Wave workflow as `plan → assign ⇢ Jobs → Batch`. `jig wave plan` takes `--json`, whose shape is the wave's entry in `jig rig --json` `waves` plus one additive `plan` object; the existing `scope` and `sessions` keys keep their meaning, and `specs` holds every spec the yes starts, the waiting ones last.
- `Interpreted:` **Read-only, specs pure.** The command reads the specs, the roadmap, `jobs.json` and `systems.json` as they are now and writes only `.git/jig/wave-plan.json`, untracked, as `rig.json` is. It edits no spec, splits no spec and writes no board file. Nothing in it is a decision: a plan found stale (a spec changed since) is recomputed on the next run.
- `Interpreted:` **Preflight lint**, reported per wave, never refusing:
  1. Touches globs no system in `systems.json` claims. "Touches" is the spec's own Touches section only: a roadmap scope carries no `touches` once `roadmap-entries.md` lands, and the plan reads none.
  2. A lockfile two or more of the wave's specs would both change, named with the specs, so the hubnode can give it to one job.
  3. An `after` or `Build after` between two specs whose Touches don't meet, which only serializes them.
  4. The `jig open` warnings (`rules-jobs.md:96`) for each spec, shown together so the hubnode sees them before any job opens.
  `jig open --dry-run <spec>…` prints the same findings for named specs and opens nothing.
- `Interpreted:` **Settings and reviewer pairing.** For each job the plan shows the worker's, reviewer's and checker's tier and effort exactly as `jig roles` and the spec's `## Roles` give them, with the model `plugin/tiers.json` maps each to. The plan never picks a setting for a task (`hubnode/SKILL.md:104–109`). Where `plugin/tiers.json` gains an optional `family` for each tier and names two or more families, the plan says whether the planned reviewer is in the worker's family, and `jig reviewed` warns, never refuses, when the review it records ran in the same family as the worker's recorded settings. With one family or none (a host with only one vendor's models) both are silent. `jig` cannot see a session's model, so the warning rests on the `--ran` text the hubnode records (`hubnode/SKILL.md:112–125`).
- `Interpreted:` **Slot assignment.** The plan numbers each job's runs for the wave's width, `0` to `width - 1`, so a repo's check script can read `JIG_QUEUE_SLOT` (from `queue-slot-env.md`) and so the plan can say how many jobs share the machine's slots. It assigns no directory, and `jig queue` still hands the real slots out in arrival order.
- `Interpreted:` **Shared-file plan.** For files two or more of the wave's jobs would share, the plan lists them with the order the jobs' merges should arrive in, and marks each one append-only where the spec's Touches say it only gains lines (an index, a registry, a docs page), following `rules-jobs.md`, Keeping merges mechanical. It resolves no conflict: `jig catch-up` settles them as today.
- `Interpreted:` **Topology A: one worker session per job, subagents for checks and adversarial review.**
  - The wave opens one worker session per job and, ideally, nothing else up front. Each job's worker keeps its build through every fix and sync (`rules-workflow.md:90`), and **one worker start carries a job through to its handoff**: build, quick checks, review, fixes, handoff. The hubnode keeps the gate, the merge and every owner's word, and launches no review itself on a host that has subagents.
  - **The worker starts the review.** A review is a fresh-context subagent that the job's worker launches through the host's Agent tool, so the fixed rule of a fresh session for every review is kept (`rules-workflow.md:81–82`; `hubnode/SKILL.md:171` already counts a fresh-context subagent). It receives **the review packet**: an immutable brief printed by one `jig` command (`jig checkout review <job>`, which already makes the detached checkout at the job's tip that "can't move while the worker goes on", also prints the brief), holding the review kind (review-work or review-change), the checkout's path, the diff commands, the job's spec path and `AGENTS.md`, the previous review's findings, and the `running <model> at <effort>` line for the reviewer role's settings from `jig roles`. The worker passes it verbatim and adds only its report, the checks' output and the list of changed tests with their sources (requirement-sources, `/jig:worker`, Evidence), none of its conversation and no account of its own reasoning (`reviewer/SKILL.md:45–49`). The reviewer runs `/jig:reviewer` and records its own verdict with `jig reviewed` in that checkout (`--tier`, `--effort`, `--ran`, `--blocking`), which records the commit the checkout holds and removes it, so the worker cannot record, edit or move a verdict. `jig handoff` still refuses while the newest review of HEAD has a blocking finding, and `jig gate` reads that record and refuses a job whose tip has none, adding the refusal where it is not already there. A review-change is a new fresh subagent each time, never the one that reviewed before (`hubnode/SKILL.md:146`).
  - A worker launches a check subagent to run its quick checks and tests through `jig queue`. The record of a check is made by `jig checked`, the deterministic command, never by a subagent's account of what it saw. The wave's one complete batch check stays the checker's, as the Wave workflow says (`rules-workflow.md:54–55`). **Scope questions:** the worker passes a question about the job's scope to the hubnode, which cards it to the owner; a worker or its subagent never asks the owner directly. **The first investigator is the worker's:** on a worker's third blocking review the job's first Bug runs as the worker's subagent, which writes the bug spec and builds nothing; the worker commits it, builds the fix and has one strike. The owner rules on nothing in it, unless the fix would change what the job's spec promises or needs an answer the owner's words don't give: that is a scope question. A clean review leaves the job with the same worker. A blocked one stops the job, `jig next` names the owner, and a second Bug runs only on their go, in a new session the hubnode starts, on the path a job's Bug had before (the owner rules on each finding, the investigator fixes, one strike, then a new worker). So in the subagent topology a wave counts one session per job plus the wave's checker, and no reviewer or investigator sessions. The fallback pool keeps its investigator, which takes a job's first Bug there.
  - Where the host has no subagent tool (a chat host that only starts sessions), the pre-started pool `WAVE_PER_JOB` describes is the fallback, started on the owner's yes as `hubnode/SKILL.md:140–149` says today, and the hubnode raises each fresh review session as it does today. `jig` cannot see which host it runs in, so the plan prints both counts, one worker per job with its review and check subagents, and the fallback pool, and the hubnode follows the one its host allows. `sessions` in `--json` keeps meaning the fallback pool.
- `Interpreted:` **Pattern 2 slice guidance.** When the plan shows a job with mechanical work (scaffolding, renames, boilerplate) next to core logic, `/jig:worker` says the worker, as the single worker session at the role's settings, may hand mechanical slices to cheaper-model subagents inside its own worktree. The worker integrates them, runs its checks and hands off as usual. It splits no spec, opens no extra job and never changes its own model (`rules-workflow.md:88–90`). The slices stay inside the job's `owns` and `shares`, so `jobs.json` is unchanged and specs still merge only by what they build (`rules-jobs.md:118`). The plan may suggest a slice from a spec's Touches. It decides nothing.
- `Interpreted:` **Who can record.** On a job, `jig reviewed` is refused in the job's worktree while its review checkout exists, and refused there for a commit whose verdict its reviewer recorded. The refusal names the way out for a reviewer that died: `jig checkout review <job>` again, which replaces the checkout, and a fresh reviewer. With no checkout ever made it records HEAD, as before. Rejected: refusing every record from a job's worktree, because a waived docs-only review and work with no review checkout are recorded there. A draft's read stays recorded in the draft job's worktree, at its tip, since it is recorded after the drafter's fixes.
- `Interpreted:` **What jig needs told.** `jig` can't find the plugin, so `jig wave plan`, `jig checkout review` and `jig reviewed` take the map as `--tiers <file>`, and with none the plan and the packet show tier and effort numbers. `family` in it names each tier's vendor. The packet prints the previous review's findings, so a reviewer records them with its verdict (`jig reviewed --findings`, on stdin), kept untracked in `.git/jig/findings/`. Rejected: findings the worker copies into the brief, which would let its account in.
- `Interpreted:` **The gate reads the commit the note names**, not the branch's tip, since a worker may go on building after its handoff. Rejected: the tip, which would refuse a job for work it hasn't handed off.
- `Interpreted:` **The card's label.** `/jig:rig`'s start-wave block says in plain words what the wave builds, with the scope's name only beside it or in the command. Rejected: "start wave <scope>", a bare slug.
- The owner, 2026-12-25: "so then a job needs to start and finish all in one worker or with sessions opened simultaneously at the start."
- The owner, 2026-12-25, on merges: "merge can always wait, the work is at least done."
- The owner, 2026-12-25, on workers whose job waits: "what if instead you told the job to "start" by reading it's job and then holding until it's blockers clear, rather than sitting completely idle they get a little start and maybe that's enough"
- The owner, 2026-12-25, on workers as subagents: "I often end up wanting to talk directly with a worker so I dont love this"
- `Interpreted:` **How a wave's sessions start.** On the owner's yes the hubnode starts, on that turn, one worker session for every spec in the wave, and the wave's checker. Workers stay sessions; reviewers and a job's first investigator are the worker's subagents, and start with the wave only on a host with none. A spec that can start now opens as a job and its worker gets the kickoff. A spec that waits has no job or worktree yet: its worker gets a reading brief (read the spec and the blocker's worktree, read only; send a short plan, the shared files it needs and any open question; hold), and gets its kickoff by message when the blocker merges. The yes covers no merge.
- `Interpreted:` **Which waiting specs are in a wave.** Those that wait only on others in the wave or on open jobs, listed under `reading` in `waves` and named on the `wave:` line. A wave holds at least one spec that can start now. Rejected: a wave of waiting specs alone, which would offer a started wave's waiting specs again on every run.
- The owner, 2026-12-25, on a wave whose waiting workers weren't started: "any way we can better enforce this?" To the proposal "When you send a message, jig lists any job in a started wave that has no worker, and I can't end that turn until each one is started or I've told you why not": "add it".
- `Interpreted:` **Every worker of a started wave is recorded.** `jig wave started <spec>…` records a worker as started, or with `--not "<reason>"` why it isn't, in `.git/jig/wave-workers.json`, untracked. jig can't see sessions, so the record is the hubnode's word. The logic is in `jig.py`; the prompt hook (`inbox.sh`) and a Stop hook (`wave-workers.sh`) only call it. The Stop hook refuses at most once a turn, only on a turn the owner's typed prompt began, only in the trunk checkout, and is silent with no started wave.
- `Interpreted:` **Opening one spec of a wave starts the wave**, as recording its first worker does, so its other specs need a worker or a reason. Where the owner starts only some, one command records the reason for the rest, once the chosen jobs are open. A later yes is another of them, with a reason on record, being opened or its worker started: the wave starts again and every reason left on it is cleared. Opening a waiting spec whose worker is already recorded is no new yes, and clears none. Rejected: a separate action that says a wave has started, which could be forgotten as the workers were.
- `Interpreted:` **Any session whose project folder is the trunk checkout can be refused once**, since jig can't tell the hubnode from a worker whose folder it is. So the prompt line and the refusal both open with it: only the hubnode acts, and any other session starts nothing and just ends its turn. Rejected: recording the hubnode's session id through `jig.py`, which puts something host-specific in the template.
- `Interpreted:` `jig wave plan` is advice the owner's yes does not depend on: with no plan run, the existing start flow works as it does now.

- `Interpreted:` **The owner's go is a line of the second bug spec:** `Bug-go: <date> "<their words>"`, on a line of its own beside `Bug-for:`, so jig holds the stop. `jig reviewed` and `jig next` read a bug spec after the first as none until it has one; one added to the first bug spec counts for nothing. Rejected: taking any quoted line that names the owner, which the spec's `Source:` often holds already.
- `Interpreted:` **Bugs count over the job,** not its part, so a `--partial` handoff earns no second automatic one. Every Bug after the first needs a go of its own, a third too. A bug spec the owner called for before a third strike keeps its path (the owner rules, the investigator fixes) and counts as the job's first. Rejected: a count per part, which lets a job split into parts investigate each without the owner.

## Done when

- [ ] `jig wave plan <phase>/<scope>` prints each wave's plan (preflight findings, settings per role, reviewer pairing, slot numbers, shared-file plan, and the two session counts) and writes only `.git/jig/wave-plan.json`. It refuses a scope with no wave, naming the scopes that have one (smoke).
- [ ] `jig wave plan --json` has the wave's existing `waves` entry unchanged plus a `plan` object (smoke: a consumer of `scope`, `specs` and `sessions` reads the same values as before).
- [ ] The plan reports an unclaimed Touches glob, a shared lockfile and a serializing `after` on a stock repo with one of each, and reports nothing on a clean one (smoke).
- [ ] `jig open --dry-run <spec>…` prints the same findings and opens no job, touching no board file (smoke).
- [ ] With two or more families in `plugin/tiers.json`, the plan and `jig reviewed` say when a review is in the worker's family and still record it. With fewer than two, both stay silent (smoke).
- [ ] On a prompt the owner typed in the trunk checkout, one line for each started wave names its specs with no worker recorded; that turn's end is refused once, naming them and what to run; a worker or a reason recorded for each leaves both silent (smoke).
- [ ] No line and no refusal with no started wave; no refusal on a turn an event or another session's message began, twice in one turn, after a Stop hook sent the agent back, or outside the trunk checkout (smoke).
- [ ] No spec, roadmap or board file differs after any `jig wave plan` run (smoke).
- [ ] The worker and hubnode skills say a worker passes scope questions to the hubnode, which cards them to the owner, and that a worker starts its job's first investigator and never a second; `jig wave plan` prints the subagent topology's session count as one per job plus the checker (a skill review, and a smoke on the printed count).
- [ ] At a third blocking review `jig next` gives a job's first Bug to its worker, which builds the fix with one strike; a blocked one names the owner; a second bug spec with no quoted go is refused and one with it is taken; an earlier part's Bug counts (smoke).
- [ ] `jig checkout review <job>` prints the review packet above, the packet holds nothing from a worker's conversation, a verdict recorded by a reviewer in that checkout stays on the commit it held while the worker goes on, `jig handoff` refuses on a blocking finding, and `jig gate` refuses a job whose tip has no recorded review (smoke).
- [ ] `jig rig` keeps its `wave:` line and adds the pointer; `jig flows` shows `plan → assign ⇢ Jobs → Batch`; `/jig:wave` exists and the hubnode, rig and worker skills carry the Topology A and slice guidance above (a skill review).
- [ ] `rules-workflow.md` (Workflow, `jig rig`) and `docs/commands.md` describe the command, and no ruleset it edits ends longer than it began (`rules-workflow.md` is already over `RULES_CAP`, which the trim work addresses).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `rig`, `flows`, `open` and `wave` smoke sections pass while building.

## Out of scope

- Editing, splitting or rewriting any spec at wave time, or by model tier: the owner's reason for planning at wave time is that specs stay as drafted.
- Moving the gate, the merge or any owner's word from the hubnode to a worker.
- Opening a second worker session on one job, changing a session's model, or giving a job more than one branch.
- Replacing the owner's yes on a wave, the batch check, or the hubnode's merge.
- A generated delta-review brief, a hub-side `commit-worktree` helper, and automatic resolution of conflicts between jobs: each is left out.
- Cache directory choices: `queue-slot-env.md` and each repo's own scripts.
- What another jig flavor's own wave planning does: this spec plans `jig`'s.

## Touches

- `jig`'s gate and `wave` modules, the new `jig wave plan` command as its own module (the file-length ladder in `code-and-test-holders.md`; `plugin/templates/jig/jig.py` keeps only the call into it), `cmd_open`'s `--dry-run`, `cmd_flows`, `cmd_reviewed`'s warning
- `plugin/tiers.json` (optional `family`)
- `plugin/hooks/hooks.json`, `plugin/scripts/inbox.sh`, `plugin/scripts/wave-workers.sh` (new), `docs/hooks.md`
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-jobs.md`
- `plugin/skills/wave/SKILL.md` (new), `plugin/skills/hubnode/SKILL.md` (A wave, Assigning a step), `plugin/skills/rig/SKILL.md` (Start a wave), `plugin/skills/worker/SKILL.md`, `plugin/skills/reviewer/SKILL.md` (the packet and the reviewer's own record), and `cmd_checkout` in `jig` for the printed packet
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`rig`, `flows`, `open`, `wave` new)
- Shared with other specs in the tree: `jig.py` and `tests/smoke.sh` with every job that changes commands, and `plugin/skills/hubnode/SKILL.md` with `grant` and `coordinator`, whose `--wave` bound reads `jig rig --json`'s `waves`.

## Alternatives considered

- `Interpreted:` **Split each spec at wave time into smaller sub-jobs.** Rejected: `jig item split` edits specs and the roadmap on the owner's yes, and a slice by model tier is not a thing the spec builds, so each slice would pay its own handoff, review, gate and merge.
- `Interpreted:` **Put the planning inside `jig rig`.** Rejected: rig is the picture of the whole repo, and the plan is per wave and heavier; the one-line `wave:` pointer keeps rig short.
- `Interpreted:` **A second worker session on a cheaper model for part of a job.** Rejected: it breaks one session per role per job and the rule against changing a session's model (`rules-workflow.md:88–92`); a worker's own subagents reach the same saving with no board change.
- `Interpreted:` **Plan at authoring time, in the spec.** Rejected: Touches, `after` and the sessions available all change until the wave is planned, so a plan written into a spec goes stale.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
