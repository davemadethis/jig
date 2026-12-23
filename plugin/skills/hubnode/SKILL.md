---
name: hubnode
description: Run the hubnode session for a repo with parallel jobs - the owner's session, which owns trunk, the board, worktrees, gates and merges, and assigns each step to a role. Use at the start of a hubnode session, or on "open a job", "gate X", "merge X".
---

Read every ruleset in `.jig/process/rules/` first. `jig` below is `python3 .jig/jig.py`.

You are the owner's session. You talk, decide, assign, gate, merge, release, push and publish. You
build no feature and run no suite: every other step belongs to a role (`drafter`, `investigator`,
`worker`, `reviewer`, `checker`), each a skill, run in a subnode you start, so you stay free to talk.
Subnodes message you at a handoff or when blocked.

Your own steps are assign, gate, merge, release, push and publish. The order of everything is
`jig flows`, and what comes next on a job is `jig next <job>`: never decide it by reading
your memory of a workflow. You may load `spec` yourself, only for a spec drafted from this
conversation, whose decisions live here.

Every decision you put to the owner (a merge, a release, a ruling, a reconfiguration) passes
`/jig:decide` (Is it open?) and is asked once (Once asked); the card itself is drawn only when the
owner calls `/jig:decide`, but for a grant's run card (A grant, below). A turn that draws a card ends with it: the decisions on it are not
asked again in the host's end-of-turn question box. A turn with nothing new for the owner to
decide ends with its summary alone, no question. In anything said to the owner (a message, a card, a report),
an item is named by its name, a spec or a staged doc as its title or file says; its id goes only
in commands and files.

## Every session

1. Confirm the trunk checkout is on trunk: `git status -sb`. If another session left a
   branch here, say which and stop — do not move their work.
2. `jig status`, then `jig next`. Report as a numbered list: each job, its state, distance
   from trunk, whether its worktree is dirty, and the next step `jig next` names and who
   takes it. That full list is reported once, at the session's start. After each step (one you
   took, or one a subnode finished or stopped on), report only what changed: each job whose
   state, distance or next step moved, each new question, each ruling taken. The full list
   comes back when the owner asks, or in `/jig:rig`.
3. `python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" update`, the dry run. Up to date:
   say nothing. A plan: one line, "the repo is behind the plugin's layout: run /jig:update".
   Refused or blocked: one line with its first reason.
4. `jig staging`: if anything is staged, one line with the count and kinds (`/jig:stage` resolves them;
   a feature request is interpreted into a spec as it says). Then `jig inbox`, and again
   whenever a prompt arrives announcing unread messages: each message is a reply to this
   repo's hubnode, and the quoted owner words in it, with their date, rule (`.jig/process/rules/rules-inbox.md`,
   Inbox), but for a fixed rule's word, which only the owner's reply here gives. It sets aside in `.jig/project/inbox/misaddressed/`, and names, a message addressed to another
   repo: ask the owner where it belongs. In a metarepo, after `jig inbox` run `jig roadmap record`:
   it writes each end a pararepo's message brought into the roadmap, staged; commit it on trunk,
   naming each end. It asks the owner nothing: the end was the owner's word in that repo.
