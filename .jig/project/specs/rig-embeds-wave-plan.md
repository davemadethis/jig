---
id: 01MANGK1F820JP1VC8GZRQ8S78
target: jig
kind: spec
change: new
destination: .jig/project/specs/rig-embeds-wave-plan.md
source: the owner / 2026-12-21
after: wave-plan.md
---
# rig-embeds-wave-plan: `/jig:rig` plans its top wave with `jig wave plan` and draws one launch card, while `/jig:wave` stays the direct path to the same card

Source:
- The owner, 2026-12-24: "the worker starts its reviewer as a subagent".
- The owner, 2026-12-21: approved wiring `/<flavor>:rig` to embed the wave plan, and keeping `/<flavor>:wave` as the fast path that skips triage: one engine, two entry points.
- The owner, 2026-12-16, in the v0.22.0 retro: "waves: stage the partial-wave wording" (staged as `rig-partial-wave-pool.md`, id `01MA26XHW56B1S5B5V9QBGZNBV`). This spec rewrites the same block of `plugin/skills/rig/SKILL.md`, so it carries that sentence and the skill is written once.

Build after `wave-plan`

## Intent

`wave-plan.md` adds `jig wave plan <phase>/<scope>` and a `/jig:wave` skill. `/jig:rig` still offers a wave as a bare "start wave" card that names its specs and sessions. Make `/jig:rig` run the plan itself for the first wave that can run and draw it as the card, so the owner launches a planned wave from the same turn that shows the rest of the board. `/jig:wave` remains the direct way to the same card for an owner who already knows what they want to start and does not want the board's triage first. Both use the one plan and the one untracked plan file, and neither adds a command.

## Givens

- `[seen]` `/jig:rig`'s decisions are one `/jig:decide` batch, and block 4 is one block per wave in `jig rig --json`'s `waves`: "start wave <scope>", naming its specs and its sessions as the `wave:` line does, "start only some of them", and Hold (`plugin/skills/rig/SKILL.md:104–117`). "Start a wave" opens each spec as a job and starts the sessions `sessions` names (`:172–174`).
- `[seen]` `/jig:rig auto` is "the owner's own word", so a wave's sessions start on it, and it proposes, never takes, what needs an answer: an open question, a cycle, a roadmap step (`rig/SKILL.md:188–196`).
- `[seen]` Rig's other sections are the count line, can start now, waiting on, waiting on you, running and finished (`rig/SKILL.md:66–102`). Its judgments are kept in `.git/jig/rig.json`, never committed (`rules-workflow.md:210`).
- `[seen]` `rig_waves()` (`plugin/templates/jig/jig.py:25592`) builds the `waves` list in rig's own order, and `jig rig --json` carries it with `scope`, `specs` and `sessions` (`rules-workflow.md:184–188`). `grant`'s `--wave` bound reads that list.
- `[seen]` `wave-plan.md` (queued) specifies `jig wave plan <phase>/<scope>`: read-only, writing only an untracked `.git/jig/wave-plan.json`, adding one `plan` object to the wave's entry in its own `--json` and leaving `jig rig --json`'s `waves` entry as it is, with preflight findings, settings, reviewer pairing, slot numbers, the shared-file plan, the one-worker-per-job topology with review and check subagents, the fallback session pool, and worker-delegated slice guidance. It also adds the `/jig:wave` skill and a `wave:` pointer in `jig rig`.
- `[seen]` Skills point to one another instead of repeating text: `/jig:rig` loads `/jig:decide` and draws as it says (`rig/SKILL.md:106`).
- `[seen]` `rules-workflow.md` is already over `RULES_CAP`; a change to it ends no longer than it began.

## Decisions

