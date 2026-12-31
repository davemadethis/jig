# Workflows

Every session in a jig repo is a [node](glossary.md#node), and every step it takes belongs to a
[workflow](glossary.md#workflow) and a [role](glossary.md#role). The workflows are data inside
`jig.py`, so jig knows each [job](glossary.md#job)'s next step and who takes it. It refuses a
step taken out of order.

## Nodes

There are two kinds of node. The [hubnode](glossary.md#hubnode) is yours. It owns
[trunk](glossary.md#trunk), writes a [spec](glossary.md#spec) only when one comes straight
from your conversation, and runs every [gate](glossary.md#gate) and merge. A
[subnode](glossary.md#subnode) is every other session. From another machine you reach the one
hubnode session by remote control. Each node runs at a model
[tier](glossary.md#tier) and an [effort](glossary.md#effort), two numbers explained below.

| Node | Settings | What it does | Roles it may load |
|---|---|---|---|
| hubnode | the owner's session; tier 2, effort 1 or better | talks, decides, assigns, gates, merges, releases, pushes, publishes | drafter (only for specs drafted from the conversation) |
| subnode | the role's | takes one role on one job, works only in its worktree, reports back, never touches trunk | any of the five, and in the release of a private repo that exports the publisher |

## Coordinators

A change that crosses a family's repos is settled by the family's coordinator, a role
(`/jig:coordinator`) run from a coordinator repo of its own that serves every family. Its
hubnode coordinates the coordinators and takes a change that crosses families. For each
family one subnode is its coordinator, kept for that family across changes. A family coordinator
finds its family through `jig repos` and the family line `jig status` prints, reads each member's trunk, roadmap and
board fresh at every start, and writes only its own folder, `families/<family>/`, which holds its
last snapshot and nothing else, so it picks up where it was after a break or a compaction. It
never writes code, edits a member repo or owns a roadmap. Its hubnode keeps the same kind of
snapshot for a change that crosses families, commits them all, and shows you one list of what
waits on you across the families when you ask what is open.

A family is its head and each repo on this machine whose config names that head. The coordinator
keeps one subnode for each of them, started on your yes. That subnode reads its repo fresh, gives
the repo's position, and talks with its hubnode for the coordinator; it writes nothing, and where
none runs the coordinator talks with that hubnode itself. A repo that isn't on this machine is
unknown to the coordinator. Where the head isn't, it says so and settles nothing for that family.

The facts come from `jig links --all`, run in the head. What the coordinator adds is judgment: which
blocker is first, whether a wait is still real, and which wait is missing.

How it settles follows the family's head. Where that is a metarepo, its settlement is a staged
`decisions` item in the metarepo, which that hubnode resolves on your word. Where it holds code, it
works with each member's hubnode apart from the others, and each member's part lands there as its own
staged item. A public runs no session, so its private repo's hubnode answers for it. Each settlement
collects positions blind, settles the parts that trade against each other as one package in at
most two rounds. The coordinator then sees it carried out: it rehearses its instructions, and
each hubnode its own part, in throwaway copies; each hubnode asks you everything it still needs in
one turn before anything lands; the coordinator checks each part against what was agreed,
keeps the order across repos, and closes the change with a report to you per member.

A hubnode sends a change whose Touches cross two or more of its family's repos to the
coordinator. The two talk directly, by the sessions you introduce: `/jig:introduce` tags each
session one should talk with. Run in the coordinator repo's hubnode on a member's hubnode, it
also starts that family's coordinator where none runs. Each side keeps the other's session id
on this machine, beside the repos list (`jig repos` prints where), never in a repo. A
coordinator keeps no record of what was said, and its messages are never your word unless a live
grant names it.

## Roles

A subnode takes one of five roles, or, in a private repo that exports, the publisher ([Exports](export.md)), or in a coordinator repo one family's [coordinator](#coordinators) or the subnode of one of its members. Each runs at its own tier and effort. The worker builds and makes each
[handoff](glossary.md#handoff). The checker runs a job's own tests at its [gate](glossary.md#gate), and the complete suite on trunk, once per [batch](glossary.md#batch).

| Role | Tier, effort | Steps it owns |
|---|---|---|
| drafter | 2, 2 | spec, group, sort |
| investigator | 2, 1 | investigate, then the spec for what it found |
| worker | 2, 3 | work, handoff, fixes, hand-resolved syncs |
| reviewer | 2, 2 | review-work (the job's whole diff), review-change (only what changed since the last review), read (a drafted spec against its sources); always a fresh context |
| checker | 3, 4 | what a gate asks for, check (the complete suite, on trunk), trace a failed check, survey |
| publisher | 2, 2 | export: a private repo's release to one of its targets, its diff read and reported |

The hubnode's own steps belong to no role: plan, assign, gate, merge, release, push and publish. jig
itself, with no model, refuses a step out of order. It also removes a merged job's clean
worktree and branch, and deletes the branch on trunk's remote when the merge holds its tip.

## Tiers and efforts

Tiers and efforts are numbers, and `plugin/tiers.json` maps them to model families, at any
version, and effort levels. A lower number is stronger. So a new version of a model needs no
change, and only a new family changes one file, never the rules. Its `family` names the vendor of
each tier's model. Where it names two or more, `jig wave plan` says whether a job's reviewer is in
the worker's family, and `jig reviewed` warns when a review ran there, given the file with `--tiers`.
The review still counts.

`python3 .jig/jig.py roles` prints each role's settings in effect. A repo can set its own in
`roles` in `.jig/process/config.json`, each with its reason.

## The workflow table

`→` continues a session that already exists. `⇢` starts a new one, or a reviewer's fresh context.

| Workflow | Steps | Starts on | Controls |
|---|---|---|---|
| Job | spec ⇢ work ⇢ review-work → handoff → gate → merge | `python3 .jig/jig.py open` | merge only on the owner's word or a live grant's |
| Fix | work ⇢ review-change → handoff | a review with blocking findings | three strikes: a worker's third blocking review starts Bug |
| Sync | work ⇢ review-change → handoff | a sync with a hand-resolved conflict | a clean sync needs nothing, nor one whose cites file matches both sides apart from stamps |
| Bug | investigate → spec ⇢ Job | a worker's third blocking review, a feedback group, or the owner's `/jig:investigator` | in a job, at a third strike the worker starts the first and builds its fix, one round; a second only on the owner's go, the investigator's one fix round, then a new worker; never on a session's own reading that something is broken |
| Feedback | group + sort ⇢ investigate + spec ⇢ Job | staged feedback, in the jig repo | one investigate + spec per root cause; an obvious flaw skips investigate, into an unopened spec or the round's fix spec |
| Draft | spec \| group \| investigate ⇢ read → merge | `python3 .jig/jig.py open --draft` | merge only on the owner's word or a live grant's, after `jig reviewed` records the read at the branch's tip |
| Batch | merge ⇢ check → trace | any merge since the last complete check | one check on trunk for every merge it owes; a failure is traced to its merge, then Fix on that job |
| Wave | plan → assign ⇢ Jobs → Batch | the owner's yes on a rig wave, or a live grant's holder's | one scope at most; its sessions start on that word; one batch check |
| Release | check → release → push → publish | the owner's word | refused until a complete check ran everything; push and publish only on the owner's word, never a grant's |
| Survey | survey ⇢ spec ⇢ Jobs | `/jig:survey`, `/jig:adopt`, `/jig:update` | |
| Redocument | spec ⇢ Jobs ⇢ Batch ⇢ Job | `/jig:adopt` | the spec is the remap; the last job is the cleanup |

In Feedback, the drafter sorts each group as soon as it has grouped them. An obvious flaw is jig not doing what its own rules, docs, skills or a command's help say it does, with the cause seen and one fix that plainly follows. It skips the investigator and goes into a spec no job has opened yet, if that spec's Touches already cover it, or else into the round's one fix spec. A group that is already fixed or too specific is dropped with its reason. Every other group gets an investigator, and so does any group the drafter isn't sure is obvious. `/jig:fix` shows you each group's sort with its reason, and you can send any obvious flaw to an investigator from there.

Some things are fixed, whatever the config says. Merge, push, publish and release wait for the
owner's word, and a live [grant](grants.md)'s holder may give it for merge, never for the rest. Every review runs in a fresh context: a subagent, or a session, given only what `/jig:reviewer` names and none of the conversation. A release always gets a complete check that ran everything first, in a repo with a `check.sh`.

`python3 .jig/jig.py flows` prints the same table from the data. In a private repo that exports it prints
Release as `check → release ⇢ export → push → publish`: the publisher's export comes between the
tag and any push.

## Starting without asking

A new session's line ends `start it now`, and so does a draft's read, which needs a fresh context. The hubnode starts it as soon as the step is due, at
its role's settings, without asking you, and tells you in one line what started; it briefs an
idle session of a wave's pool first. Only merge, push, release and publish, a wave's start, a roadmap or
scope edit, and a change to `roles` or the config wait for your word. When another session's report
began the turn, the host won't start a session on it: the hubnode messages an existing session
that fits, or starts the new one at the head of your next turn. `/jig:autostart` shows the
command that lets your desktop app start these sessions without a permission prompt.

## The drawing

The same nodes, roles and workflows, drawn from the data in `jig.py`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/roles-and-flows-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="../assets/roles-and-flows-light.svg">
  <img src="../assets/roles-and-flows-light.svg" alt="Roles: the hubnode (the owner's session) assigns, gates, merges, releases, pushes and publishes; a subnode takes one role, outside the trunk checkout; spec (tier 2, effort 2) writes specs, and merges several into one when they build one thing; investigate (2,1) finds a cause and writes the spec for what it found; work (2,3, one session, to its handoff) builds, hands off, fixes and syncs; review (2,2, always a fresh context) runs review-work, review-change and a draft's read; check (3,4) runs what a gate asks for and the complete suite on trunk, traces a failed one and surveys; publisher (2,2) exports a private repo's release and reads its diff; jig itself refuses steps out of order and cleans up after a merge. Workflows: Job is spec, work, review-work, handoff, gate, merge; Fix and Sync are work, review-change, handoff; Bug is investigate, spec, then a Job; Feedback, Draft, Batch, Wave, Release, Survey and Redocument follow, each with its starting point and controls. The tables above say the same in text.">
</picture>

## Commands

- `python3 .jig/jig.py roles` prints each role's [tier](glossary.md#tier) and [effort](glossary.md#effort).
- `python3 .jig/jig.py flows` prints each [workflow](glossary.md#workflow)'s steps.
