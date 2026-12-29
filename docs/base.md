# Base

The part of jig every other part stands on: where jig's own files live in a repo, how it calls git,
and how it reads and writes a file. It knows nothing of jobs, pages or roadmaps, so everything else
may use it and it uses nothing else.

## jig's own files

Everything jig makes lives in a hidden `.jig/` folder, so nobody mistakes it for your project.

Inside `.jig/`, the checker `jig.py` sits at the root and everything else is sorted three ways.
`product/` holds what the product is and why: the decision records and the ideas. `project/` holds
what gets built and when, plus the talk that decides it: the roadmap, the jobs, the specs,
staging and the inbox. `process/` holds how the work gets done and the records it leaves: the
config, the rulebook, the templates, the scripts, the handoff notes, the retros, the workarounds and the deferred findings.

What belongs to one clone sits in `.git/jig/`, where git never tracks it: the worktrees, the hooks'
opt-in marker, a wave's plan. `worktrees_dir` names the worktrees' folder for the commands that make one; `jig update` works the path out itself when it looks for leftovers. What belongs to the machine sits outside every repo, in `~/.config/jig/`: the
[list of repos](registry.md), the [queue](queue.md)'s settings, and the owner's
[identity](privacy.md#identity) with the key tokens are made from.

## Text files

jig reads and writes text as UTF-8. A file it edits keeps its own line endings: one written with
CRLF stays CRLF, a new one gets LF on every OS, and in a file that mixes them each line jig didn't
change keeps its own.

## Git

jig calls git as a command and reads what it prints. A hook runs with git's own variables set for the
repo it runs in, so a call into another checkout drops them first; otherwise it would answer for the
wrong repo.

## Locks

A lock is the operating system's lock on an open file. It ends with the program that holds it, so a
run that is killed leaves nothing to clean up. The file says who holds it, for whoever waits.
