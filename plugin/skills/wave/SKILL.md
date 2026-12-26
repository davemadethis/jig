---
name: wave
description: Plan a wave and start it on the owner's yes - run jig wave plan for the first wave or the roadmap scope named, read its findings against the specs, and put one launch card to the owner - what would collide, the shared files in merge order and the sessions it takes, with a recommendation. The direct path to a wave, without /jig:rig's triage. Use before offering or starting a wave, or on "plan the wave" or "how should this scope run".
---

`jig` below is `python3 .jig/jig.py`. You are the hubnode, in the trunk checkout. The command
computes the plan; you judge what each finding means for this wave. `/jig:rig` loads this skill for
the card and the start.

## Plan

1. **Run it:** `jig wave plan <phase>/<scope> --tiers ${CLAUDE_PLUGIN_ROOT}/tiers.json`. With no
   scope named, take the first of `waves` in `jig rig --json`; with none there, say so and stop. A
   refusal names the scopes that have a wave.
2. **Weigh each finding**, with the specs it names open. It is a warning, never a refusal:
   - A path no system claims: a file the spec makes, or a system the map lacks? A map gap is a
     change to propose; a new file is nothing.
   - A lockfile two specs change: name the one job that commits it, and tell the others' workers.
   - A wait between specs whose Touches don't meet: does the later one need what the earlier one
     builds? If so the wait stands. If not, propose dropping it, so both start at once.
   - A file an open job owns: `jig share` as printed, or that spec starts after the job.
   - A frozen system: only the owner's waiver opens it. Ask for it before the job opens.
3. **Look for a slice.** A job with mechanical work (scaffolding, renames, boilerplate) beside its
   core logic is one its worker may hand in part to cheaper subagents (`/jig:worker`, Slices). Name
   it as a suggestion in that worker's kickoff.

The plan changes no spec, setting or board entry, and neither do you: a spec's or the map's change
is proposed and waits for the owner.

## The card

One block, drawn as `/jig:decide` says. Its label says in plain words what the wave builds, read
from its specs ("Start three jobs: search, export and the settings page"), the scope's name beside
it at most.

- **What:** the scope and its specs, and those whose workers start by reading.
- **Why:** each finding and what you'd settle before the start, and a review in its worker's model
  family where the plan says so; or that nothing would collide.
- **How:** one worker session per job, each starting its own reviews and checks, and the sessions
  that makes; on a host without subagents, the pool the plan prints. Then the queue slots, the
  shared files in merge order, and the slice.
- **Options:** start it (recommended where nothing is a reason to hold one back), start only some
  of them, and Hold.

Called by the owner on its own, this skill draws that block as its whole card and says in one line
that triage was skipped and `/jig:rig` shows what waits on the owner. It does none of rig's other
steps and asks none of its other blocks. Planning unasked, you draw no card: put the same content as
one question in your turn (`/jig:decide`, Once asked).

## Start a wave

On the turn of the owner's yes, or a live grant's holder's, and before the reply's other answers,
which may change the wave: read `.git/jig/wave-plan.json`, which holds the last plan drawn, then run
the plan again. If it or one of the wave's specs changed since the card, show the card again and
wait for a new yes. A yes to a wave shown without its plan starts it too: plan it first, and say
what the plan found.

Then, as `/jig:hubnode` says (Assigning a step, A wave): open a job for each of its specs that can
start now, and start one worker for every spec in it, those in `reading` with the reading brief,
then its other sessions.

**Under `/jig:rig auto`**, which is the owner's own word, plan each wave right before starting it.
With no findings it starts. With any, none of its specs starts, and you propose the wave as a block
that names the findings.

**Only some of them** is no wave: ask each of its specs that can start now as a job of its own. Each
one the owner picks gets one worker session, and its reviews and checks start at their steps as that
worker's own subagents, or, on a host without them, from the pool the plan prints. Once those are
open, the rest get their reason (`jig wave started <spec>… --not "the owner started only some"`).
