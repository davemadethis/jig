# Commands

jig has two kinds of command. Skills are slash commands in Claude Code, like `/jig:reviewer`. The
checker's commands run anywhere as `python3 .jig/jig.py <command>`, by hand or from any agent
tool. Most skills are thin wrappers around the checker. Every command below either opens a
[job](glossary.md#job), moves one along to its [gate](glossary.md#gate), or keeps the repo's
records straight.

Only the owner runs the owner-only skills. The model never starts one on its own, so type it
yourself. Each one changes the repo, tags a release, writes your repo list, speaks for a
[hubnode](glossary.md#hubnode), lends your word, saves a designer's or a sketcher's record, or
files a report on jig.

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
- `/jig:survey` takes a read-only inventory of a repo against the jig shape, in the repo's own terms.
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
- `/jig:checker` runs the complete suite for a gate, a [batch](glossary.md#batch) or a release.
- `/jig:database` holds how to model a PostgreSQL database to jig's data rules, for a repo whose config sets `data`: a session loads it before a table, view, index, role or migration changes. See [data](data.md).
- `/jig:esp-idf` holds the base ESP-IDF conventions for ESP32-family boards: a session loads it for a task on firmware built with ESP-IDF.
- A repo that needs its own version of `/jig:database` or `/jig:esp-idf` copies the skill's folder to `.claude/skills/<name>/`, without the line under the frontmatter that points to the repo's copy, and sessions read that one. `/jig:update` shows how it differs from jig's.
- `/jig:subnode` checks a session in as a [subnode](glossary.md#subnode): one [role](glossary.md#role) on one job.
- `/jig:coordinator` settles a change that crosses a family's repos with each member's hubnode, from a coordinator repo: its hubnode coordinates the family coordinators, one subnode for each family is its coordinator, and each of that family's repos on this machine has a subnode of its own.
- `/jig:retro` settles a release's deferred findings (and, for a milestone, its workarounds) with you and writes the release's retro, which `jig release` waits for while any wait; at the end of a task it turns a repeated fix into a skill or a line of process.
- `/jig:walkthrough` turns the steps a session just handed you into one step at a time, with two buttons: "Done, next step" brings the next, and "It didn't work" asks what happened and revises the steps left. It runs only when you call it.

## The hubnode's

- `/jig:hubnode` starts your session as the hubnode: it owns [trunk](glossary.md#trunk), the [board](glossary.md#board) and merges.
- `/jig:rig` shows what can start, what waits on what, and what waits on you, then asks one batch of decisions. `/jig:rig auto` acts without asking where it can.
- `/jig:decide` draws one card of every decision open for you and every one you held, each block saying what it is, why it needs you and how the session recommends going, with Elaborate, Hold and Other (your own words) beside its options. It draws only when you call it, but for a grant's run card, on a plain-words request or a refused line; between calls a question is asked once.
- `/jig:grant --for 4h` (or `--until <time>`, `--wave <phase>/<scope>`, `--scope <phase>/<scope>`) lends your word to one node for that bound, over the repos `--repos` names: decisions, rulings, commits and merges, never push, release or publish. jig records and commits it from your line. `python3 .jig/jig.py grant --status` shows the live grant, `--review` what was done under it and what waits on you, and `--end` ends it. See [Grants](workflows.md#grants). **Owner-only.**
- `jig merge` deletes a merged job's branch on trunk's remote too.
- `jig send hubnode --job <job> --needs <need> <text>` writes a subnode's message for the hubnode into the trunk checkout's inbox; `jig watch` waits for a message that needs something, using no model. `jig watch off` and `on` turn waking off and on in a clone.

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
- `/jig:feedback` reports a bug in jig itself. It looks into the cause the way `/jig:investigator` does, and stages the report in the jig repo without patching your copy. **Owner-only.**
- `/jig:fix`, in the jig repo, turns staged feedback into specs.

## The checker

Setting up and checking:

- `python3 .jig/jig.py init --visibility public|private` writes the board (with the visibility the owner names; with no `--visibility` it refuses and writes nothing), the changelog, the glossary (`# Glossary`, `# Basic terms` and the repo's software product) and the roadmap's empty structure, and installs the hooks. A pararepo gets no roadmap: it plans from its metarepo's.
- `python3 .jig/jig.py install-hooks` rewrites the hooks.
- `python3 .jig/jig.py rules` runs the rules here, as the hook does.
- `python3 .jig/jig.py survey` inventories the repo against the jig shape, says which commit and job added each file it asks you to place, and lists each path a page names that trunk no longer has.
- `python3 .jig/jig.py update` lists jig's own files that differ from the installed plugin's, and what the repo's files need by hand. `--apply` refreshes jig's files and reinstalls the hooks. It converts nothing of yours.

Jobs, for the hubnode:

- `python3 .jig/jig.py open <name> --spec <path> --owns <files>` opens a job. It refuses while anything the spec waits on, by its own `after:`, its scope's or its phase's, isn't done, and names each. With `--draft` it opens a draft job, which waits on nothing, for a spec from files, a merge of specs or a feedback group's investigation: it lands, once its read is recorded, with no handoff note, gate or check. With `--allow-frozen "<system>: <owner's words>"` the job may change a system the map marks `frozen`. `open --dry-run <spec>…` opens nothing and prints what would collide if each spec opened now, as `wave plan` does, and what each still waits on.
- `python3 .jig/jig.py checkout review <job>`, `checkout check [<name>] [--at <ref>]` and `checkout publish <tag>` make the checkout a review, a check or a publish runs in. `jig reviewed`, `jig checked` and `jig export --check`, run there, remove it once the step is recorded. `checkout review` also prints the review packet, all a reviewer is given: the kind of review, the checkout, the spec, the diff's commands, the last review's findings and the command that records the verdict.
- `python3 .jig/jig.py share <job> <path>` adds a path to an open job's shares. On the job that owns the path, it moves it from that job's `owns` to its `shares`, so a second job may share it.
- `python3 .jig/jig.py reserve <job> <counter>` gives an open job another scarce number.
- `python3 .jig/jig.py mark <job> <state>` sets a job's state and commits `jobs.json` alone on trunk, as `board: <job> <state>`, with any board edit still uncommitted there, such as a `jig share`'s; other staged files stay out. A job already in that state commits nothing. Off trunk's branch it refuses.
- `python3 .jig/jig.py gate <job>` checks a handoff can merge and sets up its scratch checkout. It refuses a job whose handed-off commit has no recorded review, or one that left blocking findings.
- `python3 .jig/jig.py merge <job>` merges a gated job, or a draft job whose read is recorded, on the owner's word or a live grant's.
- `python3 .jig/jig.py rig` prints the repo's picture. Each `wave:` line is a roadmap scope's specs that can start on one yes, with the sessions starting them as one wave would start and the specs whose workers would start by reading; `/jig:rig` offers it as one decision, the first one with its plan, and `/jig:wave` goes straight to that card. Under Running it names each spec in flight that no open job builds: its newest handoff note is partial.
- `python3 .jig/jig.py wave plan <phase>/<scope>` works out how that wave should run, from its specs as they are now. It lists what would collide: a path no [system](glossary.md#system) claims, a lockfile two specs change, a wait between specs whose Touches don't meet, a file an open job owns or changed. Then it shows each job's queue slot number and its worker's, reviewer's and checker's settings, the files the jobs share in merge order (append-only where every spec's Touches line for it says `append`, `only gains` or `only adds`, or the config's `append_files` lists it), and how many sessions it takes. It writes only `.git/jig/wave-plan.json`, untracked, and decides nothing.
- `python3 .jig/jig.py wave started <spec>…` records that each spec's worker is started, and with `--not "<reason>"` why it isn't. A wave starts when its first job opens or its first worker is recorded. Opening or starting a spec that had a reason clears the wave's other reasons too. With no spec it prints those still missing, which the [plugin's hooks](hooks.md#plugin-hooks) show the hubnode. The record is `.git/jig/wave-workers.json`, untracked.

Jobs, for anyone:

- `python3 .jig/jig.py status`, on a job's branch, prints that job's entry above the board. It lists the jobs, their states, and how far behind trunk each is, then every other worktree in jig's folder: what it is for, or nobody's, and what it holds.
- `python3 .jig/jig.py next` names each job's next step and who takes it, and the tests its change runs: its systems' tests, then those of the systems that depend on them. A step in a new session, and a draft's read, says `start it now`: the hubnode starts it without asking. A job's review names a fresh context and who starts it: the worker, or the investigator in its fix round. The worker starts a job's first investigator too; a job blocked after that names the owner, who says whether a second runs. With no job named, on trunk, it names each spec in flight that no open job builds.
- `python3 .jig/jig.py roles` prints each role's [tier](glossary.md#tier) and [effort](glossary.md#effort).
- `python3 .jig/jig.py flows` prints each [workflow](glossary.md#workflow)'s steps.
- `python3 .jig/jig.py sync` brings trunk into a job.
- `python3 .jig/jig.py cites` lists the rows of `.jig/product/cites.json` whose cited text changed, is missing, sits behind a newer tag of the cited repo, or is in a repo not on this machine. `cites stamp <cite>` re-stamps a row once someone has read the change (`--hold <tag>` moves a held row), and `cites path <cite>` prints where a held row's file is at its tag, filled under `.git/jig/` and never committed.
- `python3 .jig/jig.py links` lists what ties this repo to others and isn't settled: cited text either side hasn't re-read, waits on another repo's item with both states and the scopes waited on, rings of waits, waits on nothing, moves left half done, one item in two repos, a roadmap entry in none, and repos not on this machine. `--all` lists the same for every repo tied to this one, directly or through another. It refuses nothing.
- `python3 .jig/jig.py reviewed` records that a commit had its review. A job's reviewer runs it in the review checkout, with its findings on stdin (`--findings`); the job's worktree can't record that review or replace it.
- `python3 .jig/jig.py checked` records that the complete check passed.
- `python3 .jig/jig.py handoff` writes the handoff note.
- `python3 .jig/jig.py queue -- <command>` runs a test or check in one of the machine's slots, shared by every repo on it, so parallel jobs don't fight for cores. Inside a run, `queue --token -- <command>` holds one of the machine's tokens while one section runs. The command finds the slot its run holds in `JIG_QUEUE_SLOT`, for a build cache per slot. With no command it prints the settings (`~/.config/jig/queue.json`) and every run.
- `python3 .jig/jig.py reading-list <files>` lists the systems those files belong to, with their pages and tests, then the pages to read before touching them, the ideas still open on them, and the decision records in force on them.
- `python3 .jig/jig.py systems [<system, page or path>]` queries `.jig/product/systems.json`: a system's page, code, tests, subsystems and neighbours, and whether its page is a board or a deep subsystem, or the systems claiming a file. `jig docmap` is its older name.
- `python3 .jig/jig.py ideas [--label <term>]` lists the ideas still to research, with their labels. In a metarepo it lists its pararepos' too.

Records:

- `python3 .jig/jig.py decision <n>` prints a decision record and its chain of replacements (`12`, `D-0012` or its path; `idea-03` for an idea); a deleted one is read from git, with the record that superseded it. `--page <page>` prints each record whose Touches names the page, or a term on it.
- `python3 .jig/jig.py glossary "<term>"` prints a glossary term: where it sits (product, feature), its definition, its fields and the repo that controls it. `glossary add "<term>" --text <t> [--under <product>[/<feature>]]` writes a term in its sorted place, and `--repo <repo|none> --kind <software|hardware>` writes a product. The glossary is one form: the `# Glossary` title, `# Basic terms`, then a product per `#` with its `Repo:` and `Kind:` lines, a feature per `##`, a term per `###`. `jig merge` re-sorts it.
- `python3 .jig/jig.py roadmap` prints the [roadmap](glossary.md#roadmap)'s states, each phase with its type (Prototype, Pilot or Production). `--product`, `--phase`, `--type`, `--state` and `--owner` narrow what it prints, each repeatable. `jig roadmap show` prints what they choose as a chart with no dates, each scope one column past what it waits on, one band per phase past 100 columns (`--width`). `--json` prints the records they choose as JSON, each with its key and state, and `--id <id>` only the phase, scope or No phase list named. In a [pararepo](glossary.md#pararepo) whose metarepo has a roadmap it prints that one, and says so when the metarepo isn't on this machine. Each scope lists its entries in order with their states, read on the trunk of the repo whose [item](glossary.md#item) each is, or `not reached` where that repo isn't on this machine, each by its item's name; `--json` gives each its id and `name`. `--draft` and `--edit` change it: a JSON draft, checked and written. Run in the trunk checkout on a trunk with no roadmap, it commits the roadmap's empty structure first, as the other commands that read the roadmap do.
- `python3 .jig/jig.py roadmap hold <phase>/<scope> <entry>…` (or `"No phase"`) adds entries to the end of what a scope or No phase holds, each an item's id, given as the id or the item's file: a staged doc it gives an id if it has none and tracks with `git add -f`, with the folder of attachments beside it when it has one. Holding in a scope an entry No phase holds moves it there (placing it): the No phase record goes, and a wait on the entry follows it as `<phase>/<scope>/<id>`. `roadmap unhold` takes them off and untracks a staged doc, leaving the file. Both stage the change, in the trunk checkout, for you to commit on trunk. In a [pararepo](glossary.md#pararepo) planning from its metarepo, `hold`, `unhold`, `draft` and `edit` refuse: you stage a `kind: roadmap` file in the metarepo.
- `python3 .jig/jig.py item id <file>…` gives each [item](glossary.md#item) with no id a ULID, in any checkout on any branch, and prints each item's id. `item show <id>…` prints each item's name and id, the repo whose trunk has the item, its file, state and every scope or No phase list holding it. `item split <id> --into <file>…` and `item join <id>… --into <file>` replace items with new ones naming where they came from (`split-from:`, `joined-from:`), the roadmap's entries and waits following, in one commit on trunk. In a pararepo whose metarepo's roadmap holds the old id, it prints the change to stage there.
- `python3 .jig/jig.py roadmap draft` writes this repo's roadmap to a draft outside the tree. `roadmap edit` checks the draft
  and writes it in the trunk checkout, for you to commit on trunk, naming each entry it added to a scope or list or removed from one.
- `python3 .jig/jig.py staging` lists staged files. `resolve` lands one and `drop` deletes one. A file the roadmap holds, in a [pararepo](glossary.md#pararepo) its metarepo's, leaves in one trunk commit naming its id, and its entry stays: `resolve` moves it into the specs folder as the same item, or ends it where it lands, and `drop` needs `--reason "<your words>"`, which the commit carries, and takes the entry out; in a pararepo it stays in the metarepo's roadmap, read as cancelled, until you take it out there. A file for another repo moves into that repo's staging, a held one by its own commit. A staged doc's folder of attachments (`x/` beside `x.md`) goes with it: beside the landed spec or page, its links rewritten, or gone with a drop; `staging` lists a folder with no doc of its name.
- `python3 .jig/jig.py inbox` prints the hubnode's unread messages and marks them read.
- `python3 .jig/jig.py schema check [--dump <file>]`, in a repo whose config sets `data`, reads a schema-only dump of the development database (`pg_dump --schema-only` of `$DATABASE_URL`, or the variable `data.url_env` names) and fails naming each [data rule](data.md) it breaks and the object; `--dump` reads a file instead. It never passes having read nothing. A config still holding `data.production_host` is told the key is no longer read and can be deleted.
- `python3 .jig/jig.py schema setup [--existing]` creates `data.schema` in the development database at `$<url_env>` and marks it `jig development <mark>`, or takes the mark a schema already carries, and records the mark in `.git/jig/dev-database`; D19 fails a database without it. A clone already recording another mark is refused until that file is deleted. `--existing` marks a schema that already holds tables, on the owner's word that it is the development database.
- `python3 .jig/jig.py release` runs the repo's release and tags it, once the version's retro (`/jig:retro`) has settled the deferred findings, when any wait.
- `python3 .jig/jig.py export [<public>] [<tag>]` [exports](workflows.md#exports) a release tag (default the newest) to a public (needed only when the repo exports to several): the public files, private spans cut, scanned and built on their own, committed and tagged in the public's clone under your GitHub name and no-reply address, never pushed. A public whose files the release left unchanged gets no commit and no tag. `export --check [<public>] [<tag>]` exits 0 only when each public's clone at the tag is that export, file for file, or the release left it unchanged; to check several at once, name the tag. In a private repo that exports, `release` stops after the tag and names the export.

Across repos:

- `python3 .jig/jig.py repos` lists, or adds to, where your repos live, with what each one is (meta, para or ortho; `?` with `(unreadable here)` for a checkout that can't be read) and its token, a line per [family](glossary.md#family) giving its name, head and members, and where `/jig:introduce` keeps introductions. The families are read from the repos' own configs. Inside a family repos name each other plainly, and outside it each is its token (`rules-workflow.md`, What a push may hold).
- `JIG_PATHS`, an environment variable, tells every command where this host keeps the folders the repos list names, for a session that sees them mounted somewhere else (a cloud session linked to your computer, a container): `<your path>=<its folder here>`, pairs separated by `;`, beside `JIG_CONFIG`, which names the list itself. A path that is here is used as it is. The list only ever holds your own paths, so one given as a mount is saved as yours. `repos`, `designer` and `sketcher` print each pair in force, and the last two refuse to make a folder in place of one of yours that can't be found.
- `python3 .jig/jig.py privacy` shows what a refused push holds and what to write instead of each find; it changes nothing. `--allow <code> --why "…"` lets that one push through, on the owner's word. `privacy identity` shows the GitHub name and no-reply address every commit would carry on this computer, and the names, emails, home folders and usernames every commit is searched for; its `--apply` sets them and writes the token key once, `--home <path>` adds another machine's home folder. `privacy history` lists every find in every branch and tag of this repo, and in its GitHub releases with `gh`, read-only; `--replacements` writes a history rewrite's replacements file and mailmap to `~/.config/jig/cleanup/<token>/`, never into a repo, and ends by naming the rule for the one trunk commit after the rewrite that rewrites the hash on each handoff note's `Commit:` line (`rules-workflow.md`, After a history rewrite).
- `python3 .jig/jig.py sketcher <repo> [--product <name>] --name <slug>` makes a sketcher's folder, `sketches/<slug>/`, in that designer's folder, which must be readable here. It writes nothing to the repos list.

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
| `checked` | 0.13.0 | checker | Record that the complete check passed on HEAD |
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
| `item` | 0.21.0 | hubnode, drafter | Items (staged files and specs): give ids, show, split or join them |
| `inbox` | 0.15.0 | hubnode, a hook | Print unread messages and mark them read, or check headers |
| `designer` | 0.17.0 | owner (`/jig:designer`) | Make this session the designer for a repo: its folder, the pointer, the facts |
| `sketcher` | 0.20.0 | a sketcher (`/jig:sketcher`) | Make this session a sketcher for a designer: its own sub-folder of the designer's folder |
| `repos` | 0.3.0 | owner (`/jig:repos`) | List, add to or remove from where your repos live (user config) |
| `update` | 0.3.0 | owner (`/jig:update`) | Refresh jig's own files from the installed plugin and list what the repo's files need by hand (dry run) |
| `rig` | 0.14.0 | hubnode (`/jig:rig`) | The repo's picture: what can start, what waits on what and on the owner |
| `privacy` | 0.20.0 | owner, hubnode | What a refused push holds and what to write instead, the owner's permit for one push, the history's finds |
| `export` | next | hubnode, publisher | A private repo's export: write a release to one of its publics, or check each |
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
| `mark` | `--batch` | 0.13.0 | Gated, its complete check owed by one run on trunk after the batch merges |
| `checked` | `--tier` | 0.13.0 | The tier the check ran at |
| `checked` | `--effort` | 0.13.0 | The effort it ran at |
| `checked` | `--seconds` | 0.13.0 | How long it took |
| `checked` | `--trace` | 0.13.0 | On trunk: the merges since the last complete check, and the bisect that finds the one breaking COMMAND |
| `queue` | `--full` | 0.15.0 | The complete check: marked so in the listing and the record |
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
| `links` | `--all` | next | The same for every repo tied to this one |
| `links` | `--json` | next | The same as JSON: `open`, `scopes`, `not_reached` |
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
| `roadmap` | `--json` | 0.17.0 | Print the records the filters choose as JSON, each with its key and state |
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
| `rig` | `--json` | 0.14.0 | The picture as JSON |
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
| `export` | `--check` | next | Compare each public's clone at the tag with the export |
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
| `/jig:checker` | 0.18.0 | owner, or the model when the task calls for it | The checker - fixed commands run from files alone, never in the trunk checkout - the complete suite in a gate's checkout or the check checkout jig made for a batch or a release, recorded with jig checked; the trace of a failed batch to its merge; a survey run |
| `/jig:checkpoint` | next | owner only | Bring a designer's or a sketcher's record and handoff up to date with the current session, before a compaction or a change of direction |
| `/jig:coordinator` | next | owner, or the model when the task calls for it | The coordinator - settle a change that crosses a family's repos with each member's hubnode, from the coordinator repo, as the family's head needs - blind positions, one package, two rounds, then carrying it out until every part lands |
| `/jig:database` | next | owner, or the model when the task calls for it | Model a PostgreSQL database to jig's data rules (rules-data.md) - schema and names, the owner's word on every new table, the dataset pair, roles and keys |
| `/jig:decide` | next | owner, or the model when the task calls for it | Draw one decision card of every decision open for the owner and every held one - each block What, Why and How, a recommended option, Elaborate, Hold and Other on each, one combined reply - or numbered text where the host can't draw a card |
| `/jig:designer` | 0.17.0 | owner only | Make this session a designer - the design session outside a repo, of any kind, that keeps the owner's record of the repo's product or of one thing designed in it, and reaches the repo only by staging and the inbox |
| `/jig:drafter` | 0.18.0 | owner, or the model when the task calls for it | The drafter - turn a task request into a spec before anything is built, or merge several specs or reports that build one thing into one spec; also writes a survey's plan and a redocument's remap |
| `/jig:esp-idf` | next | owner, or the model when the task calls for it | Base ESP-IDF conventions for ESP32-family boards - GPIO, build, flash, PSRAM |
| `/jig:feedback` | 0.3.0 | owner only | Report a bug in the jig tool itself (.jig/jig.py, its rulesets in .jig/process/rules/, its hooks, or a skill) for the plugin owner |
| `/jig:fix` | 0.5.0 | owner, or the model when the task calls for it | In the jig repo, start the Feedback workflow on the reports other repos staged - group them by root cause, sort each group (an obvious flaw goes straight into a spec, the rest to the investigator against jig's own code), and turn each into a spec, a drop with its reason shown, or a note of what's missing |
| `/jig:grant` | next | owner only | The owner lends their word to one node for a bound - a duration, a time, a wave or a scope - over the repos named, never for push, release or publish |
| `/jig:hardware` | 0.3.0 | owner, or the model when the task calls for it | Spec a board from a hardware definition the owner supplies, as its own page under docs/, in a folder named for the board once it holds files, check it against the code, and list the skills that fit it |
| `/jig:help` | 0.18.0 | owner, or the model when the task calls for it | Guide a person through the jig commands they type themselves, grouped by when each is needed, the phrases that do everything else, and the one command this repo needs now |
| `/jig:hubnode` | 0.3.0 | owner, or the model when the task calls for it | Run the hubnode session for a repo with parallel jobs - the owner's session, which owns trunk, the board, worktrees, gates and merges, and assigns each step to a role |
| `/jig:init` | 0.3.0 | owner only | Set up the jig system in the current repo |
| `/jig:introduce` | next | owner only | Introduce this session to the sessions the owner tags, so they message each other directly - a hubnode and its family's coordinator, or a coordinator and every hubnode of its family - starting that coordinator where none runs, from the coordinator repo's hubnode |
| `/jig:investigator` | 0.18.0 | owner, or the model when the task calls for it | The investigator - investigate a cause before any diff exists (whys, givens tagged seen or assumed, one layer up, workaround or correction) and end with the spec for what it found |
| `/jig:publisher` | 0.22.0 | owner, or the model when the task calls for it | The publisher - in the release of a private repo that exports, export the release tag to a public's clone with jig export, read every changed line of the public diff, and report the diff, the scan and the build to the hubnode; never push |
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
| `/jig:survey` | 0.3.0 | owner, or the model when the task calls for it | Read-only inventory of this repo against the jig shape - stray documents, oversized always-loaded files, docs that drifted from the code, missing pieces |
| `/jig:update` | 0.3.0 | owner only | Bring a repo already running jig to this release - replace jig's own files (the checker, the rulesets, the templates), reinstall the hooks, carry out the page moves the owner approved in the findings record, and list what the repo's own files need by hand |
| `/jig:usher` | next | owner only | Set up this repo's optional modules (hosting, data, telemetry, licensing, capture, secrets) from the owner's own template repo, one module at a time, showing every command before it runs |
| `/jig:walkthrough` | next | owner, or the model when the task calls for it | Turn the steps a session just handed the owner into a walkthrough - one step at a time, with two buttons, "Done, next step" and "It didn't work" - and revise the steps left when one fails |
| `/jig:wave` | next | owner, or the model when the task calls for it | Plan a wave and start it on the owner's yes - run jig wave plan for the first wave or the roadmap scope named, read its findings against the specs, and put one launch card to the owner - what would collide, the shared files in merge order and the sessions it takes, with a recommendation |
| `/jig:worker` | 0.18.0 | owner, or the model when the task calls for it | The worker - build a job's spec in its worktree, prove it with evidence, hand off, fix blocking findings and resolve syncs, all in one session |