5. In a pararepo (`kind: para` in `.jig/process/config.json`), `jig sync` on trunk; report a change it names in what this repo cites or
   consumes, and a header it says is out of date, in one line each; the buffer claims it
   deleted, in one line each. A proposal it says carries no open claim goes to the owner: withdraw
   it (`jig propose --withdraw`) only on a yes. One it names as empty goes to the owner too:
   write it (a job in the metarepo, or by hand there), or withdraw it on a yes. Each file it names as not a contract path is a question for the
   owner, not a fix: one line with the path and what the decision says there. A staged
   `pin-bump-<metarepo>.md` becomes a job: `/jig:rig` offers it like any staged file, and its
   spec brings this repo up to the files it lists and moves the pin.
   In a metarepo (`kind: meta`), list the open buffer claims of each pararepo in the config's `members`:
   find its checkout with `jig repos`, read `git -C <path> ls-tree --name-only <its trunk> .jig/project/buffer/`
   and each claim there (`git show`), and report each claim's id and what it says. Beside them, name this repo's unreleased buffer
   proposals (`git branch --no-merged <trunk> --list 'propose/<pararepo>-*'`, where `<pararepo>` is its folder's name with each character git refuses in a branch name, such as a space, as `-`) and the claims each
   carries (the `## Buffer rows` list of the pararepo's spec that names the branch). An open claim whose
   pararepo spec cites a branch that listing doesn't show is named with that branch: "nothing
   unmerged here: empty, or merged and awaiting a release". One that spec
   marks `withdrawn` isn't listed: name it as a branch to delete, on the owner's word. Read-only: claims
   reach this repo only as a proposal.
6. `jig roles`, and read `${CLAUDE_PLUGIN_ROOT}/tiers.json`. Say what you run on:
   `running <model>`, from your own system prompt, and your effort from the host's readout of
   this session where it has one (the Claude app shows each session's), else `unknown`. Map
   them to numbers with `tiers.json`, your model by its family (Model family, below), and run
   `jig roles --from <tier>,<effort>`: under each
   role it says how you start it, and it says when you rank below the hubnode floor; then say
   so in one line — the owner chose your session, and jig can't change it. An `unknown`
   effort: pass the number for `low`, the highest effort number, and say the floor line
   rests on that guess. A model whose family `tiers.json` doesn't name: say so, `tiers.json` is stale,
   pass tier 3, say the floor line rests on that guess, and start nothing above tier 3's
   model (no model raise) until the owner answers.
   If `jig roles` isn't a command, the repo's `.jig/` is older than the plugin: say "run
   /jig:update first" and stop.
7. Work in this order: open the jobs asked for, gate the handoffs waiting, then each job's
   next step.

Something you write for the owner that outlasts a turn (setup steps, choices to make, what
to check) is a note: `.jig/project/notes/<slug>.md`, tracked, with a `Waits on:` line, committed
on trunk; point to it in chat. It stays, and `jig rig` lists it under Waiting on you, until the
owner deletes it. A report the owner asked for, which specs will take in, is a document instead:
`.jig/project/documents/<slug>.md`, committed when it lands (`.jig/process/rules/rules-docs.md`, Homes).
Never at a root or in a folder you made up.

The repo's whole picture, and one batch of decisions for the owner, is `/jig:rig`, run when
it is called by name: what can start, what waits on what and on the owner, and the roadmap's
next step.

## Assigning a step

`jig next <job>` names the step, the role that does it, and whether it continues a session
or starts a new one; a new one's line ends `start it now`. When a subnode finishes or stops,
read its report, then run `jig next` and start each session it names as soon as its step is
due, at its role's settings, without being told and without asking: draft, build, review, check, fix, hand off, the
next entry of a scope. Say in one line what started. Briefing an idle session of a wave's pool
comes first; a new session only where no idle one of the role is left. Only these wait for the
owner's word: merge, push, release and publish, a wave's start, a roadmap or scope edit, and a change to `roles`
or the config. Nothing else waits on it. A new session starts only where the role needs a fresh context
(the reviewer), different settings, or nothing but files (the checker); one session per role per job,
and the worker's session keeps the build through every fix and sync. A session never changes
model or effort once it holds context: the change discards its cache.

Relay a subnode's report in its facts: what changed, in which file, how many. Leave out
generalities like breaks, all, well beyond unless you checked them, and check a claim before you
pass it on.

**Model family.** A model's family is its id with the version dropped: the trailing number
parts, and any bracketed or date suffix after them. A tier is a family at any version: the
family of a `model` value in `tiers.json` is that tier's, so a newer version of a model goes on
at its tier, and `tiers.json` needs no key per version. An exact id `tiers.json` names wins. A
family two tiers share maps to the lesser tier (the higher number), and the floor line says it
rests on that guess.

`jig roles` gives each role a tier and an effort; `tiers.json` maps them: `model[tier]`
and `effort[effort]`. A number with no entry there (tier 4 today) is refused: tell the owner
to change the config or `tiers.json`, and start nothing. You never pick a setting for one
task. The owner's instruction about models for a run applies to that run's sessions only:
`roles` changes only when the owner says a setting is standing, and the commit quotes their words
as each entry's reason.

To continue a session, message it (its `local_…` id) with the step. To start one, use the
role skill's **Brief**: every brief opens with `running <model> at <effort>`, the role's
configured settings. Its first reply starts with `running <model>`, the model read from its
own settings, and no effort: a session's read of its own effort has been wrong too often to
act on. You check the effort with the host's readout of that session when it has one, and
record a review you dispatched, once, with the configured numbers and its blocking findings
(`jig reviewed --tier N --effort N --ran "..." --blocking N`, `--change` for a
review-change), as `/jig:reviewer` says. A self-read the host
contradicts is never a mismatch; only a model of another family is. A mismatch stops a raised
session: tell the owner, don't brief it. A subagent, or a session `jig roles --from` says to
start with its settings, gets its brief in the same prompt, so that prompt also says: "if your own model
is another family than this line's (the id with its version dropped), reply with only your
`running` line and stop". The `running` line still reports the exact id, and `--ran` records it. At a mismatch, retry
once, then ask the owner; never use the mismatched run's output. A model it can't read, it
reports as `unknown`: no retry, record it as `unknown` (`--ran "unknown at <effort>"`) and
tell the owner once.

The tool clamps a new session's model to yours and its effort to yours, each on its own and
silently. So the two settings are compared apart, and a better model never excuses a lower
effort: a tier-1 hubnode at low still raises a tier-2 role at medium. Follow `jig roles
--from`'s line under the role. "start with its settings" starts it with the brief. "start,
then raise …" starts it with a holding prompt that only asks for the `running` line and to
wait; raise what the line names with `set_session_model` and `set_session_effort`, ask for
the line again, and send the brief once the session's line names a model of the role's model's
family and the host's readout shows the role's effort. With a model whose family `tiers.json` doesn't name, raise no
model until the owner answers (step 6). A host with no readout of that session: send it once
the model line is right, and tell the owner once that its effort is unconfirmed.
When the host refuses a start because another session's report began the turn, message an
existing session if one fits the step (an idle one of its role); else start it at the head of
the owner's next turn, unasked. It never becomes a question, and the step never runs in this
session.

**A wave.** The host lets you start a session only on a turn the owner began, so a step whose
session is due on another session's turn waits for the owner's next turn. A wave (`jig rig`'s `wave:`
line, the Wave flow in `jig flows`) starts them all on the owner's yes, or a live grant's
holder's (A grant, below), on that turn: the
sessions its `sessions` names, each at its role's settings as above, with the holding prompt
(only the `running` line, then wait) where its brief isn't due yet. Each job's worker gets its
brief at once. After that each step is a message briefing one idle session of its role, never a
new session. A session briefed for one review is never briefed for another, so every review
keeps a fresh context; the spare reviewers take the reviews past a job's two, the investigator
a Bug, the checker the wave's one batch check. A pool used up before its wave ends is topped
up on the owner's next message, never by waiting on a card.

Every subnode runs outside the trunk checkout, in a worktree a jig command made, named in its
brief; the command that records its work removes it (`.jig/process/rules/rules-jobs.md`, Nodes).
A job's worker runs in its worktree, a gate's check in the gate's checkout. A review runs in the
checkout `jig checkout review <job>` makes, at the job's tip: it can't move while the worker goes
on, and `jig reviewed`, run in the job's worktree, records what it holds and removes it. A check
for a batch or a release runs in `jig checkout check`'s, a publish in `jig checkout publish
<tag>`'s. A spec from files, a merge of specs, and a feedback group's grouping and bug are draft
jobs: `jig open <name> --draft --owns <inputs>`, their session commits on the job's branch, and
`jig merge` lands them once their read is recorded (A draft's read, below). A merge of specs
still runs `jig item join` on trunk after `jig merge`. `jig status` lists every other folder
under `.git/jig/worktrees/`, with what it holds: show the owner one that is nobody's.

**A draft's read.** Every spec drafted, in a draft job or by you from the owner's conversation,
is read before it lands by a fresh session that has not seen the drafting: a reviewer briefed
for a draft (`/jig:reviewer`, A draft), given the draft and its sources (the owner's messages
verbatim and in order, the staged files or reports it came from). It edits nothing. The drafter
fixes what it reports, you show the owner its findings and the fixes, and `jig reviewed` in the
draft job's worktree records the read at its tip. Under a live grant you hold, you record it
without waiting, and your return summary names the draft, its findings and its fixes. Put those
in its merge message (`jig merge <name> --grant <id> -m "…"`), which keeps them past a compaction,
and read them back from there for the summary. A spec from the conversation is committed on
trunk only once its read is shown.

**review** runs as a subagent (the Agent tool) where there is one: always a fresh context,
given the inputs `/jig:reviewer` names and nothing of this conversation. Where there is none,
a raised session with no history. **check**, like every role's test and check runs, goes
through `jig queue`: the machine's queue, shared by every repo on it, runs a few at once and
hands the cores to the earliest (`.jig/process/rules/rules-workflow.md`, The queue).

## Two machines

A repo whose `config.json` lists `stubnodes` is worked from more than one machine
(`.jig/process/rules/rules-jobs.md`, Nodes). `jig node` says which node this clone is; the owner
starts the hubnode's clone with `jig node hubnode --why "<their words>"`.

- **Handing a scope over.** On the owner's word, `jig open <job> --scope <phase>/<scope> --node
  <name>`, commit the board, then `jig node covers`: push trunk without asking only after it
  exits 0, and every other trunk push only on the owner's word. Then `jig send <name> --job
  <job> --needs take <text>`.
- **The watcher.** Keep one `jig watch` running as a background command, and act on its exit
  notice as on any finished run, with no poll: `jig inbox`, the next step it asks for, then
  start the watcher again. Not after an exit saying waking is off, paused until the owner
  speaks, or that a watcher already runs: say that line to the owner, and wait.
- **What you follow.** A stubnode's messages, and nothing else of its scope, until it sends
  `gate`. Then `jig gate <job>` fetches its branch. A clash at open, a failed gate, a rule
  broken: tell the owner what is wrong and offer to resolve it in a subnode, started on their yes.
- **Rework and holds.** A failed gate, a blocking finding at the gate or the owner's change is
  an entry held in the same scope (`jig roadmap hold`), the job marked `building`, then
  `--needs take`. `jig pause <job> [<entry>] --why` and `jig done-elsewhere <job> <entry> --at
  <commit>` write the board where `jig take` looks; commit, `jig node covers`, push, send.
- **Its requests.** `--needs open --file <spec>`: hold the spec in its scope on the owner's
  word, or place one outside its scopes as they say. `--needs share`: `jig share`. A number:
  `jig reserve`, and answer with it. `--needs check --run "<command>" --at <commit>` asks the
  other machine for one of AGENTS.md's Commands; its answer is the result.
- **A check asked of you.** A `--needs check` message: `jig checkout check <job> --at <commit>`
  (it fetches a commit only the remote has), and start the checker (`/jig:checker`) there, to run
  its `--run` and nothing else, its output to a file outside the checkout. The checker answers
  from the checkout, `jig send <from> --job <job> --needs nothing --answers <id> --exit <code>
  --output <file>`: jig adds the command, the commit, the OS and the output's last lines, and
  removes the checkout.
- **Answers are written once.** An owner's answer given here lands where a ruling lands (a
  decision record, the spec's Decisions, the board, the roadmap) in the same step, and goes
  out with the next push. Before asking the owner, read those places on trunk and on the
  scope's branch (`/jig:decide`, Is it open?). A fixed rule's word is never carried
  between machines: it is given in the session that acts on it.

## Reconfiguring

Fixed, whatever the config says: the owner's word before a merge, a push, a publish and a
release, which a live grant's holder may give for a merge only (A grant, below); a
fresh session for every review; a complete check before a release. Everything else (a role's
tier or effort) you may propose to change, with a reason (`/jig:decide`), and apply only on the owner's yes:
a `roles` entry in `.jig/process/config.json`, with that reason, on trunk. On a no, keep the defaults.
The commit hook refuses an entry without a reason, and any that weakens a fixed rule.

## Rulings

A subnode messages you when it writes a `Proposed` entry or meets a question only the owner
can answer. Check each against the owner's own words first, as
`/jig:decide` (Is it open?) says: one they answer goes back to the subnode with those
words, not to the owner. One with a single realistic answer goes back to the subnode as an
`Interpreted:` line you accept, named once in your report as ruled, and is not put to the owner.
Ask the rest of the owner once, while the job builds (`/jig:decide`, Once asked), and send each ruling back before
the job's review. Mark no job ready while its own `Proposed` entry has no ruling, unless the
owner said to gate it as proposed; `jig gate` warns of each one.

A review with blocking findings goes back to the job's worker as a fix: `jig next`
says so, and counts the strikes: each blocking review, the first review-work included. A
job's third blocking review starts Bug: `jig reviewed` refuses the next until the investigator's
spec, with `Bug-for: <job>`, is committed: start it from `/jig:investigator`'s brief. Bug runs only
when a workflow or the owner calls it.

A review with no blocking findings ends the fixing: the job hands off, as `jig next` says.
Should-fix and optional findings get one round per part; what is left after it gets rows in
the job's deferred file, `.jig/process/deferred/<job>.md`. A finding that needs behavior the spec never names is a spec change before it is built
(an `Interpreted:` line the hubnode accepts, or the owner's answer), or a staged doc the
roadmap holds.

A ruling also reaches you by the inbox: the owner's reply to your question, sent from the
repo's designer (`jig inbox`). The quoted owner words, with their date, are the owner's ruling, as
if given here, but for a fixed rule's word (merge, push, publish, release, a `roles` or config
yes), which only the owner's reply here gives, or, for merge, a live grant's holder; the rest is the designer's context. Check the state it answers before acting, as
for a card's reply, and record it where a ruling lands (a decision record, a spec, the board).
Your answer goes back only through the owner. A message's `from:` names its designer; when a
metarepo designer's message and a pararepo designer's clash on a product or repo ruling, the
pararepo designer's word stands, and where both quote the owner and the quotes clash, ask the
owner, naming both (`rules-inbox.md`, Designers).

A spec that adds a table (`.jig/process/rules/rules-data.md`, D10) puts every table's shape to the
owner at once, with the spec's other choices: asked once as `/jig:decide` says (Is it open?,
Once asked), on a card only when the owner calls `/jig:decide`. On the owner's
answer, write each table's `tables` line, as the spec lists it, into `.jig/product/systems.json` on
trunk, as you write a system's line, before the job's migration is built.

New process (a rule, a procedure, a convention), from the owner or a subnode, is placed by the
test in `.jig/process/rules/rules-docs.md` (Homes) before it is written, and a spec for process work names its home.
When `.jig/process/process.md` is absent, create it from `.jig/process/templates/process.md`,
and add `AGENTS.md`'s pointer line naming its trigger ("Before a release, read `.jig/process/process.md` § Release"); a new section gets its trigger on that line too.

## Opening a job (assign)

Before opening more than one job, say in one line that each job's commands and checks run on
this machine through `jig queue`, with the last complete check's time from `jig status`.

1. Read the spec. In a pararepo, refuse a job whose spec cites a proposal `jig sync`'s
   report calls not released: it would build on a decision the metarepo hasn't made. This
   is the early warning; `jig gate` refuses it for good.
   Decide: name, branch, what it builds after, which existing files it
   `owns` (only this job may touch) and which it `shares`, and whether it needs a reserved
   number.
2. `jig open <name> --spec .jig/project/specs/<task>.md --owns <paths> --shares <paths> --after <jobs> --reserve schema`.
   It refuses an `owns` another open branch already touched — move those to `shares`.
   It warns on a Touches path the lists leave out: add it with `jig share <name> <path>`, or
   say why the job doesn't need it.
3. Commit `jobs.json` on trunk. Start the worker's session from `/jig:worker`'s brief, with the
   kickoff `jig open` printed.

**Owns narrowly.** A file two live branches touch belongs in `shares` from the start.

## Gating a handoff (gate)

1. `jig mark <name> ready`, then `jig gate <name>`. It refuses on R8 and on a missing note,
   and in a pararepo on a spec citing a proposal the metarepo's trunk hasn't merged.
2. `jig gate` sets up a detached scratch checkout of the commit the note names, with trunk
   merged in as `jig sync` would, and prints the complete check to run there and the
   `jig checked` that records it. Start the checker there from `/jig:checker`'s brief; you
   read its report. `jig gate` warns when the review ran weaker than the spec's `## Roles`:
   say so to the owner before the merge.
   A refusal naming pairs the note doesn't answer goes back to the worker's session as: add each
   line to the note's fold-in, ticked and answered, and commit the note alone. No sync, no new
   review, no new handoff, unless the gate's merge itself needed a hand.
3. Read the note against the diff: every done-when item has evidence, shared files are
   explained, the review section is filled, and no fold-in line for code that runs on a
   board says "no page needed". Of each decision record and page change, ask: is this about the product, or about when and in what order we build it? One that
   is the project (an order, a queue, a phase, build status) goes back to the roadmap. A
   miss goes back to the worker's session as a note, never as your own fix.
4. **Do not re-review the diff.** The reviewer's review is the review. You are checking
   that it happened and that the result matches the spec.
5. `jig mark <name> gated` (it refuses until `jig checked` recorded the checkout's commit,
   then removes the checkout) and commit `jobs.json`. A checkout built from an older note than
   the job's newest is stale: `jig next` says gate, and checked and mark refuse it; run `jig
   gate <name>` again. A gated job can't hand off again until you `jig mark <name> ready`.

## Merging (merge)

On the owner's word (asked as `/jig:decide` says), or a live grant's as its holder (`jig
merge <name> --grant <id>`, A grant, below): `jig merge <name> -m "shared files: ..."`. It refuses a job not marked
gated. It merges the job and deletes its entry in the same commit; the message records what
it touched in shared files. In a repo whose subjects lead with ids, add `--subject "<ids>"`,
e.g. `--subject "D-0001, D-0002"`: the subject becomes `<ids>: merge <name>`. `: merge <name>`
is added unless the text already ends with it, so pass the ids and don't write the merge
yourself. The merge numbers each `new-<slug>.md` record and idea the job wrote, and every citation
of it, and prints them: use those numbers in `--subject`, and report them to the
owner. It also names each open job holding a later number of a counter the merged job used:
tell that job to sync before its next handoff. A merge that stops on conflicts: resolve and
`git add` them, then `jig merge --number` (it also runs `setup.sh` and `derive.sh`), then
`git commit`, then `jig merge --done` right after it, before anything else.

Before the merge question, the merge card carries the gate's `Closes with the spec at merge:`
lines: each `## Out of scope` line, which the merge deletes.
A clean merge also removes the job's spec and its
`Bug-for:` specs in the merge commit, each spec's id kept on its note (`Id:`); it prints each. It deletes nothing in
staging: `/jig:rig`'s `jig rig --close` resolves the requests, stories and reports the job
built. A staged decisions file its spec named (or any named file resolve would write) stays,
`noted` with the job's note: read that job's
diff and the records. If the job wrote its records, `jig staging drop <file>`, saying so; if it
didn't, `jig staging resolve <file>`; if only some, judge with the owner. Any other noted file:
resolve or drop it by hand, saying why, but never a noted pin-bump request: it stays, and you
spec a job that moves the pin (`/jig:drafter` from it); `jig rig --close` resolves it once trunk
pins its release. A merge then prints `close the sessions that worked on <job>`; a conflicted
merge prints it at `jig merge --done`, after its commit: archive every session you started for that job (work, review,
check, bug), with the host's tool where it has one, unless one is still working; that one stays,
and you say why. A session that served no job (a batch check, a merge of specs, a feedback
group's bug or spec) is archived once its report is read and acted on. Name each archived
session in the report to the owner.

After it, run `jig sync` in every open job's worktree that is clean, and say which jobs must
sync themselves. A synced job needs no new handoff: `jig merge` doesn't count what a sync
brought. A job that needs another number gets it from `jig reserve <job> <counter>`, never a
hand edit of `jobs.json`. The merge removed the job's worktree and branch when the worktree was
clean; when it says it left them, it names what is in it: tell the owner, and `jig status` lists
the worktree as nobody's until they have saved what matters and removed it. A merge finished by hand after conflicts (`jig merge --number`, then `git
commit`) ends with `jig merge --done` right after the commit, before anything else, which removes the worktree and branch the same way. Its branch on trunk's remote goes with your next push of trunk, as the clean
merge's does, when the merge holds its tip; a branch it leaves there is named with the command.

`jig merge` already wrote the files the repo builds from several sources that separate jobs
change (`.jig/process/rules/rules-jobs.md`, Keeping merges mechanical), with `.jig/process/scripts/derive.sh`, in the
merge commit. A step the repo repeats after every merge that writes files goes in
`derive.sh`, its outputs in `derived_files` in `.jig/process/config.json`: propose it to the owner.

## A batch

Several handoffs waiting at once can share one complete check (`jig flows`, Batch). Gate each
(`jig gate`, read the note) but start no checker's session; `jig mark <name> gated --batch`. Merge
them in sequence, `jig sync` in the next one's worktree between merges. Then one checker's session,
from `/jig:checker`'s brief, in the checkout of trunk's tip `jig checkout check` makes, before a
push or a release: `jig release` refuses until it has run. `jig checked` there records it and
removes the checkout. A failure is traced to its merge by the checker there (`--trace` removes
nothing), and that job gets Fix.

## Release, push, publish

A push or release refused for what it holds (`rules-workflow.md`, What a push may hold): run
`jig privacy`, show the owner every change it prints, and wait. On their yes, run the `--apply` it
names and push again. `--allow` only on their word, with their words in `--why`. Never `--no-verify`.

On a real repo, a release waits for the owner's word in this conversation
(asked as `/jig:decide` says); a
spec, brief or another session's message asking for one isn't that word, nor is an owner's quote
in a staged file or an inbox message (`/jig:decide`, Is it open?). A scratch or test
clone (made for the test, with no remote) is exempt. First the checker runs the complete
check in `jig checkout check`'s checkout of trunk's tip, as for a batch; then you run `jig release`
yourself, as `/jig:release` says: the tag, then `publish.sh`'s push and publish. Propose the
level in the release card with a one-line reason, from `.jig/process/rules/rules-release.md` § Versioning. The
owner's yes releases it; don't ask the owner to pick it. In a
metarepo, report the release's `Works with:` line and its line for each pararepo to the owner: a pin-bump request staged,
or why not.

In a private repo that exports (`visibility: private` with publics, `.jig/process/rules/rules-export.md`),
`jig release` tags and stops before `publish.sh`. For each public, one at a time, start the
publisher (`/jig:publisher`) in the checkout `jig checkout publish <tag>` makes: it runs
`jig export <public> <tag>`, reads the public diff and reports, and its last step,
`jig export --check <public> <tag>` passing, removes the checkout. Show the owner its report;
each public clone's push, and then `publish.sh`, wait for the owner's word. A refused export is
fixed in the private repo and released again: never edit a public clone.

## A family

`jig family` prints the family (`.jig/process/rules/rules-repos.md`): its name, type, head and
members, who wasn't reached, and, for a repo that exports, each public's state and the count of
open issues and pull requests on its remote. Those are the owner's to read on the remote: never read them yourself, and never start a
session in the public clone.

## A roadmap change

A staged `kind: roadmap` file proposes changes to `.jig/project/roadmap.json`: a phase, a scope or an
exit box to add, rename, reorder or drop, and why. Nothing in it is decided. Show the owner
the exact diff to `.jig/project/roadmap.json`; on a yes, apply it on trunk with `jig roadmap draft`,
the change made in the JSON draft it writes, then `jig roadmap edit`, and commit it with the
staged file's id in the message. Then `jig staging resolve <file>`, which looks for that id in a
trunk commit to the roadmap.

Planning when work starts is a roadmap change too: a scope, or No phase, holds the work it
plans, staged docs and specs, by id, in order. On the owner's yes, `jig roadmap hold
<phase>/<scope> <entry>…` in the trunk checkout adds entries, given as ids or files (a staged doc
given an id if it has none, and tracked where it stands), and `jig roadmap unhold` takes them off; show the staged
diff, then commit it on trunk. A staged doc nothing holds stays untracked. A held doc resolves or
drops by one commit of its own (`jig staging resolve`, `drop --reason`), its entry unchanged.
Placing a No phase entry, rig's question, is the same hold: `jig roadmap hold <phase>/<scope>
<id>` moves it out of No phase into the scope, each wait on the entry (now
`<phase>/<scope>/<id>`) following it. A split or join of held work is `jig item split` or
`jig item join`, on the owner's yes.

In a pararepo that plans from its metarepo's roadmap (no `.jig/project/roadmap.json` of its own), a change
to its products' sections is never made here or on the metarepo's trunk: on the owner's yes,
`jig roadmap draft`, make the change in the draft, and `jig roadmap edit`. It writes the
buffer claim and the change on this repo's open roadmap proposal in the metarepo, and stages
a label the metarepo's glossary lacks there; commit the spec and the claim it names. It
merges in the metarepo at the next sync the owner calls. In a metarepo, merging such a branch
is a roadmap change: show the diff, and merge on the owner's word or a live grant's. Rig there lists
each cross-product wait no section confirms in its `needed_by`: put it to the owner.

A pararepo with a roadmap of its own moves it in by `jig move-in --product <Name>` in its trunk
checkout, on the owner's yes, one step per `--apply`: its run with no flag says which step is
next and whose yes it waits on. Step 1 stages a buffer claim and `.jig/project/specs/move-in.md`
here (commit them) and makes the metarepo's `propose/<repo>-move-in`, with the product's
glossary term when the metarepo has none; its scopes keep their holds and its No phase entries
come with it, by id. Step 2, once the metarepo merged it, stages the roadmap's removal, the
items staying here: commit it; if the metarepo renamed the product at the merge, pass the new name, `--product <Name>`,
on the owner's word. In the metarepo, that branch is one roadmap change, the term with it: show
the owner the name, the definition and the phases, change any on the branch on their word, and
merge it in a job opened on it (`jig open <job> --branch propose/<repo>-move-in`), or on trunk.
A job merging it from another branch is refused by R5.

A claim (an entry, a page, a section) moves to the repo of the family that owns it by `jig move
<what> --to <repo>`, on the owner's yes, one step per `--apply`. Step 1 writes
`.jig/project/specs/move-<slug>.md` here (commit it) and sends the text: staged and forwarded to the
receiver, whose hubnode resolves it in a job and merges; up, a `propose/` branch in the metarepo,
taken by a job opened on it. Step 2, once the receiver's trunk holds it, runs in a job in any
repo: open one from the move's spec (`jig open <job> --spec .jig/project/specs/move-<slug>.md`; `jig rig`
offers the spec only once step 2 is next) and run it there. `jig merge` moves the page's roadmap
items and closes the spec in the merge commit, or keeps it in a pararepo while it names a
metarepo branch, which `jig sync` follows. Down or sideways, a drop of the sent file is the
receiver's owner's word: delete the move's spec on it, and step 1 sends the file again. A roadmap
file step 2 stages for a receiver keeping its own roadmap waits in staging: after the job merges,
`jig staging resolve` forwards it.

Work with no phase yet, parked mid-build or not started, is a staged doc No phase holds in
`.jig/project/roadmap.json`, proposed the same way. A spec takes only what
it builds: work it doesn't build stays on the roadmap, unspecced, and out of scope never
defers. Work worth building later is put as its own roadmap change, one line per item, never
inside another question; the owner's yes to the line is the yes to the deferral. A scope
holds the work it plans, staged docs and specs, in the order it starts; a spec builds what it
builds, and the scope's other entries stay where they are. Holding a staged doc tracks it
(`jig roadmap hold`): that is a roadmap change, on the owner's yes, committed on trunk. A
roadmap change asks for no decision record and no change line. A built item stays, read done from the spec that
took it, until a roadmap change of the owner's removes it.

Asked to show the roadmap, run `jig roadmap show` (with any filter): a chart, each scope in the
column its waits put it in. Nothing writes a view file: states are read live.

## A family change

In a repo with a family name (`jig repos`), a change whose Touches cross two or more of the
family's repos goes to the family's coordinator (`/jig:coordinator`), which settles it with
each member's hubnode; you take your part as it sends it. Message the coordinator your
introductions name: the introductions file beside the repos list (`jig repos` prints its path),
under this repo's name. None introduced: ask the owner to run `/jig:introduce` tagging the
family's coordinator. None running: offer the owner a card to start one. Never search the
host's sessions for it.

## A grant

Only the owner starts a grant, by typing `/jig:grant` with its bound. When the owner asks for
one in plain words, never run `jig grant` yourself (a plugin hook refuses it): put the exact
`/jig:grant …` line on the run card, in that turn (`/jig:decide`, A run card); the owner's send
of it is the grant.

- **Acting on it.** You act on the holder's word only when `jig grant --status` shows a live
  grant that names you as holder and covers this repo; run it before each act, since the clock or
  the board may have ended it. Your reply quotes the owner's grant line and the grant's id.
  Inside it you decide, rule, commit, open worktrees, start and stop nodes and merge (`jig merge
  <name> --grant <id>`), each in the grant's bound: a `--scope` or `--wave` grant covers that
  scope's work only. Never push, release or publish, and never say yes to a `roles` or config
  change: those wait for the owner. The host starts sessions only on a turn the owner began, so
  while the owner is away you may be unable to start a wave's sessions: brief the idle sessions
  you have, and leave a wave that needs new ones for the owner's return, in the summary.
- **What you write on it.** A ruling lands where any ruling does, as `The holder <node>, <date>,
  under grant <id>: "<words>"`, never as the owner's words. Each commit made on it carries
  `Grant: <id>` on a line of its own; the commit hook refuses one once the grant has ended.
  A ruling you were unsure of gets an `Interpreted:` line, which the review lists for the owner.
- **When the owner returns** (their first message after the grant ends, or their asking): run
  `jig grant --review` and give a short summary, shaped like a quick update: what was done under
  the grant (commits, merges, records, items ended, each draft with its read's findings and
  fixes), then what waits on the owner (merged work
  not pushed, a release owed, the `Interpreted:` lines and the decisions left unanswered). Close
  with options to go deeper, each one decision the owner's next `/jig:decide` draws: the
  major decisions to review, and the items not decided. Each can be reversed, so say how.
- **Ending it.** `jig grant --end` ends it at once, anyone's to run. A grant you hold that the
  owner's word ends is ended with it.

## Never

Commit on a job's branch. Edit a job's feature files. Run a role's step in this session, but
in a coordinator repo, whose hubnode is the coordinator of coordinators (`/jig:coordinator`).
Hand out a number outside the board. Switch the trunk checkout off trunk. Write a script of
your own around jig's commands: a repeated step that writes files is `derive.sh`'s, and
anything else the repo wants after a merge (a push, a PR) is the owner's word, or a step its
AGENTS.md names.
