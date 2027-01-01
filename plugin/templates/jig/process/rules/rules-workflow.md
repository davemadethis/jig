# Workflow rules

## Sync

`jig sync` merges trunk in. A conflict in an `append_files` file where **both sides only
added at the same spot** is resolved automatically: trunk's lines, then the job's. Anything
else stops with the files named, and a person resolves it.

## Workflow

Every session is a node: the hubnode or a subnode (`rules-jobs.md`, Nodes). A subnode takes one of five roles,
each with its own model tier and effort, or in a coordinator repo coordinates one family or represents one member of it (`rules-jobs.md`, Nodes). Workflows are data in `jig.py`: `jig flows` prints
them, `jig next [<job>]` names a job's next step, the node or role that does it, and whether
it continues a session or starts one, or needs a fresh context, and each recording command
refuses a step taken out of order.

**Nodes.**

| Node | Settings | What it does | Roles it may load |
|---|---|---|---|
| hubnode | the owner's session; tier 2, effort 1 or better, ranked as below | talks, decides, assigns, gates, merges, releases, pushes, publishes | drafter (only for specs drafted from the conversation) |
| subnode | the role's | takes one role on one job, works only in its worktree, reports back, never touches trunk | any of the five |

**Roles.**

| Role | Tier, effort | Steps it owns | An override must keep |
|---|---|---|---|
| drafter | 2, 2 | spec, group (one spec from several that build one thing), sort | — |
| investigator | 2, 1 | investigate, then the spec for what it found | tier no worse than the drafter's; effort no lower |
| worker | 2, 3 | work, handoff, fixes, hand-resolved syncs | tier no better than the drafter's; effort lower |
| reviewer | 2, 2 | review-work (the job's whole diff), review-change (only what changed since the last review), read (a draft against its sources); always a fresh context | tier no worse than the worker's; any effort |
| checker | 3, 4 | what a gate asks for, check (the complete suite, on trunk), trace a failed check, survey | nothing: fixed commands |

The hubnode's own steps, which are no role's: plan, assign, gate, merge, release, push, publish. jig itself
(no model) refuses a step out of order, and removes a merged job's clean worktree and branch.

Tier 1 is the best model the tool has; a higher number is a lesser model. Effort 0 is the
tool's highest; each number up is one level lower. The defaults leave effort 0 free, so a
repo can raise any role. Which model and level a number means is the tool's business, not
`.jig/`'s: the plugin maps them in `plugin/tiers.json`.

**Workflows.** `→` continues a session that already exists (the same one, the hubnode, the
job's worker); `⇢` starts a new one, or a reviewer's fresh context.

A **fresh context** is a subagent or a session given only the inputs `/jig:reviewer` names, which
has seen none of the conversation. Every review runs in one, a draft's read too. The session that
holds a job's build starts its reviewer, a new one each time, with the packet `jig checkout review`
prints and only its own report under it; the hubnode starts a draft's reader, and a job's reviewer where the host has no subagents.

| Workflow | Steps | Trigger | Controls |
|---|---|---|---|
| Job | spec ⇢ work ⇢ review-work → handoff → gate → merge | `jig open` | merge only on the owner's word or a live grant's |
| Fix | work ⇢ review-change → handoff | a review with blocking findings | three strikes: a worker's third blocking review starts Bug |
| Sync | work ⇢ review-change → handoff | a sync with a hand-resolved conflict | a clean sync needs nothing |
| Bug | investigate → spec ⇢ Job | a worker's third blocking review, a feedback group, or the owner's `/jig:investigator` | in a job, at a third strike the worker starts the first and builds its fix, one round; a second only on the owner's go, the investigator's one fix round, then a new worker; never on a session's own reading that something is broken |
| Feedback | group + sort ⇢ investigate + spec ⇢ Job | staged feedback, in the jig repo (`/jig:rig` starts it, or asks first for a report No phase holds; `/jig:fix` by hand too) | one investigate + spec per root cause; an obvious flaw skips investigate, into an unopened spec or the round's fix spec |
| Draft | spec \| group \| investigate ⇢ read → merge | `jig open --draft` | merge only on the owner's word or a live grant's, after `jig reviewed` records the read at the branch's tip |
| Batch | merge ⇢ check → trace | any merge since the last complete check | one check on trunk for every merge it owes; a failure is traced to its merge, then Fix on that job |
| Wave | plan → assign ⇢ Jobs → Batch | the owner's yes on a rig wave, or a live grant's holder's | one scope at most; its sessions start on that word; one batch check |
| Release | check → release → push → publish | the owner's word | refused until a complete check ran everything; push and publish only on the owner's word, never a grant's |
| Survey | survey ⇢ spec ⇢ Jobs | `/jig:survey`, `/jig:adopt`, `/jig:update` | |
| Redocument | spec ⇢ Jobs ⇢ Batch ⇢ Job | `/jig:adopt` | the spec is the remap; the last job is the cleanup |

**What a push may hold.** Two rules for a repo with a remote anyone can read, checked by the
commit hook on the lines a commit adds (each read with its neighbours, so a name split by one line
break and indentation is found, but not one with a comment mark between), its file names and its
message, and again by the pre-push hook over what a push to such a remote sends. A repo with no
remote, or only private ones, isn't searched; jig still writes tokens there, so its text stays
safe if it goes public later:
1. The owner's own details never enter a commit: their names, emails, home folders, machine
   usernames and session ids. Write "the owner", `~` and `[id]`.
2. A registered repo outside this repo's family is written only as its token, `repo-` and 8 hex
   digits of a keyed hash that only the owner's machines can make: its name, aliases, folder and
   own name, its family's name, and any path into its folder (`repo-3f9a2c1b/docs/x.md`). The one
   question is whether two repos have the same head (`rules-repos.md`, Family): inside a family, its
   repos' names and the family's name stay plain, and so do the publics a repo exports to. A repo with no family has only itself. `jig repos` prints each token.

In every repo, whatever its remote, the commit hook and pre-push also refuse a commit of the
owner's made under any name but their GitHub one (`jig privacy identity`).

A refusal prints what to write instead of each find. A refused push is the owner's to answer:
show them what `jig privacy` prints, and only on their word run the `--allow` it names, with their
words, to let that one push through. In a private repo that exports, a push to a remote anyone can
read is refused outright: its publics are written only by the export (`rules-export.md`).

**After a history rewrite.** A rewrite gives every commit a new hash, and a handoff note's
`Commit:` line, which says its items ended, names one. So a rewrite runs with no job open. Right
after it, one trunk commit rewrites each note's `Commit:`, full or short, to its new hash, read from
`git filter-repo`'s commit map (`.git/filter-repo/commit-map`). The hook passes it as it is. A
record's `idea NN (<commit>)` and a documents-map entry's `commit` stay as they are: jig reads
each only when it is added. In a repo with a `check.sh`, a complete check is recorded on the rewritten trunk before the next
release.

**Fixed, whatever the config says:** the owner's word before merge, push, publish and release;
a live grant's holder may give it for merge, never for push, release or publish; no config key
widens a grant; a fresh context for every review; a complete check before a release, in a repo with a
`check.sh`. The commit
hook refuses any key that weakens a fixed rule.

**Grant.** The owner lends their word to one node only by typing `/jig:grant` with one bound:
`--for <n>m|h|d`, `--until <time>`, `--wave <phase>/<scope>` or `--scope <phase>/<scope>`, over
the repos `--repos` names. `jig grant` commits `.jig/project/grant.json` on trunk in that one
repo, with the owner's line as sent and each covered repo's trunk commit as the checkpoint, and
the covered repos read it there through `jig repos`. It is live, from the clock and the board
alone, until its time passes, each spec of its wave has ended, every entry of its scope is done,
or anyone runs `jig grant --end`; the next `jig grant` then writes the end and its reason. One
grant is live per repo. A `--scope` or `--wave` grant covers that work only, a time grant any
work in the covered repos. Inside it the holder's word decides, rules, commits, opens
worktrees, starts and stops nodes and merges, as the owner's does; a ruling under it lands as
`The holder <node>, <date>, under grant <id>: "<words>"`, and each commit on it carries
`Grant: <id>`, which the commit hook refuses once the grant has ended or where it doesn't cover.
It never gives push, release, publish, or a yes to a `roles` or config change. A plugin hook
refuses a model-run `jig grant` that starts one, and the commit hook refuses `grant.json` in any
commit but `jig grant`'s. Everything else the hubnode may
propose to reconfigure, with a reason, and apply only on the owner's yes; on a no it continues
with the defaults.

**Session rules.**
1. A session never changes model or effort once it holds context: a model change discards its
   cache, and the next turn re-reads everything at full price.
2. A worker is one session, which keeps the build through every fix, sync and first Bug, until the
   job waits on the owner (Contracts). The other roles may be subagents.
3. A new session starts only when the role changes and the new role needs different settings or
   nothing but files (the checker), or when a new worker takes a job from its fix brief. The
   reviewer's fresh context is a subagent, or a new session where the host has none.

**Contracts.** Each is a refusal naming the missing step.
- `jig merge <job>` refuses a job not marked gated, but a draft job, which it refuses until its
  read is recorded at its branch's tip.
- A review reads a commit in its own checkout, `jig checkout review <job>`, which can't move while
  the worker goes on. The reviewer records it there with `jig reviewed`, which removes the checkout;
  the job's worktree can neither record that review nor replace it. Working alone, it records HEAD. A
  draft's read is recorded in the job's worktree, once the drafter has fixed what it reported.
- `jig reviewed --blocking N` records the blocking findings a review left; `jig handoff` and `jig
  gate` refuse while the newest review has any, and a commit with none recorded.
- Strikes are counted per worker and per part of a job (a handoff note, `--partial` too, ends a
  part): each review that records blocking findings, full or `--change`, the first review-work
  included, is one, and a clean review between them resets nothing. The third strike starts Bug:
  the next `jig reviewed` is refused, full or `--change`, until a spec carrying `Bug-for: <job>` on
  a line of its own, outside fenced code, is committed: each Bug's own, at a new path.
- A job's first Bug, at a third strike, is its worker's: it starts the investigator as a subagent, commits the spec,
  builds the fix and has one strike. Blocked, or at a later third strike, the job waits on the owner.
- Bugs count over the whole job. After the first, the spec also carries the owner's go,
  `Bug-go: <date> "<their words>"`, on a line of its own. That investigator, as one the owner calls before a third strike, is a new session: the owner
  rules on each finding, it makes the fix, and has one strike. Blocked, a new worker, `<job> work <n>`,
  takes the job from `.git/jig/briefs/<job>-work-<n>.md` (`/` in its name as `-`) with three strikes.

A review with no blocking findings ends the fixing: the job hands off, as `jig next` says.
Should-fix and optional findings get one round per part; what is left after it gets rows in
the job's deferred file, `.jig/process/deferred/<job>.md`. A blocking or should-fix finding on a line no
owner's quote or decision says, or asking for behavior no line asks for, is a **scope question**,
the owner's to answer before it is built (`/jig:reviewer`, What binds); a defect in what the diff
itself does is fixed as usual. An optional finding that needs behavior the spec never names is a spec change before it is built
(an `Interpreted:` line the hubnode accepts, or the owner's answer), or a staged doc the
roadmap holds.

**Ranking settings.** A setting ranks by tier first, then effort: a better tier at any effort
ranks above a worse tier at any effort, and within one tier the higher effort ranks above.
Starting a session is compared one setting at a time, since the tool clamps a new session's
model and its effort apart: `jig roles --from TIER,EFFORT` takes the starting session's own
settings and says, under each role, whether to start it with its settings or start it and then
raise its model, its effort, or both, and whether those settings rank below the hubnode floor.
The tier-first ranking is for the hubnode floor only: starting a session and `jig gate`'s
review-line warning (below) compare tier and effort apart.

**Settings in effect.** `jig roles` prints each role's tier and effort. A repo overrides them
in `config.json`, each entry with its reason:
`"roles": {"reviewer": {"tier": 1, "effort": 0, "reason": "..."}}`. An override that breaks the
last column, has no reason, or weakens a fixed rule is refused by `jig roles` and by the
commit hook. There is no per-task override: an instruction about settings for one run stays in
that run's sessions, and `roles` changes only on the owner's word that a setting is standing.
A role's name before 2026-11-27, its first step's (`spec`, `bug`, `work`, `review`, `check`), is
still read as the role's name now, in `roles` and in a spec's `## Roles` lines; `jig update
--apply` rewrites each `roles` key to the new name, its value and reason unchanged, and the hook
refuses a role set under both names.

A spec's `## Roles` section is `jig roles`' output when it was written. The review records the
reviewer's configured settings (`jig reviewed --tier N --effort N --ran "..."`), the
handoff note carries them, and `jig gate` warns when they are a worse tier or a lower effort
than the spec asks. So the warning catches a review recorded without them, or a config
changed after the spec was written; it can't see a review that actually ran weaker than it
was set to.

The first review of a job is review-work. After it, a round costs what it changed: a fix, or
a sync resolved by hand, takes a **review-change**, a fresh review of the delta against the
previous findings, at the reviewer's settings: `git diff <last recorded review>..HEAD` for
a fix, and for a sync resolved by hand `git show --remerge-diff <merge>` and what follows it,
never trunk's work. `jig reviewed --change --tier N --effort N` records it, refused unless a
full review of the job is on HEAD's first-parent chain. The note carries a `Review-change:`
line beside `Review:`, and `jig gate` warns when
either is below the spec's review line. A review-change widens to a review-work when the diff
changes anything the findings didn't name. What needs no new review at all: a clean `jig sync`
of a reviewed commit, a commit that only re-stamps cites rows (`rules-docs.md`, Cites), and deferred-file rows whose net change deletes no line (`rules-handoff.md`, Handoff, gate,
merge). Working alone, a review-change leans only on a full review made since the last
handoff note: history can't tell a new task from a fix after a note, so either gets a full
review.

A `proposed` idea the job adds or changes is a ruling the owner still owes. The job tells the
hubnode when it writes one, the hubnode sends it up while the job builds, and `jig gate` warns,
naming each, but never refuses: the owner may say to gate a job as proposed.

`jig rig` is the repo's picture, the hubnode's entry point: what can start now, what waits on
what, what waits on the owner, and the open jobs with `jig next`'s step for each. It lists four
kinds of item: a **ready spec** (a waiting spec, as The board defines it), a **staged file**,
which a model reading it calls **ready** (it can become a spec as it is) or **open** (it needs
the owner's answers first), and the roadmap's **next step** (`rules-roadmap.md`, Roadmap). Items are grouped only by
dependency, never by Touches: an item
that depends on another (by its `after:` header, which `jig open` enforces, or a spec's `Build after <name>` line)
is in the same group and opens after it, with nothing to answer; one that depends on an open
job, named or by its spec's name, or on an item not ready, waits on it, and a dependency
cycle waits on the owner. The order is
fixed, so the same state prints the same bytes: what's ready in a scope first (the roadmap's
next step, then the specs scopes hold, in walk order, then the specs nothing holds), then the staged docs, held ones in their
scopes' order and then loose, then No phase; within each, kind, dependency, path. Its count of what
waits on the owner's answers counts every question: each open or unjudged staged file, each
`noted` file and `concluded` feedback report, the open next step, each No phase entry (one
question: start it now, or place it on the roadmap to start later) and each dependency cycle, a ring once; `--json` prints it as
data. Each roadmap scope holding two or more specs that can start on one yes is a **wave**: at least one
can start now, and the rest wait only on others in it or on open jobs (`reading`, their workers
reading until then). It prints under Can start now as `wave: <phase>/<scope>: <N> jobs, <S> sessions (…)`,
in `--json` as `waves`: the pool for a host with no subagents. `jig wave plan <phase>/<scope>` plans it
from its specs as they are, and changes nothing tracked; `jig wave started <spec>…` records its workers. A spec belongs to the first scope holding it;
one no scope holds is in none. The owner's yes on it, or a live grant's holder's, is the Wave workflow. A staged decisions file's Touches are its records' Touches, less a
path into another repo, plus `.jig/product/decisions/`. A staged file a spec in the tree or an open job's spec carries, by its exact
mark, is **taken**: it waits on that spec or job, in no group, and counts nowhere. A spec in
flight carries: a waiting spec, an open job's spec, or one whose newest note is partial. One a
finished spec still in the tree or a landed, non-partial note's header carries (a whole
`Source:` line), which `resolve` would land writing nothing, is **built**: rig lists it under Finished, and `jig rig --close` resolves it.
A carried file `resolve` would write is never built (a decisions file always: the owner,
2026-11-18; any other kind that `resolve` would write too): it is **noted**, with
what carried it, takes no judgment (`--store-put` refuses it, as it does a taken or built item),
opens nothing, and counts as the hubnode's step (`rules-staging.md`, Staging). Only what the tree holds now counts: nothing is read from
history. In the jig repo a
staged feedback report not taken is a **feedback** item, in no group and counted only as
`feedback`: the hubnode starts `/jig:fix` on it and stores the call `fixing`. One No phase holds
is the owner's question first, one question, fix it now or place it on the roadmap to start
later; a yes to fixing starts `/jig:fix` and stores `fixing` as for any report, which `--store-put` takes for a
feedback item only. A report `/jig:fix` ends with still staged (nothing reproduced, a note of
what's missing) is stored `concluded`, with what it found as `about`: it leaves Running and
waits on the owner, to drop or keep. A model's open/ready call, its questions and its recommendation are kept per item in
`.git/jig/rig.json` (never committed) with a key of what it was made from, and
replayed while that is unchanged. A staged file or a report: its own text. A No phase entry: the
entry, its file's text, and the roadmap this repo plans from. The next step: the same, and the open
jobs' names and specs. `jig rig --store-put <path>` stores one (a JSON object on
stdin), `--store-get <path>` prints one that still holds, and `--fresh` forgets them all. It
never edits the roadmap, only writes its empty structure where trunk has none (`rules-roadmap.md`, Roadmap), and
touches staging only through `--close`'s resolves. It is called
by name only. A tune-up line above the picture names what has drifted: `tuneup_snooze_until` in the config quiets it.
Under Running it names each spec **in flight** that no open job builds, its newest note partial, with
the `jig open` that takes up the rest, as `jig next` with no job does.
It also lists the **finished** specs, which count in neither number: each complete spec (the
newest landed handoff note naming it isn't partial) that no open job names, and each `Bug-for:`
spec whose job has left the board, with the note that completed it. `jig rig --close`, on trunk in the trunk checkout with a
clean tree and no merge, cherry-pick, revert or rebase in progress, removes them in one commit, `close finished specs: <names>`, each one's id
on its note as a merge writes it; then, closing anything or not,
it runs `jig staging resolve` on each built staged file, printing resolve's line. Anywhere else
it refuses and writes nothing.

### Two levels of check

`.jig/process/scripts/check.sh` is the repo's own, written from `.jig/process/templates/check.sh`
once there is a command to run. A repo with nothing to check has none: jig starts no check there,
asks for none, refuses nothing for the lack of one and records nothing as passed, and the gate,
`jig status` and the release say `no check: this repo has none`. The gate reads the
checkout it makes, so a job that adds the first `check.sh` runs it. It refuses a job that removes the
one trunk has: the owner decides that a repo has no check.

It has two levels. With no argument it runs the quick part: what runs
on every stop and while working (lint, type-check, unit tests). With `--full` it runs the
quick part, then the complete one (the full suite, slow and end-to-end tests). A quick part alone
is a whole check. While working, the worker runs `check.sh` and the parts its change touched, never `--full`. Review
reruns no check the builder's report shows for the same commit. Only the checker runs
`--full`.

A step whose tool is missing fails the check, saying how to install it: the template's `need` does
that. A step the repo marks optional, `if need --optional "<step>: <reason>" …`, may be skipped, and
writes its step and reason to the file jig names in `JIG_SKIPPED`. The run's record keeps it. Such a
run holds up nothing but a release: the stop hook, the gate, the merge and trunk's check count it, and
each says what was skipped and why. `jig survey` lists each line of `check.sh` that goes on without its
tool and doesn't use `need`.

**What each step owes.** A gate asks for the parts the job changed, trunk for one complete check of
every merge since its last, and a release alone for a run of everything:

- **A gate** owes the quick `check.sh`, passed on the files of the gate's checkout, and the tests of
  the parts the job changed (below), less those with a pass that counts. `jig next` and `jig gate <job>`
  name that one list, and `jig mark <job> gated` refuses until both have a pass on record. It never
  owes the complete check. `jig gate` names the systems that only depend on the change, left to trunk's
  check, and what has no test, left to the next one that starts empty, or the release: a changed system
  with no tests, a changed file in no system that no test imports, and the subsystems of a system changed only in its own code.
- **Trunk** owes one complete check while any merge since its last is unchecked: `jig next` names it as
  one step, with how many merges it covers. It runs in the checkout `jig checkout check` makes.
- **A release** owes a complete check that ran everything: passed, no test carried over, no step
  skipped, at trunk's tip. `--force`, on the owner's word, releases without it, and the commit says so.

**What a change touches.** A gate's list holds:

- for a system's code: its tests, and each test file that imports the changed file. A subsystem's code
  is its system's too, never its siblings';
- for a code file in no system: each test file that imports it;
- for a test file or a test helper: itself where it is a test, and each test file that imports it;
- for a page or a fixture a system's `tests` lists: that system's tests;
- for a moved pin in `.jig/product/cites.json`: what a change to the files its `guards` name would.

A kept pass, and what a complete check carries, end on all of these and on one more: a change to a
system's code touches the tests of each system whose `depends` names it.

Imports are read in the test files alone, one step deep: what a helper or a `conftest.py` imports in
turn is left to a later complete check. `rules-systems.md` says what they don't show.

**What spends no check.** These can't break a test, unless a system's `code` or `tests` claims them:
everything under `.jig/project/`, handoff notes, deferred files, decision records, ideas and retros;
`.md` files and pictures under `docs/`, the root `README.md` and `CHANGELOG.md`. A tip that differs
from a gated or checked commit only in those keeps the check: `jig merge` and `jig release` take it.
Where a job's tip adds more than its note and deferred file, `jig merge` first asks for the quick check
on the tip, since that is where a page is checked. In a docs-only repo the pages are the product, so
any change after the reviewed commit is handed off and gated again.

**Only what failed or was touched runs again.** A test's pass counts until a change touches the test.
Its newest run that no change since touches decides, so a failure ends the pass before it, until the
test passes again. So nothing reruns on the same files. After a sync, a gate asks for the job's tests
that the incoming code touches; after a fix, for what failed and what the fix touches. A complete check
starts empty and runs everything, but for the one after a check that failed, never finished, or had a
test fail on its files since. That one carries what trunk's last check passed that still counts, and
what has passed since on trunk's very files in a run that skipped nothing, a fix's own gate most
often. `jig queue --full --again` starts it empty all the same, for a release. What `check.sh` does
beside its tests runs every time; a slow step the repo lists in a system's `tests`, a firmware build
say, is left out like a test.

A kept pass can't see a tie that neither the map nor an import shows, a file git ignores, an
environment variable but for the repo's own `JIG_` ones, or anything outside the repo, such as a tool's
version. A complete check that starts empty catches the first, and a release always runs everything.

**What a run records.** Two commands run tests and save what happened. `jig queue --full` takes no
command: it runs `check.sh --full`, only in the checkout `jig checkout check` makes, and refuses to
start where a file is changed or untracked, naming it. `jig queue --part <name>… --
<command>` runs the tests of the systems, or the test files, it names, by the repo's own command; one
that names no test is never started, and a name that is both a test's and a system's is the test's. A line goes to `.git/jig/checks.log` when a run starts and one
when it ends, so a run with no end was stopped, and didn't pass. They hold the command, the date, the
seconds, the exit code, the tests, those that passed, those carried over and from which commit, each optional step not run, the cores held and
used, the value of each `JIG_` variable that isn't jig's own, and the tree: every file git would
commit from the checkout, untracked ones too. Its output and its passed file stay in
`.git/jig/checks/`. None of it is committed, and every worktree shares it.

**Which tests passed.** The run names a file in `JIG_PASSED`, which starts with the tests whose pass
counts. The test runner leaves out each test the
file holds and adds each as it passes, by its path or its entry in a system's `tests`. A test it never
added didn't pass, so a run may stop at its first failure. A runner that never writes there passes all
the run's tests when the command exits 0, and none when it doesn't. When the command exits 0 and the
runner named some tests, one it didn't name has no result. Only passes a runner wrote there are
carried, so a repo whose runner never does reruns everything. `.jig/process/templates/check.sh` has a loop
that does this, `each_test`.

`jig checked` reads the newest run on HEAD's files, a complete check before a run of named tests,
records its result and prints it. It takes no one's word for a run: with none there, or one that never
ended, it refuses. A run that failed is recorded as no pass, as is a complete check whose files changed
while it ran, and it exits 1. In a run of named tests, a test that such a change touches didn't pass. A
complete check counts for a commit when the newest one on the same files passed, and no test's newest
run on those files is a failure. In a job's gate checkout that no longer holds the commit the job's
newest note names, it records nothing and names `jig gate <job>`. In a check's checkout it removes the
checkout once the check passed; `--trace` records nothing and removes nothing. `jig status` prints the
last one's seconds, cores and date: what a complete check costs here.

`jig checked --owner "<their words>"` records the owner accepting a partial check at HEAD. `jig mark
<job> gated` then takes that commit, naming the tests not run and those that failed, which trunk's check
owes. `jig status` shows it as partial, and no release takes it.

The quick `check.sh` is kept by its tree, in `.git/jig/quick.log`: the stop hook and `jig queue -- check.sh`
write each result there, and the newest for the same files decides whether the hook runs it again. A pass
is saved only when the files are the same after it. A complete check that passes saves one too.

### The queue

Every test or check run a role starts goes through `jig queue -- <command…>`: it waits for one
of the machine's slots, runs the command holding it, and returns the command's exit code. jig
holds slots and tokens; it never chooses what runs. The queue is the machine's, not a repo's:
every run from every repo and worktree on it shares one line, in `~/.local/state/jig/queue/`
(`XDG_STATE_HOME` honored). Slots and tokens are OS file locks, so a run that dies frees what it
held. jig holds them, not the command, so a process the command leaves behind never keeps one.
`jig queue` with no command prints the settings and every run, with its repo and its tokens.

The machine's settings are `~/.config/jig/queue.json`, `{"reserve": R, "width": W}`, both
optional. The **budget** is the cores but the reserve, at least 1 (default reserve 0: every
core); the **width** is the most runs at once (default 3); the **minimum** each run is
guaranteed is the budget over the width, rounded down, at least 1.

**The line.** Runs take slots strictly in arrival order. With every slot held they wait, saying
`waiting for a slot: N running, M waiting`.

The command is told its run's name (`JIG_QUEUE_RUN`), tokens (`JIG_QUEUE_WIDTH`) and slot, from 0
(`JIG_QUEUE_SLOT`). Overlapping runs never share a slot, so a script can name a build cache by
it. Slots are the machine's: add a hash of `git rev-parse --path-format=absolute
--git-common-dir`, the repo's own and the same in all its worktrees.

**Tokens.** The runs share the budget as tokens, one per core. Inside a run, `jig queue
--token -- <cmd>` holds one token while `<cmd>` runs, returning it however `<cmd>` ends: one
section of a suite. A running section is never paused or killed. Each free token goes first to
the earliest run below its minimum that waits for one, otherwise to the earliest that waits.

A command that never asks for a token (`cargo`, `npm test`, `pytest -n`) still uses cores, so
its run holds a block of tokens from its start to its end: its minimum when a run waits behind
it, for a slot or for a token, otherwise every free one, and never less than its minimum. What a
block holds past its minimum never holds back a run below its own: that run gets its tokens at
once, over the budget until the block ends, by at most one minimum for each other run. Pass
`JIG_QUEUE_WIDTH` to the command's own parallelism (`cargo -j "$JIG_QUEUE_WIDTH"`,
`--maxWorkers`, `pytest -n`): a command that ignores it uses every core. A run of a minute or more ends
with `held 10 cores, used 1.0 on average`, so a runner that uses one core of ten shows; jig splits no
suite itself. A run whose command
asks for a token gives its block back and takes tokens one section at a time.

The Stop hook's quick check doesn't queue: it has a time limit, and waiting would spend it. The
complete check runs as `jig queue --full`, marked so in the listing,
which takes no lock of its own, so two complete checks queue like any two runs.

**A gate, then trunk.** A job's gate runs the quick check and the job's own tests in the gate's
checkout, each through `jig queue`, then `jig mark <job> gated`. With no `check.sh` in the checkout it
needs neither. Gated jobs merge in sequence, with `jig sync` between them, on the owner's word for each.
Then `jig queue --full` runs once on trunk's tip, in the checkout `jig checkout check` makes, and `jig
checked` there: one check for however many merged. When it fails, `jig checked --trace [command]` there
lists the merges since the last complete check and prints the `git bisect --first-parent` run that
finds the one that broke it, running only the failing command at each step. The fix is a job, and the
check after it reruns only what failed and what the fix touches.
