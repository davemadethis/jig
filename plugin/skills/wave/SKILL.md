---
name: wave
description: Plan a wave before it starts - run jig wave plan for one roadmap scope, read its findings against the specs, and show the owner what would collide, who runs at which settings, the shared files in merge order and the sessions it takes, with a recommendation. Use before offering or starting a wave, or on "plan the wave" or "how should this scope run". Never opens a job or starts a session.
---

`jig` below is `python3 .jig/jig.py`. You are the hubnode, in the trunk checkout. The command
computes the plan; you judge what each finding means for this wave.

1. **Run it:** `jig wave plan <phase>/<scope> --tiers ${CLAUDE_PLUGIN_ROOT}/tiers.json`. With no
   scope named, take it from `jig rig`'s `wave:` lines. A refusal names the scopes that have a wave.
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
4. **Show it**, short: what the wave builds in plain words, what you'd settle before it starts,
   the merge order of the shared files, the sessions this host needs (with subagents or without),
   and which workers start by reading. Then say whether you'd start it as it stands.

The plan changes no spec, setting or board entry, and neither do you: a spec's or the map's change
is proposed and waits for the owner. Run it again once a spec changes. The wave starts on the
owner's yes (`/jig:rig`, Start a wave), which doesn't depend on a plan having run.
