# Jobs

A [job](glossary.md#job) is how several sessions change one repo at the same time without
stepping on each other. Each job gets its own branch, its own worktree and its own files, its
[owns and shares](glossary.md#owns-and-shares), listed on the [board](glossary.md#board). Git
hooks refuse any commit that strays outside them. Finished work goes through a
[handoff](glossary.md#handoff) and a [gate](glossary.md#gate) before it merges. It's a small
version of what teams already do with topic branches, CODEOWNERS and a merge queue, checked at
every commit.

## The board

The board is two files on [trunk](glossary.md#trunk). `.jig/process/config.json`
holds the settings that rarely change. `.jig/project/jobs.json` holds the open jobs, and nothing else.
Only the [hubnode](glossary.md#hubnode) edits either one, on trunk, and `.jig/product/systems.json`,
the map of the repo's [systems](glossary.md#system), the same way.

Each job on the board has:

| Key | What it holds |
|---|---|
| `spec` | the job's [spec](glossary.md#spec), a path or one line |
| `state` | claimed, building, ready, gated, or parked |
| `after` | jobs that have to merge before this one |
| `owns` | files only this job may change while it's open |
| `shares` | files it may change alongside other jobs |
| `reserved` | scarce numbers it holds, like migration steps |
| `allow_frozen` | the frozen systems it may change, each with your words for it |

A scope's job has no worktree on the hubnode's machine. Its owns and shares come from the
Touches of the specs the scope holds. Each entry it builds is one handoff of the job, and the
gate fetches its branch and refuses while an entry has no handoff note. The merge turns each
staged entry into the spec the branch wrote for it.

A job that builds doesn't open while its spec waits. `python3 .jig/jig.py open` refuses it until everything the
spec's own `after:` names, and its scope's and its phase's `after`, is done, and lists each one. To
start early, take the wait off on trunk.

Merging a job deletes its entry in the merge commit. So `git log .jig/project/jobs.json` is the board's
whole history.

## Owns and shares

Owns and shares are the job's two file lists. Keep owns narrow.
Before a job opens, `python3 .jig/jig.py open` checks every open branch. It refuses to give this
job a file that another branch has already touched. Those files go in shares from the start.

A file that's new to the repo belongs to whoever makes it. A few paths are common to every job,
listed in `common` in the config. Any job may add [decision records](glossary.md#record), ideas and changelog lines.

`python3 .jig/jig.py share <job> <path>` adds a path to an open job's shares later. It refuses
one that another open job owns, naming the command that frees it. On the job that owns a plain
path, `share` moves it from that job's owns to its shares, so a second job may share it; a glob
moves only whole.

## Worktrees

Every job is built in its own worktree, at `.git/jig/worktrees/<branch>`. The trunk checkout
stays on trunk. A [subnode](glossary.md#subnode) works only in its job's worktree and never
touches trunk; in a coordinator repo, a family's coordinator works in the
trunk checkout, in its family's folder only, and its members' subnodes read there and write nothing. When a new worktree is made, a hook runs `.jig/process/scripts/setup.sh` there, so
every job starts with its dependencies installed.

Every other worktree a step needs is made by a jig command and removed by the command that
records the step, so no step ends with its worktree left behind. A review reads a commit in
`.git/jig/worktrees/review-<job>`, made by `python3 .jig/jig.py checkout review <job>` and
removed by `jig reviewed` there. A check of trunk runs in `check-<name>`, made by `jig checkout check`
and removed by `jig checked` there. A private repo's publish runs in `publisher-<tag>`, made by
`jig checkout publish <tag>` and removed when `jig export --check` passes. The gate's checkout works
the same way. Each removal first checks that nothing in the checkout is anyone's work: a branch,
a merge in progress, a tracked change or an untracked file that isn't ignored stops it, named.
`python3 .jig/jig.py status` lists any other folder there, and whose it is.

A spec from files, a merge of specs and a feedback group's investigation build nothing, so each runs as a
draft job: `python3 .jig/jig.py open <name> --draft`. Its session commits the spec on the job's
branch. The hubnode starts a reviewer in a fresh context to read the draft against its sources and the decisions in force, `jig reviewed` records that read,
and `jig merge` lands it with no handoff note, gate or check.

## Rules from trunk

The git hooks check nine rules before every commit:

- **R1.** The trunk checkout stays on trunk.
- **R2.** A job is built in its own worktree. While jobs are open, a branch that's on no job is refused.
- **R3.** A job changes only its owns, its shares, the common paths, or new files.
- **R4.** Another open job's owned file is refused, even if this job lists it too.
- **R5.** The board and the [roadmap](glossary.md#roadmap) change on trunk only.
- **R6.** A scarce number belongs to the one job that reserved it, and is refused once trunk has a higher one.
- **R7.** A new [workaround](glossary.md#workaround)'s `WORKAROUND:` comment needs its workaround record in the same commit, and the record goes when the comment does.
- **R8.** A job is gated only after the jobs in its `after` have merged.
- **R9.** The code of a [system](glossary.md#system) the map marks `frozen` changes only in a job that has your waiver for it on trunk: an `Allow-Frozen: <system>` line in its spec, or your words in `jig open --allow-frozen`. With no job open, unfreeze the system first. A file in `derived_files` is the exception: a merge into trunk may rewrite it.

The hooks run trunk's copy of `jig.py`, not the branch's. A branch can't weaken the rules it's
judged by, and an old checkout still gets today's rules. `python3 .jig/jig.py rules` runs the
same check by hand.

## Reserved numbers

Some numbers are scarce across the whole repo: migration steps, schema versions, anything a
runner stores and compares. Two branches that both take migration 17 corrupt the first
database that runs both. So numbers come from the board. `python3 .jig/jig.py open --reserve`
hands one out when a job opens, and `python3 .jig/jig.py reserve` hands out another. The hook
refuses a number the branch doesn't hold.

Jobs merge as they are ready, not in number order. A database already past a number never runs a
step that lands below it, so the hook also refuses a number lower than trunk's highest. The merge
that passes another job's number says so. That job takes a new number and renumbers its step in
its own branch. The gap left behind is harmless: a runner compares numbers and doesn't count them.

## Handoff

A handoff is a mergeable chunk, not the whole job. The worker's session
runs its checks. Then it starts a reviewer in a fresh context, a subagent that sees only the diff, the spec and the
rules. It never sees the conversation that wrote the code: `python3 .jig/jig.py checkout review <job>`
prints a review packet from jig's own records, and the worker passes it on with only its checks' output and its list of changed tests under it. The
reviewer reads in its own checkout, so the worker can keep going, and records its verdict there with
`python3 .jig/jig.py reviewed`: the findings and how many of them block. That removes the
checkout. The worker can't record that review, or change it.

`python3 .jig/jig.py handoff` then writes a note naming that exact commit. It refuses while the
newest review still has blocking findings. The worker's session fills in every heading of the note,
including which docs pages its change touched, and commits it with the work. A fix after a blocking review gets a review of only
what changed. A worker's third blocking review stops the loop and starts the bug
[workflow](glossary.md#workflow) instead. The worker starts an investigator in a fresh context, which finds the cause and writes a spec,
and the worker builds that fix. It asks you only when the fix would change what the job's spec
promises, or needs an answer your words don't give. If the review blocks that fix too, the job
stops and waits for you: `python3 .jig/jig.py next` names you, not a role. A second investigation
runs only on your go, quoted in its spec. It is a new session: you rule on what it found, and it
makes one fix itself. If that is blocked, a new worker takes the job from the investigator's brief,
with three tries of its own, and then the job waits for you again.

## Gate

The hubnode runs `python3 .jig/jig.py gate <job>`. A gate refuses a job
whose `after` jobs haven't merged, or one with no handoff note. Then it sets up a scratch
checkout of the noted commit, with trunk merged in. It prints the complete check to run
there, but it never runs it. A session in the checker [role](glossary.md#role) runs it
there and records the pass with `python3 .jig/jig.py checked`.

Then the hubnode runs `python3 .jig/jig.py mark <job> gated`, which removes the scratch
checkout, and commits `.jig/project/jobs.json` on trunk. The mark refuses until the check is recorded.

## Merge

`python3 .jig/jig.py merge <job>` happens only on the owner's word, or a live
[grant](workflows.md#grants)'s holder's with `--grant <id>`, which names the grant in the merge
commit, and only for a gated job.
In one commit it merges the branch and deletes the job's entry. It also numbers any new
decisions and removes the finished spec, naming its id on the handoff note (`Id:`). It then prints "Sync the clean jobs", and the hubnode
runs `python3 .jig/jig.py sync` in each clean job's worktree. After the commit it removes the job's worktree and branch, if the worktree is clean.

Two or more gated jobs can merge as a [batch](glossary.md#batch), with one complete check on
trunk afterward. A batch that fails is traced to the merge that broke it.

## Sync

`python3 .jig/jig.py sync` brings trunk into a job. In the append files (`append_files` in the
config, plus the changelog), lines both sides only added resolve themselves. A clean sync
needs no new review, and nor does a commit that only re-stamps `.jig/product/cites.json` rows;
a sync settled that way counts only when its cites file matches both sides apart from stamps. Anything else stops with
the files named. A sync resolved by hand gets a review of what changed before the next handoff.

## Bugs

A bug is investigated before anyone writes a fix. The investigator asks why, up to three times. It
tags every fact it relies on as `[seen]` or `[assumed]`, and looks one layer up for a sibling
path that doesn't have the problem. Then it says plainly whether the fix corrects the cause or
patches the symptom. It ends with a spec for what it found.

The investigator runs when a workflow calls it, or when the owner types `/jig:investigator`. A session
never starts one on its own hunch that something is broken.

## Workarounds

A patch is allowed. Each one is a workaround: a `WORKAROUND:`
comment in the code, and a record in `.jig/process/workarounds/`. The hook refuses the commit if
the row is missing, so nothing gets patched quietly.
