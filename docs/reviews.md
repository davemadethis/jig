# Reviews

Work is judged by someone who didn't write it. This page follows a job from its last commit to the word
that it can merge: a fresh review, a note, and a gate that runs the job's own tests. jig records each one, so a
step can't be claimed that wasn't taken.

## Handoff

A handoff is a mergeable chunk, not the whole job. The worker's session
runs its checks. Then it starts a reviewer in a fresh context, a subagent that sees only the diff, the spec and the
rules. It never sees the conversation that wrote the code: `python3 .jig/jig.py checkout review <job>`
prints a review packet from jig's own records, and the worker passes it on with only its checks' output and its list of changed tests under it. The
reviewer reads in its own checkout, so the worker can keep going, and records its verdict there with
`python3 .jig/jig.py reviewed`: the findings and how many of them block. Recording it removes the checkout. The worker can't record that review, or change it.

`python3 .jig/jig.py handoff` then writes a note naming that exact commit. It names the note's file after the job and the day. It refuses while the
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

## Deferred findings

Review findings a job didn't take wait in `.jig/process/deferred/<job>.md`, which `jig handoff` starts and the worker fills in, until the [release's retro](release.md#the-retro) settles each one with you.

## Gate

The hubnode runs `python3 .jig/jig.py gate <job>`. A gate refuses a job
whose `after` jobs haven't merged, or one with no handoff note. Then it sets up a scratch
checkout of the noted commit, with trunk merged in, and prints what to run there. It never runs
anything itself: a session in the checker [role](glossary.md#role) does, and [jig saves each
run](queue.md#what-a-run-records).

Then the hubnode runs `python3 .jig/jig.py mark <job> gated`, which removes the scratch
checkout, and commits `.jig/project/jobs.json` on trunk. The mark refuses until everything the gate asked for has passed, and says
which optional step a run skipped. A checkout with no `.jig/process/scripts/check.sh` has nothing to run, and the gate says so.

### What a gate asks for

The quick check, and the tests of the parts the job changed: those of each system it changes, and each
test file that imports a changed file. It never asks for the complete suite. It names the systems that only
depend on the change, and leaves their tests to trunk's check, where a break in one shows after the merge. It
names what no test covers, such as a changed file in no system, and leaves that to trunk's next complete check.

A test that passed stays passed until something touches it: a change to its own system, to a file it
imports, or to a system its system's `depends` names. So after a failure, the fix's gate asks for
what failed and what the fix touches, and after a sync, for the job's tests that the incoming code touches.

### jig check

`python3 .jig/jig.py check --changed` runs that list, by the commands the [systems map](systems.md#what-runs-the-tests)
names. Each runner starts once, with all its files that have no pass, and then each changed system's own `check` runs. What
passed is left out, with the commit it passed at. `check --system <name>…` does the same for the systems you name, and
`--again` leaves nothing out. Everything due runs, and the command fails if any of it did.

It takes one of the machine's [slots](queue.md#runs) itself, and inside a queued run it uses that run's. A command past its time limit
is ended, with everything it started, and counts as failed. A test the map names no runner for is named, to run by hand with
`jig queue --part`.

`jig check` alone runs the repo's `check.sh`, and `jig check --full` is [`jig queue --full`](queue.md#what-a-run-records).

### Going without a test

You can accept a job without one of its tests: `python3 .jig/jig.py checked --owner "<your words>"`, run in the
gate's checkout, records it. The mark then names what wasn't run and what failed.

## Trunk's check

The complete suite runs on trunk, once for every merge since the last time: `python3 .jig/jig.py next` says
when it is due and how many merges it covers. A checker runs it with `python3 .jig/jig.py queue --full` in the checkout
`jig checkout check` makes, and `python3 .jig/jig.py checked` records how it went. When it fails, `--trace` finds the merge
that broke it. The check after the fix runs only what failed or was touched since, and says what it carried
over. Only a [release](release.md#what-it-waits-for) needs a run of everything.

Some changes spend no check, because no test can break on them: jig's own records, and pages and pictures under
`docs/`, unless a system lists the page among its tests. A job that adds only those after its gate merges
once the quick check passes on them. In a docs-only repo the pages are the product, so any
change after the review is handed off again.

### What a kept pass can't see

- a tie between a test and the code that neither the map nor an import shows
- a file git ignores
- an environment variable, unless it is one of the repo's own that starts with `JIG_`
- anything outside the repo, such as a tool's version

A complete check that starts empty catches the first, and a release always runs everything.

## Checkouts

A job is built in [its own worktree](jobs.md#worktrees). Every other worktree a step needs is made by a jig command, and the command that records the step removes it. Working alone, with no job, you remove the gate's checkout yourself, with the command `jig gate` prints. A review reads a commit in
`.git/jig/worktrees/review-<job>`, made by `python3 .jig/jig.py checkout review <job>` and
removed by `jig reviewed` there. A check of trunk runs in `check-<name>`, made by `jig checkout check`
and removed by `jig checked` there when the check passed. A private repo's publish runs in `publisher-<tag>`, made by
`jig checkout publish <tag>` and removed when `jig export --check` passes. The gate's checkout works
the same way. Each removal first checks that nothing in the checkout is anyone's work: a branch,
a merge in progress, a tracked change or an untracked file that isn't ignored stops it, named.
`python3 .jig/jig.py status` lists any other folder there, and whose it is.

## Sync

`python3 .jig/jig.py sync` brings trunk into a job. In the append files (`append_files` in the
config, plus the changelog), lines both sides only added resolve themselves. A clean sync
needs no new review, and nor does a commit that only re-stamps `.jig/product/cites.json` rows;
a sync settled that way counts only when its cites file matches both sides apart from stamps. Anything else stops with
the files named. A sync resolved by hand gets a review of what changed before the next handoff.

## Next step

`python3 .jig/jig.py next` names each job's next step and who takes it. It also says whether
that step continues a session or starts a new one, and for a job with changes, the tests [they
touch](#what-a-gate-asks-for) that have no pass yet. On trunk it also names the complete check, when merges owe one. The hubnode reads it before assigning anything. A job's review says `fresh context, the worker
starts it`: the worker starts its own reviewer, or the investigator does in its fix round. A job's
first `investigate` says the same. A job that has used its first Bug and is blocked again reads
`stopped — the owner`: it waits for you to say whether a second one runs.

## Commands

- `python3 .jig/jig.py next` prints the [next step](#next-step) of each job. A step in a new session, and a draft's read, says `start it now`: the hubnode starts it without asking. With no job named, on trunk, it names each spec in flight that no open job builds.
- `python3 .jig/jig.py check [--changed | --system <name>… | --full] [--again]` [runs the tests](#jig-check) a change touches, or some systems', or the repo's `check.sh`.
- `python3 .jig/jig.py gate <job>` checks a handoff can merge and sets up its scratch checkout. It refuses a job whose handed-off commit has no recorded review, or one that left blocking findings.
- `python3 .jig/jig.py checkout review <job>`, `checkout check [<name>] [--at <ref>]` and `checkout publish <tag>` make the checkout a review, trunk's check or a publish runs in. `jig reviewed`, `jig checked` and `jig export --check`, run there, remove it once the step is recorded; a check that failed keeps its checkout, to trace the failure in. `checkout review` also prints the review packet, all a reviewer is given: the kind of review, the checkout, the spec, the diff's commands, the last review's findings and the command that records the verdict.
- `python3 .jig/jig.py reviewed` records that a commit had its review. A job's reviewer runs it in the review checkout, with its findings on stdin (`--findings`); the job's worktree can't record that review or replace it.
