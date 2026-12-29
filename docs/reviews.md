# Reviews

Work is judged by someone who didn't write it. This page follows a job from its last commit to the word
that it can merge: a fresh review, a note, a gate, and the complete check. jig records each one, so a
step can't be claimed that wasn't taken.

## Handoff

A handoff is a mergeable chunk, not the whole job. The worker's session
runs its checks. Then it starts a reviewer in a fresh context, a subagent that sees only the diff, the spec and the
rules. It never sees the conversation that wrote the code: `python3 .jig/jig.py checkout review <job>`
prints a review packet from jig's own records, and the worker passes it on with only its checks' output and its list of changed tests under it. The
reviewer reads in its own checkout, so the worker can keep going, and records its verdict there with
`python3 .jig/jig.py reviewed`: the findings and how many of them block. That removes the
checkout. The worker can't record that review, or change it.

`python3 .jig/jig.py handoff` then writes a note naming that exact commit. The name of the note's file is made there and nowhere else. It refuses while the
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

Review findings a job didn't take wait in `.jig/process/deferred/<job>.md`, which the handoff writes,
until the [release's retro](release.md#the-retro) settles each one with you.

## Gate

The hubnode runs `python3 .jig/jig.py gate <job>`. A gate refuses a job
whose `after` jobs haven't merged, or one with no handoff note. Then it sets up a scratch
checkout of the noted commit, with trunk merged in. It prints the complete check to run
there, but it never runs it. A session in the checker [role](glossary.md#role) runs it
there and records the pass with `python3 .jig/jig.py checked`.

Then the hubnode runs `python3 .jig/jig.py mark <job> gated`, which removes the scratch
checkout, and commits `.jig/project/jobs.json` on trunk. The mark refuses until the check is recorded.

## Checkouts

A job is built in [its own worktree](jobs.md#worktrees). Every other worktree a step needs is made by a jig command and removed by the command that
records the step, so no step ends with its worktree left behind. A review reads a commit in
`.git/jig/worktrees/review-<job>`, made by `python3 .jig/jig.py checkout review <job>` and
removed by `jig reviewed` there. A check of trunk runs in `check-<name>`, made by `jig checkout check`
and removed by `jig checked` there. A private repo's publish runs in `publisher-<tag>`, made by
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
that step continues a session or starts a new one, and for a job with changes, the tests they
run: the changed [systems](glossary.md#system)' tests, then those of the systems that depend on
them. The hubnode reads it before assigning anything. A job's review says `fresh context, the worker
starts it`: the worker starts its own reviewer, or the investigator does in its fix round. A job's
first `investigate` says the same. A job that has used its first Bug and is blocked again reads
`stopped — the owner`: it waits for you to say whether a second one runs.

## Commands

- `python3 .jig/jig.py next` names each job's next step and who takes it, and the tests its change runs: its systems' tests, then those of the systems that depend on them. A step in a new session, and a draft's read, says `start it now`: the hubnode starts it without asking. A job's review names a fresh context and who starts it: the worker, or the investigator in its fix round. The worker starts a job's first investigator too; a job blocked after that names the owner, who says whether a second runs. With no job named, on trunk, it names each spec in flight that no open job builds.
- `python3 .jig/jig.py gate <job>` checks a handoff can merge and sets up its scratch checkout. It refuses a job whose handed-off commit has no recorded review, or one that left blocking findings.
- `python3 .jig/jig.py checkout review <job>`, `checkout check [<name>] [--at <ref>]` and `checkout publish <tag>` make the checkout a review, a check or a publish runs in. `jig reviewed`, `jig checked` and `jig export --check`, run there, remove it once the step is recorded. `checkout review` also prints the review packet, all a reviewer is given: the kind of review, the checkout, the spec, the diff's commands, the last review's findings and the command that records the verdict.
- `python3 .jig/jig.py reviewed` records that a commit had its review. A job's reviewer runs it in the review checkout, with its findings on stdin (`--findings`); the job's worktree can't record that review or replace it.
