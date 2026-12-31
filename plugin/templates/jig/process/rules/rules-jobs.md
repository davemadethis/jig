# Jobs: parallel work on one repository

Several sessions change this repo at once. This is how they stay out of each other's way.

**A job** is one piece of work in flight: a *topic branch*, its *git worktree*, and a *CODEOWNERS-style* claim on files.

A handoff is a *pull request*; the gate is a *merge queue* with *branch protection*. The **hubnode** is what others call the *team lead*,
*orchestrator*, or *manager*; a **subnode** is a *teammate* or *worker*. If you already run any of those, you already run most
of a job — `jig survey` names what you have and what it maps to.

The rulebook is the files in `.jig/process/rules/`, one ruleset each; this is `rules-jobs.md`. Each role's skill names the rulesets it reads.

## Nodes

- **The hubnode** is one session, the owner's. It owns the trunk branch, the board, the
  worktrees, and the merges. It opens jobs, gates handoffs, merges. It builds no feature.
- **A subnode** is every other session. One job and one role each (`rules-workflow.md`, Workflow): its branch,
  its worktree, its files. It never works in the trunk checkout, never commits on trunk, never
  pushes, never merges; the pre-push hook refuses every push from a worktree. A role that
  writes a spec and builds nothing (a spec from files, a merge of specs, a feedback group's
  grouping and investigation) runs in a draft job (Draft jobs, below). A
  family's coordinator, in a coordinator repo, is a subnode with no job that lives across changes
  and works in the trunk checkout, in its family's folder only; the hubnode commits that folder. It has a
  subnode for the head and each member, of the same kind, which represents that repo and writes nothing.
- **Every worktree a node works in is made by a jig command, and the command that records its
  work removes it**, so a step can't end with its worktree left behind: a job's by `jig open`
  and `jig merge`; a gate's (`gate-<job>`) by `jig gate` and `jig mark gated`; a review's
  (`review-<job>`) by `jig checkout review <job> [--at <commit>]` and `jig reviewed` there; a check's
  (`check-<name>`) by `jig checkout check [<name>] [--at <ref>]` and `jig checked` there, once the check passed; a publish's (`publisher-<tag>`) by `jig
  checkout publish <tag>` and `jig export --check <public> <tag>` passing. Each but a job's is detached,
  under `.git/jig/worktrees/`. Every removal goes through one check: it refuses a checkout with a
  branch checked out, a merge in progress, a tracked change or an untracked file that isn't
  ignored, naming each file, and names the ignored files that go with it. `jig open` refuses a
  job named `gate-…`, `review-…`, `check-…` or `publisher-…`, and `jig status` lists each
  folder there that isn't an open job's own: what it is for, or nobody's, with what `git
  status` shows in it.

**Working alone?** Open no jobs and you are the hubnode of a one-job repo. R1–R5 and R8 go
quiet — a feature branch in your one checkout is nobody else's problem — while R7, the review
record, the handoff note, and the gate all still apply. `jig handoff` names the branch
instead of a job; `jig gate` with no argument gates the current branch. The discipline is
identical; only the coordination disappears.

## The board

Two files on trunk, written only by the hubnode. `.jig/process/config.json` holds what rarely
changes: `name`, `flavor`, `visibility` and the family keys (`rules-repos.md`), `trunk`, `common`, `append_files`, `reserve`, `release`,
`reference_files`, `roles` (optional; see Workflow), `findings` (optional; see
Documentation), `derived_files` (optional; globs naming every file `.jig/process/scripts/derive.sh`
writes, which `jig merge` commits) and the layout's `version`.
`.jig/project/jobs.json` holds the open jobs, nothing else. Per job:

| Key | Meaning |
|---|---|
| `spec` | its spec: a path under `.jig/project/specs/`, or one line |
| `state` | claimed → building → ready → gated (or parked) |
| `after` | jobs this one is gated behind |
| `owns` | existing files only this job may change while it is open |
| `shares` | existing files it may change alongside others |
| `reserved` | scarce numbers handed out centrally (migration steps, schema versions) |
| `draft` | `true` for a draft job (`jig open --draft`) |
| `allow_frozen` | each frozen system it may change, with the owner's words (R9) |

A job's branch is its name, and its worktree is `.git/jig/worktrees/<branch>`. A job
adopted on another branch, or checked out somewhere else, stores `branch` or `worktree` —
only the one that differs. The day it opened is the commit that added its entry. Merging a
job deletes its entry in the merge commit, so git log of `jobs.json` is the board's history.

`common` and `append_files` are repo-wide. A file new to the repo belongs to whoever makes it.

The repo's map of systems is not configuration, so it has its own file,
`.jig/product/systems.json`, written like the board on trunk only (R5): each system's page, code
and tests, with `boards`, `deep_subsystems` and `not_docs` beside them (`rules-systems.md`, The
map). `not_docs` lists globs where markdown ships as code (skills, templates, fixtures);
`survey` does not look for a home for those files.

**Owns is narrow on purpose.** Before opening a job, `jig open` diffs every open job's
branch against trunk and refuses an `owns` entry another live branch already touched. Those go in
`shares` from the start, or both jobs get blocked on every commit. `jig open --dry-run <spec>…` says so first.
It also warns, naming each path, when a backticked path in the spec's Touches section (a
`## Touches`, or a `### Touches` nested under another heading) is in
neither `owns`, `shares` nor `common`; `jig share <job> <path>…` adds paths to an open job's
shares, refusing one another open job owns and naming the command that frees it: `share` on
the job that owns a path moves it from that job's `owns` to its `shares`, so a second job may
share it too. A glob in `owns` moves whole, never split around one path.

