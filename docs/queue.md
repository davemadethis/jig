# Queue

The queue keeps test runs from fighting for the machine's cores. It belongs to the machine, not to a
repo: every run on it, from any repo or worktree, stands in one line. A few runs go at once, and the
cores go to the earliest, so the first result comes soon and nothing sits idle.

## Runs

`python3 .jig/jig.py queue -- <command>` runs a test or check in one of the machine's slots, and waits
for one when all are taken. The command finds the slot its run holds in `JIG_QUEUE_SLOT`, for a build
cache per slot. With no command, `jig queue` prints the settings and every run, running or waiting.
Each run's file sits in the queue's own folder under `~/.local/state/jig/`, held by a
[lock](base.md#locks), so a killed run gives its slot back.

## Tokens

A token is one core. Inside a run, `queue --token -- <command>` holds one of the machine's tokens while
one section runs. Every run is sure of a minimum, and what is left goes to the earliest run that can
use it.

## Settings

`~/.config/jig/queue.json` holds two, both optional:

| Key | What it sets |
|---|---|
| `width` | how many runs go at once: 3 when unset |
| `reserve` | how many cores the queue leaves alone: none when unset |

The tokens are the cores less the reserve, and each run's minimum is the tokens divided by the width.