- `Interpreted:` **One engine, two entry points.** `jig wave plan` is the only place a wave is planned. `/jig:rig` and `/jig:wave` both run it, show its output as one card, and share `.git/jig/wave-plan.json`. Neither skill computes a plan of its own, and neither changes `jig rig`, `jig rig --json`, `sessions` or the `waves` entries `grant` reads.
- `Interpreted:` **What `/jig:rig` does.** In its decisions step, before drawing block 4, it takes the first entry of `waves` (the order rig itself gives, so what is ready soonest) and runs `jig wave plan <that scope>`. Block 4's "start wave" block for that wave becomes the **Next Wave card**: What names the scope and its specs; Why carries the plan's findings (an unclaimed Touches glob, a shared lockfile, a spec serialized by an `after` it doesn't need, a same-family review where `plugin/tiers.json` names two or more families); How carries the plan in a few lines: one worker session per job with review and check subagents where the host has them, the fallback session count where it does not, the slice suggestion, the queue slots, and the shared files with their merge order. Its options stay "start wave <scope>" (recommended where there is no reason to hold it back), "start only some of them" and Hold. Every other wave in `waves` keeps its plain block and a one-line pointer to `/jig:wave <scope>` for its plan.
- `Interpreted:` **Planning is advice, the owner's yes is the start.** "Start wave" on the card is the same yes the plain block carries today and runs the same "Start a wave" step (`rig/SKILL.md:172–174`), following the plan's topology: one worker session per job, each given its brief at once, and each worker then starts its own check and review subagents as its steps come (`wave-plan.md`), so the hubnode launches no review on a host that has subagents; on a host without them, the fallback pool starts as today. A plan found stale since it was drawn (a spec changed) is recomputed and shown again before acting, as `/jig:decide` already requires of any stale card.
- `Interpreted:` **`/jig:rig auto`.** It runs the plan for each wave it would start and follows it. If the plan reports preflight findings, auto does not start that wave: it proposes it as a block, like a cycle or an open question, and says what the findings were. A wave with none starts as before.
- `Interpreted:` **`/jig:wave` is the fast path.** Run alone, it plans the first wave in `waves`, or the scope it is given, and draws the same card. It does not group staged files, start `/jig:fix`, close finished specs, draw rig's other sections or ask rig's other blocks. It says in one line that triage was skipped and that `/jig:rig` shows what waits on the owner. On "start wave" it runs the same "Start a wave" step.
- `Interpreted:` **The card is written once.** The Next Wave card's text and the "Start a wave" step live in `plugin/skills/wave/SKILL.md`, and `/jig:rig`'s block 4 and its Start a wave bullet point there (`Load /jig:wave and draw its card`), as it already loads `/jig:decide`. So the two entry points cannot drift, and `rig/SKILL.md` ends no longer than it began.
- `Interpreted:` **A partial wave.** When the owner starts only some of a wave's specs, each spec started that way gets **one worker session, which starts its own check and review subagents** (the same topology as a whole wave, `wave-plan.md`), asked as its own job (block 5). When the host has no subagents it falls back to the pooled sessions the plan prints. This one sentence is written once, in `plugin/skills/wave/SKILL.md`, where the card's "start only some of them" option is described; `rig/SKILL.md` points to it and restates nothing.
- `Interpreted:` **No new command, key or record.** The change is in two skill files and, if one sentence needs saying, one line of `rules-workflow.md` that ends no longer than it began.

## Done when

- [ ] `/jig:rig`, with a wave in `waves`, runs `jig wave plan` on the first wave and draws block 4 for it as the Next Wave card described above, leaving the other waves' blocks plain with their pointer (a skill review, plus a smoke that a repo with two waves lists both and plans only the first).
- [ ] `jig rig --json` is byte-for-byte the same with or without a `jig wave plan` run in between, `waves` and `sessions` included, and `.git/jig/rig.json` is unchanged by a plan run (smoke).
- [ ] "Start only some of them" is described once, in `plugin/skills/wave/SKILL.md`, saying each spec started that way is asked as its own job with its sessions started at its steps; `rig/SKILL.md` points there (a skill review).
- [ ] The card's "start wave" does exactly what the existing "Start a wave" step does and nothing else; a stale plan is recomputed and shown again before the start (a skill review).
- [ ] `/jig:rig auto` starts a wave with no preflight findings, and proposes, without starting, one that has some, naming them (a skill review).
- [ ] `/jig:wave` plans the first wave or the scope it is given, draws the same card and starts it on a yes, skipping rig's triage and saying so in one line (a skill review).
- [ ] The card and the start step are written only in `plugin/skills/wave/SKILL.md`; `rig/SKILL.md` and its auto section point to it and end no longer than they began, and `rules-workflow.md`, if touched, ends no longer than it began.
- [ ] `marketing/FEATURES.md` has a row for it, before the change.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `rig` and `wave` smoke sections pass while building.

## Out of scope

- Planning any wave but the first inside `/jig:rig`: the rest keep their plain block and the `/jig:wave` pointer.
- Any change to `jig rig`, `jig rig --json`, `jig wave plan`'s plan or the `wave:` line: `wave-plan.md` owns them.
- Starting a wave without the owner's yes, other than `/jig:rig auto`, which is the owner's own word.
- Resolving the findings a plan reports: the hubnode and owner do, or the wave starts without those specs.
- What another jig flavor's rig or wave skills do: this spec is `jig`'s.

## Touches

- `plugin/skills/rig/SKILL.md` (§ 3 block 4, Start a wave, `/jig:rig auto`)
- `plugin/skills/wave/SKILL.md` (the card and the start step; created by `wave-plan.md`)
- `plugin/templates/jig/process/rules/rules-workflow.md` (at most one sentence, net lines not above zero)
- `marketing/FEATURES.md`
- `tests/smoke.sh` (`rig`, `wave`)
- Shared with `wave-plan.md`: `plugin/skills/wave/SKILL.md` and `plugin/skills/rig/SKILL.md`; this builds after it.

## Alternatives considered

- `Interpreted:` **Have `jig rig` itself run the plan and print it in `--json`.** Rejected: `grant` and other readers consume the `waves` entries as they are, and a heavier `rig` would run on every call. The skill runs the plan once, when the owner asks for the board.
- `Interpreted:` **Plan every wave in `/jig:rig`.** Rejected: only the first can start at once and the rest would crowd the card; each keeps a pointer to its plan.
- `Interpreted:` **Write the card in both skills.** Rejected: two copies drift. One card in `/jig:wave`, loaded by `/jig:rig`.
- `Interpreted:` **Drop `/jig:wave`.** Rejected: the owner approved a direct path for starting a wave without the board's triage.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
