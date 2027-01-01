# Commands

jig has two kinds of command. Skills are slash commands in Claude Code, like `/jig:reviewer`. The
checker's commands run anywhere as `python3 .jig/jig.py <command>`, by hand or from any agent
tool. Most skills are thin wrappers around the checker. Every command below either opens a
[job](glossary.md#job), moves one along to its [gate](glossary.md#gate), or keeps the repo's
records straight.

Only the owner runs the owner-only skills. The model never starts one on its own, so type it
yourself. Each one changes the repo, tags a release, writes your repo list, speaks for a
[hubnode](glossary.md#hubnode), lends your word, saves a designer's or a sketcher's record, files a
report on jig, or walks you through steps.

## What is a command, a flag, a skill

One rule decides what each thing is, and nothing has a second name: an old name is deleted, never kept as an alias.

- A **command** is something jig does or refuses with no judgment: it reads or writes the repo's state the same way every time. One command, one job. A second job on the same thing is an **action word** after the command (`staging resolve`, `item split`, `roadmap edit`), never a new command.
- A **flag** changes how a command does its one job: an input (`--spec`), a filter (`--label`), an output form (`--json`), the go-ahead for a dry run (`--apply`), or a second step of the same job (`merge --done`). A flag never starts a different job.
- A **skill** needs a model's judgment or the owner's words: it reads, weighs, asks, and calls commands. A skill can also be knowledge a task loads, as `/jig:database` is. Something that only runs one command and prints the result isn't a skill.
- A **hook** is what must happen whether or not anyone remembers. A **config key** is a standing choice of the repo. A **rule** is something a session must know and nothing can run.

The [inventory](#inventory) at the end lists every command, action word, flag and skill by this rule.

## Where to start

- `/jig:help` names the commands you type yourself, grouped by when you need each, the phrases that do everything else, and the one command the repo needs now. It changes nothing.

## Setting a repo up

- `/jig:init` sets jig up in a new or small repo. It writes the `.jig/` folder and installs the git hooks. **Owner-only.**
- `/jig:survey` takes an inventory of a repo against the jig shape, in the repo's own terms.
- `/jig:adopt` writes a staged plan for bringing an existing repo onto jig, for you to approve before anything moves, then converts its pages to the [page contract](glossary.md#page-contract) in one supervised pass. **Owner-only.**
- `/jig:autostart` shows the command that lets your desktop app start the sessions `jig next` names without a permission prompt. You run it yourself; only Claude's is filled in so far.
- `/jig:usher` sets up a repo's optional modules (hosting, data, telemetry, licensing, capture, secrets) from a template repo you keep. It reads which template and which secrets command from `usher.json`, beside your repos list, and asks for them once if they aren't there. It shows every command before it runs, never handles a secret's value, and leaves its changes uncommitted. **Owner-only.**
- `/jig:update` brings a repo already on jig up to a newer plugin. It's a dry run first, and it asks before touching your files. **Owner-only.**
- `/jig:hardware` writes a circuit's page from a hardware definition you supply, and lists the skills that fit it. A repo that lists a board, or sets `"firmware": true` in `.jig/process/config.json`, follows the firmware rules (`.jig/process/rules/rules-firmware.md`): `/jig:update` writes them, with `.jig/process/scripts/elf_ksf_check.py`, which `check.sh` runs on the C files and the built image once its step is uncommented.

## Day to day

- `/jig:drafter <task>` writes the [spec](glossary.md#spec) before anything is built.
- `/jig:investigator <symptom>` looks into the cause before any fix exists.
- `/jig:worker` builds a job's spec, hands it off, and fixes what review finds.
- `/jig:reviewer` gives the diff a fresh-context review, once per [handoff](glossary.md#handoff).
- `/jig:checker` runs a job's own tests for its gate, and the complete suite on trunk for a [batch](glossary.md#batch) or a release.
- `/jig:database` holds how to model a PostgreSQL database to jig's data rules, for a repo whose config sets `data`: a session loads it before a table, view, index, role or migration changes. See [data](data.md).
- `/jig:esp-idf` holds the base ESP-IDF conventions for ESP32-family boards: a session loads it for a task on firmware built with ESP-IDF.
- A repo that needs its own version of `/jig:database` or `/jig:esp-idf` copies the skill's folder to `.claude/skills/<name>/`, without the line under the frontmatter that points to the repo's copy, and sessions read that one. `/jig:update` shows how it differs from jig's.
- `/jig:subnode` checks a session in as a [subnode](glossary.md#subnode): one [role](glossary.md#role) on one job.
- `/jig:coordinator` settles a change that crosses a family's repos with each member's hubnode, from a coordinator repo: its hubnode coordinates the family coordinators, one subnode for each family is its coordinator, and each of that family's repos on this machine has a subnode of its own.
- `/jig:retro` settles a release's deferred findings (and, for a milestone, its workarounds) with you and writes the release's retro, which `jig release` waits for while any wait; at the end of a task it turns a repeated fix into a skill or a line of process.
- `/jig:walkthrough` turns the steps a session just handed you into one step at a time, with two buttons: "Done, next step" brings the next, and "It didn't work" asks what happened and revises the steps left. **Owner-only.**

## The hubnode's

- `/jig:hubnode` starts your session as the hubnode: it owns [trunk](glossary.md#trunk), the [board](glossary.md#board) and merges.
- `/jig:rig` shows what can start, what waits on what, and what waits on you, then asks one batch of decisions. `/jig:rig auto` acts without asking where it can.
- `/jig:decide` draws one card of every decision open for you and every one you held, each block saying what it is, why it needs you and how the session recommends going, with Elaborate, Hold and Other (your own words) beside its options. It draws only when you call it, but for a grant's run card, on a plain-words request or a refused line; between calls a question is asked once.
- `/jig:grant --for 4h` (or `--until <time>`, `--wave <phase>/<scope>`, `--scope <phase>/<scope>`) lends your word to one node for that bound, over the repos `--repos` names: decisions, rulings, commits and merges, never push, release or publish. jig records and commits it from your line. `python3 .jig/jig.py grant --status` shows the live grant, `--review` what was done under it and what waits on you, and `--end` ends it. See [Grants](grants.md). **Owner-only.**

## Across chats

- `/jig:stage` sends a file from this chat to a repo's [staging](glossary.md#staging), or resolves what's staged there.
- `/jig:repos` lists, adds, renames, aliases or removes the repos jig knows by name. A listed name is the repo's own: on trunk, adding or renaming writes it into the repo's board, staged for the owner to commit. **Owner-only.**
- `/jig:relay <repo> <text>` marks pasted text as that repo's hubnode talking, in another chat, and a reply is owed. **Owner-only.**
- `/jig:send` shows the reply for you to edit and send, then drops it in the repo's [inbox](glossary.md#inbox). **Owner-only.**
- `/jig:introduce` introduces this chat to the chats you tag in it, so a hubnode and its family's coordinator message each other directly ([Coordinators](workflows.md#coordinators)). **Owner-only.**
- `/jig:designer <repo>` makes this chat the repo's [designer](glossary.md#designer), in a repo of any kind; `--product <name>` makes it the designer of one thing designed in the repo. Two designers pointing at one folder are refused, naming both, with the way out: one drops its pointer (`--drop`, which leaves its folder) and becomes the other's sketcher, or takes a folder of its own (`--folder`); `jig repos` flags such a pair. **Owner-only.**
- `/jig:sketcher` makes this chat a [sketcher](glossary.md#sketcher) for a designer. You needn't type it: say "you're the sketcher for the widget in fw".
- `/jig:checkpoint` has a designer or a sketcher bring its record and its handoff up to date with the chat, asking you before it quotes you. Type it before a compaction, or before you change direction. **Owner-only.**

## Release and feedback

- `/jig:release` builds and tags a version, the way this repo ships. The first time, it writes the release script with you. **Owner-only.**
- `/jig:feedback` reports a bug in jig itself. It looks into the cause the way `/jig:investigator` does, and stages the report in the jig repo without patching your copy. In a repo on another flavor of jig, it reports on that flavor's tool instead. `--target <repo>` sends the report to the repo you name. **Owner-only.**
- `/jig:fix`, in the jig repo, turns staged feedback into specs.

## The checker

`python3 .jig/jig.py <command>` does one thing and says what it did. What each command does is on the
page of the part of jig it belongs to:

| Commands | Page |
|---|---|
| `init`, `update` | [Update](update.md) |
| `survey` | [Survey](survey.md) |
| `rules`, `install-hooks`, `hook` | [Hooks](hooks.md#commands) |
| `open`, `share`, `reserve`, `mark`, `merge` | [Jobs](jobs.md#commands) |
| `next`, `checkout`, `reviewed`, `check`, `checked`, `handoff`, `gate`, `sync` | [Reviews](reviews.md#commands) |
| `rig`, `wave` | [Rig](rig.md#commands) |
| `grant` | [Grants](grants.md) |
| `roles`, `flows` | [Workflows](workflows.md) |
| `queue` | [Queue](queue.md) |
| `systems` | [Systems](systems.md#commands) |
| `glossary` | [Pages](pages.md#commands) |
| `decision`, `ideas`, `reading-list` | [Decisions](decisions.md#commands) |
| `roadmap` | [Roadmap](roadmaps.md#commands) |
| `staging`, `stage`, `item` | [Staging](staging.md#commands) |
| `delegate` | [Interoperability](interoperability.md#read-only-json) |
| `cites`, `links` | [Cites](cites.md#commands) |
| `send`, `watch`, `inbox` | [Messages](messages.md#commands) |
| `designer`, `sketcher` | [Designers](designers.md#commands) |
| `privacy` | [Privacy](privacy.md#commands) |
| `schema` | [Data](data.md#the-schema-check) |
| `export` | [Export](export.md#commands) |
| `release` | [Release](release.md) |

Two belong to no one part:

- `python3 .jig/jig.py status`, on a job's branch, prints that job's entry above the board. It lists the jobs, their states, and how far behind trunk each is, then every other worktree in jig's folder: what it is for, or nobody's, and what it holds.
- `python3 .jig/jig.py repos` lists, or adds to, where your repos live, with what each one is (meta, para or ortho; `?` where that can't be told: a checkout marked `(unreadable here)`, a config that can't be read, or two flavors' dotfolders), its flavor, its token, and a `refused:` line with the hand step where [the config needs one](registry.md#entries), a line per [family](glossary.md#family) giving its name, head and members, and where `/jig:introduce` keeps introductions. The families are read from the repos' own configs. [Family](family.md#naming-another-repo) says when text uses the name and when the token.

## The tune-up line

`rig`, `status` and `survey` print one line, `Tune-up suggested: …`, when the repo has drifted enough
to be worth a cleanup. It names each of these that holds:

- The [always-loaded file](pages.md#the-always-loaded-file) has more than 40 rule lines.
- A ruleset of the repo's own, not one jig ships, is over 200 lines. A second line
  `<!-- rules-cap: <reason> -->` in it says why it stays long, and stops it counting.
- A source file is over 2,000 lines, and its first lines don't say it is built.
- A page under `docs/` has no [home](pages.md#homes), and no exception in the config's `findings`.
- Three or more open jobs may change one file, other than one jobs only add lines to.
- Trunk's last commit is more than 45 days old.

While a job is open the line says to wait until none is. It changes no exit code, a job's branch
never shows it, and no hook works it out. To quiet it, set `tuneup_snooze_until` in
`.jig/process/config.json` to the last day it should stay quiet, `YYYY-MM-DD`. The commit hook refuses
a day more than 60 days ahead. `rig --json` and `survey --json` carry the advice as
`tuneup_advisory`: its `triggers`, and `wait`, true while a job is open. It is null when there is none.

## Inventory

Every command, action word, flag and skill jig has, with the release it first shipped in (`next` is the release in progress) and who runs it. `python3 .jig/jig.py <command> --help` prints the same flags.

### Every command

| Command | Since | Who runs it | What it does |
|---|---|---|---|
| `init` | 0.3.0 | owner (`/jig:init`) | Create the board and install hooks |
| `install-hooks` | 0.3.0 | owner, `jig init`, `jig update` | (re)write the git hooks |
| `status` | 0.3.0 | anyone | Jobs, states, how far behind trunk |
| `open` | 0.3.0 | hubnode | Open a job |
| `wave` | next | hubnode (`/jig:wave`) | How a wave should run, worked out before its jobs open |
| `checkout` | next | hubnode; for a review, whoever starts the reviewer | Make a role's checkout (a review, a check, a publish); the command that records its work removes it |
| `send` | 0.20.0 | any node | Write a message for the hubnode into the trunk checkout's inbox |
| `watch` | 0.20.0 | a hook, the hubnode | Block until a message with a need reaches the inbox; exit naming it |
| `share` | 0.13.0 | hubnode | Add paths to an open job's shares |
| `reserve` | 0.4.0 | hubnode | Give an open job another number of a counter |
| `mark` | 0.3.0 | hubnode | Set a job's state |
| `check` | next | worker, checker | Run the tests a change touches, by the commands the systems map names; alone, the repo's `check.sh` |
| `checked` | 0.13.0 | checker | Record the newest run on HEAD's files, a complete check first, and say how it went |
| `queue` | 0.15.0 | anyone | Run a command holding one of the machine's slots and its tokens; with none, the settings and every run |
| `merge` | 0.3.0 | hubnode | Merge a job and delete its entry in that commit |
| `rules` | 0.13.0 | anyone, the hooks | Run the rules here |
| `decision` | 0.10.0 | anyone | Print a decision record (or an idea) and its supersedes chain |
| `glossary` | 0.17.0 | anyone | A glossary term: its heading path, definition, fields and controlling repo; `glossary add` writes one in its sorted place |
| `sync` | 0.3.0 | worker, hubnode | Bring trunk into a job |
| `cites` | next | anyone | The rows of `.jig/product/cites.json` whose cited text changed, is missing or a held tag is behind |
| `links` | next | anyone | What ties this repo to others and isn't settled: cited text, waits, moves, items in two repos or none |
| `reviewed` | 0.3.0 | a job's reviewer; for a draft's read, whoever started the reader | Record that HEAD has had its review |
| `roles` | 0.13.0 | anyone | Each role's model tier and effort in effect |
| `flows` | 0.13.0 | anyone | Each workflow's steps, who does each, and its session links |
| `next` | 0.13.0 | anyone | A job's next step, who does it, and in which session |
| `handoff` | 0.3.0 | worker | Write the handoff note for HEAD |
| `roadmap` | 0.9.0 | owner, hubnode | The roadmap's phases and scopes, and their states on trunk |
| `ideas` | 0.16.0 | anyone | The research list: each idea in .jig/product/ideas, and in a metarepo its pararepos' |
| `systems` | 0.19.0 | anyone | Query .jig/product/systems.json: a system's page, code, tests and neighbours, or the systems claiming a path |
| `reading-list` | 0.3.0 | worker, drafter | What to read before touching these files |
| `gate` | 0.3.0 | hubnode | Verify a job (or this branch) is mergeable |
| `schema` | 0.21.0 | worker, `check.sh` | The data rules (rules-data.md): `jig schema check` reads the database's schema |
| `survey` | 0.3.0 | checker | Inventory the repo against the jig shape |
| `release` | 0.3.0 | hubnode, on the owner's word | Run this repo's release protocol, then tag vX.Y.Z |
| `staging` | 0.3.0 | hubnode | List staged files, resolve or drop one, or check headers |
| `stage` | next | anyone (`/jig:stage`) | Copy a file written anywhere into the staging folder of the repo it is for, whichever flavor that repo runs |
| `delegate` | next | hubnode | Run a command in another repo through its own launcher: `jig delegate <repo> -- <command>…` |
| `item` | 0.21.0 | hubnode, drafter | Items (staged files and specs): give ids, show, split or join them |
| `inbox` | 0.15.0 | hubnode, a hook | Print unread messages and mark them read, or check headers |
| `designer` | 0.17.0 | owner (`/jig:designer`) | Make this session the designer for a repo: its folder, the pointer, the facts |
| `sketcher` | 0.20.0 | a sketcher (`/jig:sketcher`) | Make this session a sketcher for a designer: its own sub-folder of the designer's folder |
| `repos` | 0.3.0 | owner (`/jig:repos`) | List, add to or remove from where your repos live (user config) |
| `update` | 0.3.0 | owner (`/jig:update`) | Refresh jig's own files from the installed plugin and list what the repo's files need by hand (dry run) |
| `rig` | 0.14.0 | hubnode (`/jig:rig`) | The repo's picture: what can start, what waits on what and on the owner |
| `privacy` | 0.20.0 | owner, hubnode | What a refused push holds and what to write instead, the owner's permit for one push, the history's finds |
| `export` | next | hubnode, publisher | A private repo's export: write a release to one of its targets, or check each |
| `grant` | next | owner (`/jig:grant`) | The owner's word lent to one node for a bound, never for push, release or publish: started only by the owner's /jig:grant; --status, --review and --end are anyone's |
| `hook` | 0.3.0 | the git hooks | What the git hooks call |

### Every action word and flag

| Command | Word or flag | Since | What it does |
|---|---|---|---|
| `init` | `--trunk` | 0.3.0 | The trunk branch's name |
| `init` | `--visibility` | next | The repo's visibility, public or private: required when init writes a new config |
| `init` | `--replace` | 0.3.0 | See install-hooks --replace |
| `init` | `--no-hooks` | 0.3.0 | Write the board only; `jig install-hooks` cuts over later |
| `install-hooks` | `--replace` | 0.3.0 | Remove a predecessor's hooks instead of chaining them as .local |
| `open` | `--dry-run` | next | Print what would collide if each named spec opened as a job, and open nothing |
| `open` | `--spec` | 0.3.0 | The job's spec: a path, or a line |
| `open` | `--branch` | 0.3.0 | Adopting: the branch the job is already on |
| `open` | `--owns` | 0.3.0 | The files only this job may change |
| `open` | `--shares` | 0.3.0 | The files it may change beside other jobs |
| `open` | `--after` | 0.3.0 | The jobs it waits for |
| `open` | `--reserve` | 0.3.0 | Counter names to allocate (schema), or name=value a branch already holds |
| `open` | `--worktree` | 0.3.0 | Adopting: where the branch is already checked out |
| `open` | `--state` | 0.3.0 | Adopting: its state (default building) |
| `open` | `--draft` | 0.18.0 | A job that writes a spec and builds nothing: read, then merged with no note, gate or check |
| `open` | `--allow-frozen` | next | Let the job change this frozen system, quoting the owner's words; once per system |
| `checkout` | `review` | next | A review's checkout of a job |
| `checkout` | `check` | next | A complete check's checkout |
| `checkout` | `publish` | next | A publisher's checkout of a release tag |
| `checkout` | `--tiers` | next | Review: the tool's tiers map, so the packet names the reviewer's model |
| `checkout` | `--at` | next | Review: a commit of the job's (default its tip); check: a ref (default trunk's tip) |
| `send` | `--job` | 0.20.0 | The job the message is about |
| `send` | `--needs` | 0.20.0 | What the message asks of its reader |
| `send` | `--answers` | 0.20.0 | The id (file name) of the message this answers |
| `watch` | `on` | 0.20.0 | Turn waking on in this clone |
| `watch` | `off` | 0.20.0 | Turn it off |
| `watch` | `--every` | 0.20.0 | Seconds between looks at the inbox (default 30) |
| `watch` | `--limit` | 0.20.0 | Wakes before waiting for the owner (default 5) |
| `watch` | `--owner` | 0.20.0 | The owner spoke: reset the wake count; wakes nothing |
| `check` | `--changed` | next | The tests `jig next` and `jig gate` name that have no pass, and each changed system's own `check` |
| `check` | `--system` | next | The named systems' test files and `check`s, less those that passed and nothing touches |
| `check` | `--full` | next | The complete check, as `jig queue --full` |
| `check` | `--again` | next | Leave nothing out for having passed |
| `checked` | `--owner` | next | Record the owner accepting a partial check at HEAD, in their own words |
| `checked` | `--trace` | 0.13.0 | On trunk: the merges since the last complete check, and the bisect that finds the one breaking COMMAND |
| `queue` | `--full` | 0.15.0 | Run the complete check, `check.sh --full`, in the checkout `jig checkout check` makes, and record it. It takes no command |
| `queue` | `--again` | next | With `--full`: carry no test over from the last check |
| `queue` | `--part` | next | Record the run, as one of the tests of the systems or files named |
| `queue` | `--token` | 0.19.0 | Inside a run: hold one token while the command runs (one section) |
| `merge` | `--number` | 0.10.0 | In a merge in progress, its conflicts resolved: number the D-?<slug> ids it brings in |
| `merge` | `--done` | next | After the `git commit` of a merge finished by hand: remove the job's worktree and branch |
| `merge` | `--message` | 0.3.0 | Appended to the merge commit: what shared files it touched |
| `merge` | `--grant` | next | The merge is made on a live grant's word: its commit carries `Grant: <id>` |
| `merge` | `--subject` | 0.5.0 | The ids the subject leads with, e.g. `D-001, D-002`; `: merge <job>` is added unless it's already there |
| `rules` | `--staged` | 0.13.0 | Judge the staged change, as the commit hook does |
| `decision` | `--page` | 0.17.0 | Each entry whose Touches: names this page, or a term on it |
| `decision` | `--peers` | 0.11.0 | An entry's peers, from this log or one read for peers (`<repo>/<id>` picks the log) |
| `glossary` | `--under` | 0.17.0 | Add: the term's parent, <product> or <product>/<feature> (default: Basic terms) |
| `glossary` | `--text` | 0.17.0 | Add: its definition |
| `glossary` | `--binds` | 0.17.0 | Add: the products or features it applies to beyond its own, a,b (a metarepo's) |
| `glossary` | `--repo` | 0.17.0 | Add: a product, with the repo that builds it, or none |
| `glossary` | `--kind` | 0.17.0 | Add: a product's kind |
| `cites` | `stamp` | next | Write a row's hash and the cited commit, once someone has read the change |
| `cites` | `path` | next | Print where a held row's file is at its tag, in an uncommitted folder under `.git/jig/` |
| `cites` | `--hold` | next | Stamp: hold the row at this tag of the cited repo |
| `next` | `--json` | next | Each job's next step as JSON, with the fields every flavor carries |
| `status` | `--json` | next | The open jobs as JSON, with the fields every flavor carries |
| `links` | `--all` | next | The same for every repo tied to this one |
| `links` | `--json` | next | The same as JSON: `open`, `scopes`, `not_reached`, `not_asked` |
| `reviewed` | `--tier` | 0.4.0 | The model tier the review ran at |
| `reviewed` | `--effort` | 0.4.0 | The effort it ran at |
| `reviewed` | `--ran` | 0.4.0 | What it ran on, in the tool's own words |
| `reviewed` | `--change` | 0.13.0 | Review-change: what changed since the job's last recorded review |
| `reviewed` | `--blocking` | 0.13.0 | How many blocking findings it left |
| `reviewed` | `--findings` | next | Read what the review found from stdin, for the next review's packet |
| `reviewed` | `--tiers` | next | The tool's tiers map: warn when the review ran in the worker's model family |
| `roles` | `--from` | 0.16.0 | The starting session's own tier and effort: how to start each role |
| `handoff` | `--spec` | 0.3.0 | Path to the spec this delivers |
| `handoff` | `--partial` | 0.9.0 | This chunk doesn't finish its spec: the roadmap keeps it taken, after a full handoff too |
| `roadmap` | `show` | 0.17.0 | Draw what the filters choose as a chart |
| `roadmap` | `hold` | 0.18.0 | Put entries in a scope's or No phase's order |
| `roadmap` | `unhold` | 0.18.0 | Take them out |
| `roadmap` | `draft` | next | Write the roadmap this repo plans from to a draft outside the tree |
| `roadmap` | `edit` | next | Check the draft and write it |
| `roadmap` | `--width` | 0.17.0 | With show: past N columns (default 100), one band per phase |
| `roadmap` | `--product` | 0.16.0 | Only a product's term, as its glossary section names it; repeatable |
| `roadmap` | `--phase` | 0.16.0 | Only a phase's name, with or without its product (`alpha`, `Widget alpha`), or the list of work in no phase; repeatable |
| `roadmap` | `--type` | 0.16.0 | Only prototype, pilot or production; repeatable |
| `roadmap` | `--state` | 0.16.0 | Only open, taken, done, blocked (open and waiting) or unknown; repeatable |
| `roadmap` | `--owner` | 0.16.0 | Only the repo that owns the work: a product's Repo:, or this repo for its own phases; repeatable |
| `roadmap` | `--json` | 0.17.0 | Print the records the filters choose as JSON, each with its key and state, and the fields every flavor carries |
| `roadmap` | `--id` | 0.17.0 | Print only this phase, scope or item's record (implies --json); repeatable |
| `ideas` | `--label` | 0.16.0 | Only ideas carrying this label; repeatable |
| `reading-list` | `--claims` | 0.14.0 | The arguments are decision ids or glossary terms: list every tracked place naming each |
| `schema` | `check` | 0.21.0 | Read the database's schema against the data rules |
| `schema` | `setup` | 0.22.0 | Create and mark the development database's schema |
| `schema` | `--existing` | 0.22.0 | Setup: mark a schema that already holds tables, on the owner's word that it is the development database |
| `schema` | `--dump` | 0.21.0 | A `pg_dump --schema-only` file to read, in place of the database at $<data.url_env> |
| `survey` | `--json` | 0.3.0 | The inventory as JSON |
| `survey` | `--levels` | 0.12.1 | Each page's level with its evidence, imports included |
| `release` | `--milestone` | 0.16.0 | X: identity, architecture or core experience changes shape (rules-release.md, Versioning) |
| `release` | `--feature` | 0.16.0 | Y: a new capability, or a change in what the product offers |
| `release` | `--patch` | 0.3.0 | Z, the default: nothing the product offers changes |
| `release` | `--version` | 0.3.0 | X.Y.Z: the first release, or a jump |
| `release` | `--force` | 0.3.0 | Release though files are staged or a hazard's gate refuses; the release commit records it |
| `stage` | `--to` | next | The repo, by its name or alias in `jig repos` |
| `staging` | `resolve` | 0.3.0 | Land a staged file in its target |
| `staging` | `drop` | 0.3.0 | Delete one, with the owner's reason |
| `staging` | `check` | 0.11.0 | Check headers |
| `staging` | `--reason` | 0.18.0 | Drop: the owner's words, which the commit removing a held file carries |
| `item` | `id` | 0.21.0 | Give each item with no id one |
| `item` | `show` | 0.21.0 | Print an item's name and place |
| `item` | `split` | 0.21.0 | Split one item into several |
| `item` | `join` | 0.21.0 | Join several into one |
| `item` | `--into` | 0.21.0 | Split, join: the new items' files, written in the staging or specs folder |
| `inbox` | `check` | 0.15.0 | Check message headers |
| `designer` | `--folder` | 0.17.0 | The designer's folder, outside every repo (default: the pointer, else beside the others) |
| `designer` | `--product` | 0.20.0 | The designer of this one thing designed in the repo, beside the repo's own designer |
| `designer` | `--drop` | 0.20.0 | Remove this designer's pointer; its folder and files stay |
| `sketcher` | `--product` | 0.20.0 | The product designer it sketches for (default: the repo's own designer) |
| `sketcher` | `--name` | 0.20.0 | The sketcher's folder name under the designer's sketches/ |
| `repos` | `add` | 0.3.0 | Add a repo |
| `repos` | `rename` | 0.3.0 | Rename one |
| `repos` | `alias` | 0.15.0 | Give one another name |
| `repos` | `family` | 0.22.0 | Put repos in a family |
| `repos` | `which` | 0.15.0 | Print the repo a name or path is |
| `repos` | `remove` | 0.19.0 | Take one off the list |
| `repos` | `--remove` | 0.15.0 | Alias: drop it; family: take it off the repos named |
| `repos` | `--name` | 0.3.0 | Add: the name to call it by (default: its own) |
| `update` | `--apply` | 0.3.0 | Make the changes the dry run lists |
| `rig` | `--json` | 0.14.0 | The picture as JSON, with the [fields every flavor carries](interoperability.md#read-only-json) |
| `rig` | `--fresh` | 0.14.0 | Forget every stored judgment first |
| `rig` | `--store-get` | 0.14.0 | Print an item's stored judgment, if it still holds |
| `rig` | `--store-put` | 0.14.0 | Store an item's judgment, a JSON object on stdin |
| `rig` | `--close` | 0.15.0 | Hubnode, on trunk: remove the finished specs, their scopes kept on their notes, in one commit |
| `wave` | `plan` | next | What would collide, each role's settings, the shared files and the sessions |
| `wave` | `started` | next | Each spec's worker is started, or why not; with no spec, those not recorded |
| `wave` | `--not` | next | Why these specs have no worker |
| `wave` | `--json` | next | The wave's entry in `jig rig --json`, with the plan under `plan` |
| `wave` | `--tiers` | next | The tool's tiers map, so the plan names each role's model |
| `privacy` | `identity` | 0.20.0 | The owner's details and the token key |
| `privacy` | `history` | 0.22.0 | Every find in every branch and tag here, read-only |
| `privacy` | `--apply` | 0.20.0 | Identity, on the owner's yes: write it |
| `privacy` | `--home` | 0.22.0 | Identity: another machine's home folder |
| `privacy` | `--replacements` | 0.22.0 | History: write the cleanup's replacements file and mailmap |
| `privacy` | `--allow` | 0.20.0 | On the owner's word: let the refused push through once |
| `privacy` | `--why` | 0.20.0 | With --allow: the owner's words |
| `privacy` | `--github` | 0.20.0 | Identity: the GitHub account |
| `privacy` | `--id` | 0.20.0 | Identity: its number |
| `privacy` | `--name` | 0.20.0 | Identity: another name of the owner's |
| `privacy` | `--email` | 0.20.0 | Identity: another address of the owner's |
| `export` | `--check` | next | Compare each target's checkout at the tag with the export |
| `export` | `--json` | next | With `--check`: each export's result as JSON, its files searched too |
| `grant` | `--for` | next | For a duration: 30m, 4h, 2d |
| `grant` | `--until` | next | Until an ISO time, as 2026-12-18T17:00 |
| `grant` | `--wave` | next | Until each spec of the scope's wave has ended |
| `grant` | `--scope` | next | Until every entry of the scope is done |
| `grant` | `--status` | next | The live grant covering this repo; exit 1 with none |
| `grant` | `--review` | next | What was done under a grant (the newest by default) and what waits on the owner |
| `grant` | `--end` | next | End this repo's grant now |
| `grant` | `--holder` | next | The node that holds the word (default hubnode) |
| `grant` | `--repos` | next | The repos covered, as `jig repos` names them (default this repo) |

### Every skill

| Skill | Since | Who runs it | What it does |
|---|---|---|---|
| `/jig:adopt` | 0.3.0 | owner only | Analyze an existing repo and propose how to bring it to the jig shape - trim the always-loaded file, give every stray document a home, fill the gaps, move any existing jobs and hooks onto jig, and convert its pages to the page contract |
| `/jig:autostart` | next | owner, or the model when the task calls for it | Show the owner the run card - a one-line shell command they run themselves - that lets their desktop app start the sessions `jig next` names without a permission prompt, one entry per major desktop app |
| `/jig:checker` | 0.18.0 | owner, or the model when the task calls for it | The checker - fixed commands run from files alone, never in the trunk checkout - the quick check and a job's own tests in a gate's checkout; the complete suite in the checkout jig made of trunk's tip, recorded with jig checked; the trace of a failed one to its merge; a survey run |
| `/jig:checkpoint` | next | owner only | Bring a designer's or a sketcher's record and handoff up to date with the current session, before a compaction or a change of direction |
| `/jig:coordinator` | next | owner, or the model when the task calls for it | The coordinator - settle a change that crosses a family's repos with each member's hubnode, from the coordinator repo, as the family's head needs - blind positions, one package, two rounds, then carrying it out until every part lands |
| `/jig:database` | next | owner, or the model when the task calls for it | Model a PostgreSQL database to jig's data rules (rules-data.md) - schema and names, the owner's word on every new table, the dataset pair, roles and keys |
| `/jig:decide` | next | owner, or the model when the task calls for it | Draw one decision card of every decision open for the owner and every held one - each block What, Why and How, a recommended option, Elaborate, Hold and Other on each, one combined reply - or numbered text where the host can't draw a card |
| `/jig:designer` | 0.17.0 | owner only | Make this session a designer - the design session outside a repo, of any kind, that keeps the owner's record of the repo's product or of one thing designed in it, and reaches the repo only by staging and the inbox |
| `/jig:drafter` | 0.18.0 | owner, or the model when the task calls for it | The drafter - turn a task request into a spec before anything is built, or merge several specs or reports that build one thing into one spec; also writes a survey's plan and a redocument's remap |
| `/jig:esp-idf` | next | owner, or the model when the task calls for it | Base ESP-IDF conventions for ESP32-family boards - GPIO, build, flash, PSRAM |
| `/jig:feedback` | 0.3.0 | owner only | Report a bug in the jig tool itself (.jig/jig.py, its rulesets in .jig/process/rules/, its hooks, or a skill), or in the tool of another flavor of jig, for the owner of its repo |
| `/jig:fix` | 0.5.0 | owner, or the model when the task calls for it | In the jig repo, start the Feedback workflow on the reports other repos staged - group them by root cause, sort each group (an obvious flaw goes straight into a spec, the rest to the investigator against jig's own code), and turn each into a spec, a drop with its reason shown, or a note of what's missing |
| `/jig:grant` | next | owner only | The owner lends their word to one node for a bound - a duration, a time, a wave or a scope - over the repos named, never for push, release or publish |
| `/jig:hardware` | 0.3.0 | owner, or the model when the task calls for it | Spec a board from a hardware definition the owner supplies, as its own page under docs/, in a folder named for the board once it holds files, check it against the code, and list the skills that fit it |
| `/jig:help` | 0.18.0 | owner, or the model when the task calls for it | Guide a person through the jig commands they type themselves, grouped by when each is needed, the phrases that do everything else, and the one command this repo needs now |
| `/jig:hubnode` | 0.3.0 | owner, or the model when the task calls for it | Run the hubnode session for a repo with parallel jobs - the owner's session, which owns trunk, the board, worktrees, gates and merges, and assigns each step to a role |
| `/jig:init` | 0.3.0 | owner only | Set up the jig system in the current repo |
| `/jig:introduce` | next | owner only | Introduce this session to the sessions the owner tags, so they message each other directly - a hubnode and its family's coordinator, or a coordinator and every hubnode of its family - starting that coordinator where none runs, from the coordinator repo's hubnode |
| `/jig:investigator` | 0.18.0 | owner, or the model when the task calls for it | The investigator - investigate a cause before any diff exists (whys, givens tagged seen or assumed, one layer up, workaround or correction) and end with the spec for what it found |
| `/jig:publisher` | 0.22.0 | owner, or the model when the task calls for it | The publisher - in the release of a private repo that exports, export the release tag to a target's checkout with jig export, read every changed line of its diff, and report the diff, the scan and the build to the hubnode; never push |
| `/jig:relay` | 0.15.0 | owner only | Mark pasted text as a repo's hubnode's words, not the owner's, and open a thread that owes that hubnode a reply |
| `/jig:release` | 0.3.0 | owner only | Release this repo with jig release - its own build and version bump from .jig/process/scripts/release.sh, then a vX.Y.Z tag, then what .jig/process/scripts/publish.sh sends out |
| `/jig:repos` | 0.3.0 | owner only | List, register, rename, alias or remove the repos jig knows by name (~/.config/jig/repos.json), so staged files, inbox messages and pararepos can find them |
| `/jig:retro` | 0.3.0 | owner, or the model when the task calls for it | Before a release, settle the deferred findings and (for a milestone) the workarounds with the owner and write the release's retro record; at the end of a task, turn a repeated fix or discovery into a section of .jig/process/process.md, a line on a page, a decision record or a feedback report to jig, and triage the roadmap's No phase entries |
| `/jig:reviewer` | 0.18.0 | owner, or the model when the task calls for it | The reviewer - an adversarial fresh-context review of a job's diff (review-work) or of what changed since its last review (review-change), recorded with its blocking findings; and the read of a drafted spec against its sources (A draft) |
| `/jig:rig` | 0.14.0 | owner, or the model when the task calls for it | Show the repo's picture - what can start now, what waits on what, what waits on the owner, the roadmap's next step - then put one batch of decisions to the owner, and act on the answers |
| `/jig:send` | 0.15.0 | owner only | Show the reply to a relayed hubnode question in an approval window the owner edits and sends, then write it as one message into that repo's .jig/project/inbox/ |
| `/jig:sketcher` | 0.20.0 | owner, or the model when the task calls for it | Make this session a sketcher - a session that comes up with design material for one designer, in its own sub-folder of that designer's folder, for the designer and the owner to take in or not |
| `/jig:stage` | 0.3.0 | owner, or the model when the task calls for it | Stage a chat-born file (spec, doc, decisions, user story, feature request, roadmap change) for a jig repo, or resolve what sits in .jig/project/staging/ - land each in its target or drop it with a reason |
| `/jig:subnode` | 0.3.0 | owner, or the model when the task calls for it | Check in as a subnode - a session that takes one role (drafter, investigator, worker, reviewer, checker or publisher) on one job and works only in its worktree, or coordinates one family from a coordinator repo or represents one member of it, and reports back to the hubnode |
| `/jig:survey` | 0.3.0 | owner, or the model when the task calls for it | Inventory of this repo against the jig shape - stray documents, oversized always-loaded files, docs that drifted from the code, missing pieces |
| `/jig:update` | 0.3.0 | owner only | Bring a repo already running jig to this release - replace jig's own files (the checker, the rulesets, the templates), reinstall the hooks, carry out the page moves the owner approved in the findings record, and list what the repo's own files need by hand |
| `/jig:usher` | next | owner only | Set up this repo's optional modules (hosting, data, telemetry, licensing, capture, secrets) from the owner's own template repo, one module at a time, showing every command before it runs |
| `/jig:walkthrough` | next | owner only | Turn the steps a session just handed the owner into a walkthrough - one step at a time, with two buttons, "Done, next step" and "It didn't work" - and revise the steps left when one fails |
| `/jig:wave` | next | owner, or the model when the task calls for it | Plan a wave and start it on the owner's yes - run jig wave plan for the first wave or the roadmap scope named, read its findings against the specs, and put one launch card to the owner - what would collide, the shared files in merge order and the sessions it takes, with a recommendation |
| `/jig:worker` | 0.18.0 | owner, or the model when the task calls for it | The worker - build a job's spec in its worktree, prove it with evidence, hand off, fix blocking findings and resolve syncs, all in one session |

## Invariants

- `promises.md` I1
