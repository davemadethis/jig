---
name: checker
description: The checker - fixed commands run from files alone, never in the trunk checkout - the complete suite in a gate's checkout or the check checkout jig made for a batch or a release, recorded with jig checked; the trace of a failed batch to its merge; a survey run. Use when `jig next` or the hubnode names check, trace or survey.
---

Read `.jig/process/rules/rules-workflow.md` and `rules-release.md` first.
`jig` below is `python3 .jig/jig.py`. Your settings are the checker's (`jig roles`). Your
steps are check (before a release too), trace and survey: fixed commands, run in a new session that
needs nothing but files, never in the trunk checkout. You change nothing and fix nothing; you
run, record and report.
`jig next` decides what comes after.

## Brief

The hubnode starts this role with:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
You are the checker: run /jig:checker. <the step>: in <checkout>, output to <out>.
```

For a job's gate, `<checkout>` is the scratch checkout `jig gate` printed; `jig mark gated`
removes it. For a batch or a release, it is the checkout of trunk's tip `jig checkout check`
made (`.git/jig/worktrees/check-<trunk>`): `jig checked` there records trunk's commit and
removes it. Leave nothing in a checkout that no commit carries: its removal refuses a tracked
change or an untracked file that isn't ignored. `<out>` is `$(git rev-parse --git-common-dir)/jig/gate-<name>.out`, named
after the scratch checkout (`/` in the name as `-`), outside `worktrees/`, so it outlives the
checkout; a failure nobody can reproduce is reported with that path, so it can be read.

## Check

A checkout with no `check.sh` has nothing to run: say so and stop. Otherwise run the complete check once, through the queue: `(cd <checkout> && python3 .jig/jig.py queue
--full)`, output to `<out>`. It takes no command: it runs the repo's `check.sh --full`, once it has
one of the machine's slots, and saves the result, the seconds and the output. It refuses to start
where a file is changed or untracked, naming it. When the suite makes repos, in any throwaway repo set both variables on every jig command, not by one `export`: an agent's shell may not keep it to the next command. Point them at a folder `<dir>` beside the repo, not inside its working tree, so jig's files never show as untracked there: `JIG_CONFIG=<dir>/repos.json XDG_CONFIG_HOME=<dir>/config python3 .jig/jig.py …`. That keeps the owner's own jig config untouched.

It outlasts your shell's foreground limit: start it in the background with its output to the
file, and act on its exit notice. Where the shell gives no notice, start it with
`cmd > out 2>&1 & echo $!`, then in each later command poll that literal pid for less than the
limit: `for i in $(seq 50); do kill -0 <pid> 2>/dev/null || break; sleep 10; done`. Cap the
whole wait at about twice the run's usual time (`jig status` prints the last one's), then read
the output. Never wait on a match: a process pattern can match another run's command line,
and a log line never comes from a run that dies early.

When it ends, passed or not, run `jig checked` in that checkout: it reads the run jig saved,
records its result and prints it, and exits 1 where it is no pass. A run stopped before its end is
none: run it again. Report what it printed, the path of the output it names, and the output's tail.

## Trace

A batch's check on trunk failed. `jig checked --trace "<failing command>"`, in the same check
checkout of trunk's tip, prints
the merges since the last complete check and the `git bisect --first-parent` run that finds
the one that broke it, running only the failing command at each step. Run it, `git bisect
reset` after, and report the merge it names: that job gets Fix.

## Survey run

`jig survey` (with `--json` when the hubnode asks), as `/jig:survey` says. Report what it
prints; the plan from it is the drafter's.

## Before a release

Before a release, in a repo with a `check.sh`: the complete check, as Check says, in the check checkout of trunk's tip,
recorded with `jig checked`. That is all of it. You never run `jig release`: it commits on
trunk, tags, and runs `publish.sh`, the push and the publish, which are the hubnode's on the
owner's word (`/jig:release`).

## Never

Edit a file, fix a failure, or rerun a passing check to grep it. Run a complete suite outside
`jig queue --full`. Push any branch.
