# Jobs

A [job](glossary.md#job) is how several sessions change one repo at the same time without
stepping on each other. Each job gets its own branch, its own worktree and its own files, its
[owns and shares](glossary.md#owns-and-shares), listed on the [board](glossary.md#board). Git
hooks refuse any commit that strays outside them. Finished work goes through a
[handoff](glossary.md#handoff) and a [gate](glossary.md#gate) before it merges. It's a small
version of what teams already do with topic branches, CODEOWNERS and a merge queue, checked at
every commit.

## Opening

A job that builds doesn't open while its spec waits. `python3 .jig/jig.py open` refuses it until everything the
spec's own `after:` names, and its scope's and its phase's `after`, is done, and lists each one. To
start early, take the wait off on trunk.

A scope's job has no worktree on the hubnode's machine. Its owns and shares come from the
Touches of the specs the scope holds. Each entry it builds is one handoff of the job, and the
gate fetches its branch and refuses while an entry has no handoff note. The merge turns each
staged entry into the spec the branch wrote for it.

A spec from files, a merge of specs and a feedback group's investigation build nothing, so each runs as a
draft job: `python3 .jig/jig.py open <name> --draft`. Its session commits the spec on the job's
branch. The hubnode starts a reviewer in a fresh context to read the draft against its sources and the decisions in force, `jig reviewed` records that read,
and `jig merge` lands it with no handoff note, gate or check.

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

The hook decides R1 to R4 from the board on trunk. It runs [trunk's copy](hooks.md#git-hooks) of `jig.py`, so an old checkout still gets today's rules. `python3 .jig/jig.py rules` runs the
same check by hand.

## Reserved numbers

Some numbers are scarce across the whole repo: migration steps, schema versions, anything a
runner stores and compares. Two branches that both take migration 17 corrupt the first
database that runs both. So numbers come from the board. `python3 .jig/jig.py open --reserve`
hands one out when a job opens, and `python3 .jig/jig.py reserve` hands out another. `next_number` picks the next free one, unless `--reserve <counter>=<n>` names a number an adopted branch already holds. The hook
refuses a number the branch doesn't hold.

Jobs merge as they are ready, not in number order. A database already past a number never runs a
step that lands below it, so the hook also refuses a number lower than trunk's highest. The merge
that passes another job's number says so. That job takes a new number and renumbers its step in
its own branch. The gap left behind is harmless: a runner compares numbers and doesn't count them.

## Merge

`python3 .jig/jig.py merge <job>` happens only on the owner's word, or a live
[grant](grants.md)'s holder's with `--grant <id>`, which names the grant in the merge
commit, and only for a gated job.
In one commit it merges the branch and deletes the job's entry. It also numbers any new
decisions and removes the finished spec, naming its id on the handoff note (`Id:`). It then prints "Sync the clean jobs", and the hubnode
runs `python3 .jig/jig.py sync` in each clean job's worktree. After the commit it removes the job's worktree and branch, if the worktree is clean.

The merges since trunk's last complete check are a [batch](glossary.md#batch): [one check](reviews.md#trunks-check)
covers them all. A batch that fails is traced to the merge that broke it.

## Bugs

A bug is investigated before anyone writes a fix. The investigator asks why, up to three times. It
tags every fact it relies on as `[seen]` or `[assumed]`, and looks one layer up for a sibling
path that doesn't have the problem. Then it says plainly whether the fix corrects the cause or
patches the symptom. It ends with a spec for what it found.

The investigator runs when a workflow calls it, or when the owner types `/jig:investigator`. A session
never starts one on its own hunch that something is broken.

## Commands

- `python3 .jig/jig.py open <name> --spec <path> --owns <files>` opens a job. It refuses while anything the spec waits on, by its own `after:`, its scope's or its phase's, isn't done, and names each. With `--draft` it opens a draft job, which waits on nothing, for a spec from files, a merge of specs or a feedback group's investigation: it lands, once its read is recorded, with no handoff note, gate or check. With `--allow-frozen "<system>: <owner's words>"` the job may change a system the map marks `frozen`. `open --dry-run <spec>…` opens nothing and prints what would collide if each spec opened now, as `wave plan` does, and what each still waits on.
- `python3 .jig/jig.py share <job> <path>` adds a path to an open job's shares. On the job that owns the path, it moves it from that job's `owns` to its `shares`, so a second job may share it.
- `python3 .jig/jig.py reserve <job> <counter>` gives an open job another scarce number.
- `python3 .jig/jig.py mark <job> <state>` sets a job's state and commits `jobs.json` alone on trunk, as `board: <job> <state>`, with any board edit still uncommitted there, such as a `jig share`'s; other staged files stay out. A job already in that state commits nothing. Off trunk's branch it refuses.
- `python3 .jig/jig.py merge <job>` merges a gated job, or a draft job whose read is recorded, on the owner's word or a live grant's.
