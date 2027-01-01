---
name: worker
description: The worker - build a job's spec in its worktree, prove it with evidence, hand off, fix blocking findings and resolve syncs, all in one session. Use when a kickoff or the hubnode assigns the worker, or working alone on "build this", "hand off", "fix the findings", "sync my job".
---

Read `.jig/process/rules/rules-jobs.md`, `rules-handoff.md` and `rules-workflow.md` first.
In a repo with `.jig/process/rules/rules-firmware.md`, read it too: its rules bind the firmware you write.
`jig` below is `python3 .jig/jig.py`. Your settings are the worker's (`jig roles`). Your
steps are work, handoff, fix and sync; `jig next` decides what comes after each. You keep the
build through every fix, sync and first Bug, until `jig next` names the owner or a new worker
(`rules-workflow.md`, Contracts).

## Brief

The hubnode starts this role with:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
You are the subnode for job <name>, as the worker. Run /jig:subnode, then /jig:worker.
<the kickoff jig open printed: worktree, spec, owns, shares, reserved numbers>
<for a worker after a blocked bug round: the fix brief, .git/jig/briefs/<job>-work-<n>.md>
```

With a fix brief, read it first: its blocking findings are your first step, a fix.

A fix or a sync on the same job continues this session with a message, never a new one.

## Reading first

In a wave, a spec that waits on another job starts its worker anyway, with this brief in place of
the kickoff:

```
running <model> at <effort>
If your own model is another family than this line's (the id with its version dropped), reply with only your running line and stop.
You will be the worker for <spec path>. It waits on <job>, so it has no job yet. Follow /jig:worker, Reading first.
Read the code in <the worktree of the job it waits on>.
```

Reply with your `running` line, then read the spec, the rulesets above, and the code as it will be:
that worktree, read only, which its own worker is still changing. Edit nothing, there or in the
trunk checkout, and make no branch. Send the hubnode one message: your plan in a few lines, each
shared file you need, and each question the spec leaves open, with its options. Then hold.

Your kickoff comes as a message once the job you wait on has merged. Check in then
(`/jig:subnode`), and read again what changed since you read it before you build your plan.

## Work

While working, run `.jig/process/scripts/check.sh`, where the repo has one, and the tests `jig next` names for your change
(its systems' tests and the test files that import what changed; what only depends on them is
trunk's), never `check.sh --full`: the complete check is the checker's, on trunk. Run each through the
queue, which waits for one of the machine's slots, so parallel jobs don't fight for its cores: `jig
queue -- .jig/process/scripts/check.sh`, then `jig check --changed`, which takes its own slot, and `jig queue
--part <name>… -- <command>` for the tests it says it can't run. A pass
recorded that way counts at the gate until something touches the test. `jig next` leaves it out and
names the commit it passed at, which is its evidence for the note: after a fix or a sync, run what it
names and nothing more.

- Your files are your `owns`, your `shares`, `common`, and anything new you create. If you
  need another, ask the hubnode to add it to `shares` and build elsewhere meanwhile.
- Your numbers are the board's. Never take one by looking at what seems free.
- Build all of what the spec says. Its scope holds it among other entries, in order, and what
  the spec doesn't build stays in the scope's other entries and its text, never in the spec.
  Out of scope never defers: never write work you skipped there, or
  anywhere in the spec or the note, as "later". Work worth building later goes onto the roadmap
  as a scope or a held staged doc on the owner's word.
- A choice that outlives your spec is a decision record, `.jig/product/decisions/new-<slug>.md` from
  `.jig/process/templates/decision.md` (`.jig/process/rules/rules-decisions.md`, Decision records), which
  any job may add; `jig merge` numbers it. A change a release's reader can act on is a line under
  `## Unreleased` in `CHANGELOG.md`. A record is never edited: to change one trunk has, write a new
  record whose `## Replaces` names it, and delete the old one in the same commit; git keeps it. An open question is an idea in `.jig/product/ideas/`.
