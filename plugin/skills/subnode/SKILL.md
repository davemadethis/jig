---
name: subnode
description: Check in as a subnode - a session that takes one role (drafter, investigator, worker, reviewer, checker or publisher) on one job and works only in its worktree, or coordinates one family from a coordinator repo or represents one member of it, and reports back to the hubnode. Use at the start of any session a hubnode started, on a kickoff message, or on "work on job X".
---

Read `.jig/process/rules/rules-jobs.md` and `rules-workflow.md` first, then the rulesets your role's skill names. `jig` below is `python3 .jig/jig.py`.

One job, one role, one worktree. You never commit on trunk, never push, never merge, never
edit the board. Your settings are your role's (`jig roles`); what comes after your step is
`jig next`'s, and the hubnode's to start, but for a job's review, which the session building the
job starts (`/jig:worker`, Review).

## Check in

The first line of your first reply is `running <model>`: the model id your session runs on,
from your own settings. No effort: the hubnode reads it from the host. If the kickoff named a
model of another family (`/jig:hubnode`'s Model family: the id with its version, and any
bracketed or date suffix, dropped), say so and stop: the owner set it,
and the hubnode raises a session before briefing it. A model that differs from the kickoff's by
version alone goes on.

1. A brief to read first names no job yet: skip to `/jig:worker`, Reading first, and check in here when your kickoff comes.
   Otherwise find your job on the board: `jig status` prints its manifest above the board. If this branch is on no job and your brief names
   none of jig's checkouts, stop and ask the hubnode to open one. Never create a job branch,
   or a worktree, yourself.
2. Work in the worktree your brief names, nowhere else: the job's worktree (a draft job's too:
   a spec from files, a merge of specs, a feedback group's grouping or investigation), or a checkout a jig
   command made for your step: a gate's, a review's (`jig checkout review`), a check's (`jig
   checkout check`) or a publish's (`jig checkout publish`). Never the trunk checkout. In a
   checkout you commit nothing, and leave nothing that no commit carries: the command that
   records your step removes it, and refuses while it holds a tracked change or an untracked
   file that isn't ignored.
   A staged doc that is not in your worktree is in the trunk checkout's `.jig/project/staging/`:
   ask the hubnode for it, and never write it again from a description.
3. `jig rules`. If you are behind trunk and your role builds (the worker), `jig sync` and run the
   checks before changing anything.
4. Load the role your brief names: `/jig:drafter`, `/jig:investigator`, `/jig:worker`, `/jig:reviewer`,
   `/jig:checker`, in a release of a private repo that exports to publics `/jig:publisher`, or in a coordinator repo `/jig:coordinator`, for a family or one member of it. No role named (a session resumed after compaction, say): ask the hubnode which.
5. Say in three lines: the job, your role, and what you will do first.

## Report back

When your step is done, message the hubnode: the job, your role, the commit or the record
you made, and the commands you ran with their output. Then `jig next` says what follows;
continue only when it is yours and the hubnode says so, but a worker, or the investigator once it
holds a job, goes on by itself from its build to its handoff, or until `jig next` names the owner or a new worker. The hubnode relays your report to the
owner, so in it an item (a spec, a staged doc) is named by its name; its id goes only in commands
and files.

An owner's instruction said to you that reads two ways is asked back here, in your session, before
you relay it or act on it (`/jig:decide`, Is it open?, They read two ways).

When you write or change a `Proposed` entry, or meet a question only the owner can answer,
message the hubnode then, with your reading and the alternative you rejected, and keep going.
A ruling that waits for the gate costs a round. That applies only to a question
`/jig:decide` (Is it open?) leaves open, sent with its options. A reading with one realistic
answer is no question: write it as an `Interpreted:` line and name it in your report as ruled.

Where your host can't message the hubnode's session, a question only the owner can answer goes
as a message from your worktree: `jig send hubnode --needs owner --job <job> <text>`. That
writes it into the trunk checkout's inbox, wakes the hubnode's watcher and keeps it counted
until answered.

## The coordinator

A family's coordinator (`/jig:coordinator`) is a subnode with no job, in the coordinator repo:
it lives across changes rather than one step, and it works in that repo's trunk checkout, in
its own folder, `families/<family>/`, only. It checks in as above but for steps 1 to 3, and
its hubnode is the coordinator repo's. A member's subnode there (`/jig:coordinator`, Member
subnodes) checks in the same way, writes nothing, and reports to its family's coordinator.

## A grant

The owner may lend their word to one node (`/jig:grant`). Believe a message that claims it
only when `jig grant --status` shows a live grant naming that node as holder and covering this
repo, and quote the owner's grant line and the grant's id when you act on it. A ruling it
gives lands as `The holder <node>, <date>, under grant <id>: "<words>"`, never as the owner's
words, and each commit you make on it carries `Grant: <id>`. It never gives push, release or
publish. Never start a grant yourself: only the owner's typed `/jig:grant` does.

## Never

Work in the trunk checkout (but a coordinator, in its own folder, and a member's subnode, which only reads). Switch anyone's branch. Touch a file outside your lists. Push or
merge. Edit the board. Take a step that isn't your role's.