**Draft jobs.** `jig open <name> --draft [--spec <input>] [--owns <input>…]` opens a job for
a role that writes a spec and builds nothing: a spec from files, a merge of specs, `/jig:fix`'s
grouping, a feedback group's investigator. Its session commits on the job's branch, and its
flow is Draft (`rules-workflow.md`, Workflow): the spec, then its read, then the merge, with no
handoff note, gate or check (`jig handoff` and `jig gate` refuse one). `jig merge <name>`
refuses a draft whose read `jig reviewed` hasn't recorded at its branch's tip, and one whose
branch changes anything outside `.jig/project/specs/`, `.jig/project/staging/` and its `owns`,
naming each path; it removes the job's worktree and branch as for any job.

**Waiting specs.** A spec is *waiting* when no open job names
it and no handoff note's `Spec:` line names it, by its path or its file name alone, until it is
deleted. A note whose `Id:` lines name only other items is an earlier spec's of the same name and
doesn't count. A spec never waits when it carries `Bug-for: <job>` on a line of its own, outside fenced
code: a bug spec is built in the job it names and reaches trunk only when that job merges. Two waiting specs whose Touches meet open as two jobs, each with
the shared files in its `shares`, and `jig sync` settles them; the batched complete check keeps
their test runs few. Specs merge only by what they build: when two change the same thing,
several reports are one problem, or two conflict and one must win, the drafter's Merge writes
one spec carrying every input's `Source:` lines, and the hubnode commits it with the inputs
deleted.

## The rules

Checked before every commit by a git hook, and by `jig rules`. A delete changes its path, and
a rename changes both of its paths: R3–R5 and R9 count each.

- **R1** The trunk checkout stays on trunk. Work in `.git/jig/worktrees/<branch>`.
- **R2** A job is built in its own worktree. Off trunk, a branch on no job is refused while
  jobs are open.
- **R3** A job changes only its `owns`, its `shares`, `common`, or files new to the repo, and
  adds decision records, ideas and `CHANGELOG.md` lines (`rules-decisions.md`), whatever its lists
  say: a record never changes but on its status line, and is deleted in the commit adding
  the record whose Replaces names it; an idea changes in place and leaves as `rules-decisions.md` (Ideas)
  says; in `CHANGELOG.md` it changes in place only a line it added itself. A workaround record
  comes and goes with its comment (R7).
- **R4** Another open job's `owns` is refused even if this job also lists it.
- **R5** The board is the hubnode's: `config.json`, `systems.json` and `jobs.json` are edited on trunk only.
  So is the roadmap, the owner's: `.jig/project/roadmap.json` (`rules-roadmap.md`, Roadmap).
- **R6** A scarce number belongs to the one job that reserved it. A change that makes a
  number matching a counter's `pattern` exist where trunk had none, and the branch doesn't
  hold it, is refused; merging a job takes the numbers it holds, and so does the gate's
  scratch checkout of it (a detached HEAD off trunk); a detached trunk holds nothing. Numbers compare as numbers: `D-002` is 2. A number trunk already has
  is taken by nobody, however many times the change adds it. A number below trunk's highest is
  refused even to the job that holds it (Reserved numbers).
- **R7** Workaround comments and records move together, per file: a change adding a
  `WORKAROUND:` comment to code adds its record, `.jig/process/workarounds/new-<slug>.md` from
  `.jig/process/templates/workaround.md`, whose Where names the file; a record is deleted only in
  the commit removing its comment. jig's own `jig.py` quotes the marker and is not checked. Prose
  may quote the marker.