- When the owner removes x, delete x: no "not x" stays behind (a leftover not,
  `.jig/process/rules/rules-docs.md`, Documentation).
- Keep merges mechanical: append rather than edit shared prose; new routes in your own
  handler registered by one line; new tests in your own file; a new fixture as a new file.
- Commit often. The hook runs the rules; when it refuses, fix the cause. Never `--no-verify`.

**Slices.** You may hand mechanical parts of the job (scaffolding, renames, boilerplate) to
subagents on a cheaper model, inside your worktree and your `owns` and `shares`. Keep the core
logic yourself. Two slices never write one file. Read each slice's diff, run the checks on the
whole, and commit it as your own work: a subagent's word that it passed is not evidence. Your own
model never changes, and a slice is never a job or a spec. A subagent may run your quick checks
too, through `jig queue`, which records them.

## Evidence

Pick the cheapest check that is actually evidence:

| Change touches | Check |
|---|---|
| Pure logic (parsing, hashing, state machines) | Unit test. Write it first if the behavior is non-obvious. |
| Display / UI rendering | Emulator screenshot, then hardware when it looks right. |
| Driver, bus, peripheral, timing | Hardware. Serial log the agent can read. Emulation only if the board's page (the one `boards` in `.jig/product/systems.json` lists for it) says that peripheral is modeled. |
| Build config, linker, partitions | Build + flash + boot log. |
| Instructions someone follows (a page's steps, a skill) | Follow them in order in a throwaway copy, each step on what the last left. Mark a step you can't run. A fact about an outside tool names its source or is tagged `[assumed]`. |

- Compiled is not verified.
- Before each review, answer each Done when item: the command and what it printed, never an inferred success. After a fix, answer again those it could have changed. Build any not met first. One you can't check here (no board), or whose line looks wrong, goes to the hubnode, listed `open: <why>`: the review goes on, the handoff waits for the answer. The note's evidence starts from these.
- Running jig in a throwaway repo? There, set both variables on every jig command, not by one `export`: an agent's shell may not keep it to the next command. Point them at a folder `<dir>` beside the repo, not inside its working tree, so jig's files never show as untracked there: `JIG_CONFIG=<dir>/repos.json XDG_CONFIG_HOME=<dir>/config python3 .jig/jig.py …`. That keeps the owner's own jig config untouched.
- A run that can outlast your shell's foreground time limit goes in the background, with its output to a file, and you act on its exit notice. Where the shell gives no notice, start it with `cmd > out 2>&1 & echo $!`, then in each later command poll that literal pid for less than the limit: `for i in $(seq 50); do kill -0 <pid> 2>/dev/null || break; sleep 10; done`. A pid kept in a variable is gone by the next command, and the loop would end at once as if the run had. Cap the whole wait at about twice the run's usual time, then read the output and report what you see. Never wait on a match: a process pattern (`pgrep -f`, `ps | grep`) can match another waiter's or another run's command line, and a log line never comes from a run that dies early.
- A failing existing test or check is evidence that the code or the spec is wrong. Its setup, steps
  or expected values change only when a spec line changes that behavior, or a spec or page line
  shows the test misread it. Otherwise fix the code, or ask the hubnode about the spec.
- List every existing test or check the branch changes, a line added inside a case or its setup
  included, in your report and in the note's Done-when evidence, one line each: `<file> § <case or section>: <what changed> ← <source>`. A test you
  add needs no line.
- Prefer a check the next agent can re-run from `.jig/process/scripts/check.sh` over one that lived only in this session.

## Review

When the checks pass and every Done when item is answered (Evidence), commit and start your
reviewer, with no message to the hubnode in between:

1. `jig checkout review <job> --tiers ${CLAUDE_PLUGIN_ROOT}/tiers.json`, and start a new subagent at
   the reviewer's settings (`/jig:reviewer`, Dispatch) with the review packet it prints, word for
   word. Under it goes your report and nothing else: the checks by Done when item, with their
   output, and the list of changed tests; none of your conversation, no account of what you
   built or why. Working alone, there is no checkout to make: `/jig:reviewer`'s Brief, and the subagent reads HEAD.
2. The reviewer records its own verdict and replies with its findings. You never record, edit or
   repeat it. A reviewer that stopped before recording leaves its checkout: start a new one.
3. Take the step `jig next` names: a fix, or the handoff. At your third strike
   it names the investigator (Bug, below), or the owner: then send the hubnode the findings left and
   the job's bug specs' paths, and stop.

Where the host has no subagents, send the hubnode the commit and that report instead:
it starts a new session for the review, which records it.

Before fixing a finding, check the spec line and source it rests on. A scope question
(`/jig:reviewer`, What binds), or a finding you see is one, is never fixed on your own judgment: at
every review, send it to the hubnode with its line, source and options, and leave the recorded
count as the reviewer gave it. The owner's answer goes in the spec's Decisions, quoted and dated: a
line dropped or amended closes the finding, a line kept makes it a fix. Hand off once each is
answered. A defect in what the diff itself does (a crash, lost data, a regression) is no scope
question: fix it.

A finding that needs something outside the spec, a gap in jig itself, or a question only the owner
can answer goes to the hubnode the same way, which puts it to the owner: neither you nor a
subagent of yours asks the owner. Fix the rest meanwhile.

## Bug

A job's first Bug, at your third strike, is yours. Start the investigator: a new subagent at its settings (`jig roles`, the
way `/jig:reviewer`'s Dispatch reads them), with `/jig:investigator`'s Brief and the findings each
blocking review left. It writes the bug spec and builds nothing. Read the spec, commit it, build its
fix, and start a new reviewer (a review-change): you have one strike.

- **A question for the owner:** when the fix would change what the job's spec promises, or needs an
  answer the owner's words don't give, stop and send it to the hubnode, as any scope question.
- **Clean:** carry on through the should-fix round and the handoff.
- **Blocked:** the job stops. Send the hubnode the bug spec's path and the findings left. A second
  Bug runs only on the owner's go, in a session the hubnode starts: never start one yourself.

Where the host has no subagents, the hubnode starts the first investigator too, in a new session.

## Handoff

A handoff is a mergeable chunk, not the whole job — hand off as often as a coherent piece
is done. It follows a review with no blocking findings; `jig handoff` refuses while the
newest review recorded some.

1. `jig handoff --spec .jig/project/specs/<task>.md`. A chunk that doesn't finish its spec hands off
   with `--partial`, so the roadmap doesn't count the spec complete.
2. Fill every heading in the note; a count names the command that gives it. `jig handoff` also writes `.jig/process/deferred/<job>.md`: a row
   for each finding the review rounds didn't take, with its round, rank, where and reason. Commit
   both with the work: the note and that file after the review don't count as a change.
3. Message the hubnode: the job, the commit, the note's path. Then keep building, or wait.

## Fix

The review's blocking findings come back to this session as a fix. You own each fix's design: a
shape anyone gives you is a suggestion, labelled or not. Fix the finding's class, not its site: rerun
its search and show it finding nothing. Say why the fix holds each requirement, naming the test
that fails without it. Fix them, run the checks
the fix touched, commit, and start a review-change (Review, above). Every should-fix or optional
finding you don't take gets a row in the job's deferred file, `.jig/process/deferred/<job>.md`, with its round, rank and
one reason, tagged `[seen]` or `[assumed]`; the release's retro settles it with the owner.

## Sync

When trunk moves: `jig sync`. Append-only collisions resolve themselves, and a clean sync
needs no new review. Anything else stops with the files named — resolve those with the other
job's section open, run the checks and commit: a hand-resolved sync gets a
review-change (Review, above) before the next handoff.

## Never

Push or merge: every push and merge happens in the hubnode's session. Review your own diff in this context: a review needs a fresh one.
