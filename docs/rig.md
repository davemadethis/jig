# Rig

`/jig:rig` is the hubnode's front door. It shows one picture: what can start now, what waits on
what, what waits on you (the notes sessions left you among it), and the [roadmap](glossary.md#roadmap)'s next step. Then it asks you one batch of decisions
and acts on your answers. `/jig:rig auto` writes the specs and starts the jobs it can without
asking, and leaves your questions open for later. In a [family](glossary.md#family) it also prints the
[family's line](family.md#setup).

## Waves

A roadmap scope with two or more specs that can start on one yes is a wave: at least one can start
now, and the rest wait only on others in the wave or on open jobs. The rig prints one `wave:` line
for it and offers it as one decision. The first wave comes as a launch card that carries its plan:
what would collide, the sessions it takes, and the shared files in merge order. `/jig:wave` goes
straight to that card, for the first wave or the scope you name, without the rest of the rig.
`/jig:rig auto` starts a wave only when its plan finds nothing. On your yes the
hubnode starts one worker for every spec on that turn, so no later step waits on you to start one. A
spec that can start now opens as a job. A spec that waits has its worker read the spec and the code
it waits for, send a short plan, and hold; when that job merges, the hubnode opens the spec's job
and the same worker goes on. Where the repo has a `check.sh`, the wave's checker starts too. Each worker starts its
own reviewers and its job's first investigator; where the host has no subagents, the wave starts
those as well: two reviewers for each job, two spare, and one investigator. The hubnode records each worker it starts, and jig reminds it, on your prompts, of any it
missed. A wave is one scope at most, and your yes on it covers no merge.

## A wave's plan

A plan is worked out from the specs as they are when it is asked for, so it is never older than they
are. It names what would collide before any job opens, while moving a file from one spec to another
still costs nothing. jig records which specs have a worker because it can't see sessions: a spec whose
worker nobody started would otherwise wait unseen.

## Commands

- `python3 .jig/jig.py rig` prints the repo's picture. Each `wave:` line is a roadmap scope's specs that can start on one yes, with the sessions starting them as one wave would start and the specs whose workers would start by reading; `/jig:rig` offers it as one decision, the first one with its plan, and `/jig:wave` goes straight to that card. Under Running it names each spec in flight that no open job builds: its newest handoff note is partial.
- `python3 .jig/jig.py wave plan <phase>/<scope>` works out how that wave should run, from its specs as they are now. It lists what would collide: a path no [system](glossary.md#system) claims, a lockfile two specs change, a wait between specs whose Touches don't meet, a file an open job owns or changed. Then it shows each job's queue slot number and its worker's, reviewer's and checker's settings, the files the jobs share in merge order (append-only where every spec's Touches line for it says `append`, `only gains` or `only adds`, or the config's `append_files` lists it), and how many sessions it takes. It writes only `.git/jig/wave-plan.json`, untracked, and decides nothing.
- `python3 .jig/jig.py wave started <spec>…` records that each spec's worker is started, and with `--not "<reason>"` why it isn't. A wave starts when its first job opens or its first worker is recorded. Opening or starting a spec that had a reason clears the wave's other reasons too. With no spec it prints those still missing, which the [plugin's hooks](hooks.md#plugin-hooks) show the hubnode. The record is `.git/jig/wave-workers.json`, untracked.