- **R8** A job is gated only after the jobs in its `after` have merged.
- **R9** A frozen system's code (`rules-systems.md`, The map) changes only in a job with the
  owner's waiver for it or a system above it, read from trunk and ending with the job:
  `Allow-Frozen: <system>` on a line of its own in its spec, the owner's words quoted in its
  Decisions, or `jig open --allow-frozen "<system>: <owner's words>"`. On no job, unfreeze it first.
  Only a merge into trunk may rewrite its derived files.

**The hooks run trunk's copy of `jig.py`** (`git show <trunk>:.jig/jig.py`). A branch
cannot weaken the rules it is judged by, and a stale checkout is still judged by today's rules.
While a merge of trunk is being finished, a change is judged against trunk, so what trunk
brought in is not the job's.

**`jig` is `python3 .jig/jig.py`**, and on Windows, where `python3` may be the Store's stub,
`py -3 .jig/jig.py`: the commands jig prints name that one. The hooks run the Python that
installed them. On Windows jig starts the repo's `.sh` scripts through Git for Windows' own bash.

**A bug in `.jig/jig.py`, a ruleset in `.jig/process/rules/` or a skill is the tool's, not this repo's.** Say what
in jig broke and tell the owner, then stop; the owner decides whether to run `/jig:feedback`.
Don't patch them; don't ledger it.

## Keeping merges mechanical

Conventions so two jobs rarely meet in one hunk:

- Append, never edit, shared prose. A change to someone else's section is a note in yours.
- Two jobs sharing a page each add their own section under their own name. A name both chose
  is refused at the merge that would join them (`rules-docs.md`, Documentation); two names for
  one thing are for fold-in and review to catch.
- A file of one's own: new routes in your own handler registered by one line; new state in
  your own module; new tests in your own file; a new fixture as a new file.
- Scarce numbers come from the board (`--reserve`, `jig reserve`), never from what seems free: two
  migrations 17 corrupt a database that runs both.
- A file generated from several sources that separate jobs change (an index of a folder, a
  reference built from every module) is written on trunk by `.jig/process/scripts/derive.sh` at each
  merge and listed in `derived_files`, never on a branch: each job's copy differs, and two
  branches' copies merge into a wrong file, or conflict. Not such a file: one built from a
  single source, regenerated in the job that changes that source (`check.sh` may compare it);
  one the merge can't rebuild (made by hand, on special hardware, or too slow for every merge);
  and a lockfile, which a branch's own build needs, so its job commits it.

## Reserved numbers

Some things are scarce across the whole repo: migration step numbers, schema versions,
anything a runner stores and compares. Each counter in `config.json` says how
to find its numbers:

```json
"reserve": {
  "step": {"pattern": "^-- step (\\d+)", "files": ["db/migrations/*.sql"]},
  "schema": {"pattern": "SCHEMA_VERSION\\s*=\\s*(\\d+)", "files": ["**/storage.py"], "unique": true}
}
```

Editing the file that opens `-- step 17`, where trunk has it, takes nothing, and a new file opening `-- step 18` takes 18. `"unique": true` is for numbers that
must also appear once: a second `SCHEMA_VERSION = 17` where trunk has one is refused as "17
already exists". It is off unless set, because some numbers rightly appear more than once. It
applies working alone too. A pattern that captures only the whole part of a dotted number counts
`17.2` as 17, so a dotted number under a whole number trunk already has takes nothing.

Numbers are handed out only by the hubnode.

`--reserve <counter>` hands the job max(the highest on trunk, the highest an open job
holds) + 1, so two jobs open at once never get the same number. `jig reserve <job> <counter>`
hands an open job another by the same rule; it then holds a list. Nothing stores a "next":
the files say what is taken, and a counter without `pattern` and `files` is refused.

Jobs merge as they are ready, whatever number they hold; of two gated, the lower number merges
first. A database already past a number never runs a step of that number that merges later, so
R6 refuses a number below trunk's highest: as trunk was where the branch left it for a commit
on the branch, and as trunk is now at a sync, the gate and the merge. The job takes another
from `jig reserve` and renumbers its step in its sync. The number it leaves is a gap, harmless
to a runner, which compares numbers and doesn't count them. A job waiting in `after` reserves
its number when it starts.

## Hooks are opt-in per checkout

`jig install-hooks` writes `.git/jig/enabled`. Anything outside this repo that hooks into
your editor or agent runs this repo's `.jig/process/scripts/` only when that marker exists; `.git/` is never
cloned, so a fetched repo cannot enable itself.
