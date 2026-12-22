# Commands

jig has two kinds of command. Skills are slash commands in Claude Code, like `/jig:reviewer`. The
checker's commands run anywhere as `python3 .jig/jig.py <command>`, by hand or from any agent
tool. Most skills are thin wrappers around the checker. Every command below either opens a
[job](glossary.md#job), moves one along to its [gate](glossary.md#gate), or keeps the repo's
records straight.

Only the owner runs the owner-only skills. The model never starts one on its own, so type it
yourself. Each one changes the repo, tags a release, writes your repo list, speaks for a
[hubnode](glossary.md#hubnode), lends your word, or files a report on jig.

## Where to start

- `/jig:help` names the commands you type yourself, grouped by when you need each, the phrases that do everything else, and the one command the repo needs now. It changes nothing.

## Setting a repo up

- `/jig:init` sets jig up in a new or small repo. It writes the `.jig/` folder and installs the git hooks. **Owner-only.**
- `/jig:survey` takes a read-only inventory of a repo against the jig shape, in the repo's own terms.
- `/jig:adopt` writes a staged plan for bringing an existing repo onto jig, for you to approve before anything moves. **Owner-only.**
- `/jig:update` brings a repo already on jig up to a newer plugin. It's a dry run first, and it asks before touching your files. **Owner-only.**
- `/jig:redocument` converts a repo's pages to the current [page contract](glossary.md#page-contract) in one supervised pass. **Owner-only.**
- `/jig:hardware` writes a circuit's page from a hardware definition you supply, and installs the skills it needs.

## Day to day

- `/jig:drafter <task>` writes the [spec](glossary.md#spec) before anything is built.
- `/jig:investigator <symptom>` looks into the cause before any fix exists.
- `/jig:worker` builds a job's spec, hands it off, and fixes what review finds.
- `/jig:reviewer` gives the diff a fresh-context review, once per [handoff](glossary.md#handoff).
- `/jig:checker` runs the complete suite for a gate, a [batch](glossary.md#batch) or a release.
- `/jig:subnode` checks a session in as a [subnode](glossary.md#subnode): one [role](glossary.md#role) on one job.
- `/jig:coordinator` settles a change that crosses a family's repos with each member's hubnode, from a coordinator repo: its hubnode coordinates the family coordinators, and each subnode is one family's coordinator.
- `/jig:retro` settles a release's deferred findings (and, for a milestone, its workarounds) with you and writes the release's retro, which `jig release` waits for while any wait; at the end of a task it turns a repeated fix into a skill or a line of process.

## The hubnode's

- `/jig:hubnode` starts your session as the hubnode: it owns [trunk](glossary.md#trunk), the [board](glossary.md#board) and merges.
- `/jig:rig` shows what can start, what waits on what, and what waits on you, then asks one batch of decisions. `/jig:rig auto` acts without asking where it can.
- `/jig:decide` draws one card of every decision open for you and every one you held, each block saying what it is, why it needs you and how the session recommends going, with Elaborate, Hold and Other (your own words) beside its options. It draws only when you call it, but for a grant's run card, on a plain-words request or a refused line; between calls a question is asked once.
- `/jig:grant --for 4h` (or `--until <time>`, `--wave <phase>/<scope>`, `--scope <phase>/<scope>`) lends your word to one node for that bound, over the repos `--repos` names: decisions, rulings, commits and merges, never push, release or publish. jig records and commits it from your line. `python3 .jig/jig.py grant --status` shows the live grant, `--review` what was done under it and what waits on you, and `--end` ends it. See [Grants](workflows.md#grants). **Owner-only.**
- `/jig:stubnode` starts a session on a second machine as a [stubnode](glossary.md#stubnode): it works the scopes the hubnode hands it.
- `jig node hubnode --why "<your words>"` and `jig node stubnode <name> --why "<your words>"` say which node a clone is, and install the hooks if the clone has none. Your words are the start that lets the nodes message each other without asking you. `jig node covers` says whether trunk's unpushed commits only hand scopes over, pause them or add rework, which that start covers.
- `jig open <job> --scope <phase>/<scope> --node <name>` hands a scope to a stubnode. `jig pause` and `jig done-elsewhere` tell it what to skip. `jig take <job>`, on the stubnode, prints what to build next, and first removes the clean worktree and branch of any scope the hubnode merged. `jig merge` deletes a merged job's branch on trunk's remote too.
- `jig send <node> --job <job> --needs <need> <text>` messages another node through the repo; `jig watch` waits for a message that needs something, using no model. `jig watch off` and `on` turn waking off and on in a clone.

## Across chats

- `/jig:stage` sends a file from this chat to a repo's [staging](glossary.md#staging), or resolves what's staged there.
- `/jig:repos` lists, adds, renames, aliases or removes the repos jig knows by name. A listed name is the repo's own: on trunk, adding or renaming writes it into the repo's board, staged for the owner to commit. **Owner-only.**
- `/jig:relay <repo> <text>` marks pasted text as that repo's hubnode talking, in another chat, and a reply is owed. **Owner-only.**
- `/jig:send` shows the reply for you to edit and send, then drops it in the repo's [inbox](glossary.md#inbox). **Owner-only.**
- `/jig:introduce` introduces this chat to the chats you tag in it, so a hubnode and its family's coordinator message each other directly ([Coordinators](workflows.md#coordinators)). **Owner-only.**
- `/jig:designer <repo>` makes this chat the repo's [designer](glossary.md#designer), in a repo of any kind; `--product <name>` makes it the designer of one thing designed in the repo. Two designers pointing at one folder are refused, naming both, with the way out: one drops its pointer (`--drop`, which leaves its folder) and becomes the other's sketcher, or takes a folder of its own (`--folder`); `jig repos` flags such a pair. **Owner-only.**
- `/jig:sketcher` makes this chat a [sketcher](glossary.md#sketcher) for a designer. You needn't type it: say "you're the sketcher for the widget in fw".

## Release and feedback

- `/jig:release` builds and tags a version, the way this repo ships. The first time, it writes the release script with you. **Owner-only.**
- `/jig:feedback` reports a bug in jig itself. It looks into the cause the way `/jig:investigator` does, and stages the report in the jig repo without patching your copy. **Owner-only.**
- `/jig:fix`, in the jig repo, turns staged feedback into specs.

## The checker

Setting up and checking:

- `python3 .jig/jig.py init --visibility public|private` writes the board (an orthorepo's: `kind: ortho`, with the visibility the owner names; with no `--visibility` it refuses and writes nothing), the changelog, the glossary (`# Glossary`, `# Basic terms` and the repo's software product) and the roadmap's empty structure, and installs the hooks. A pararepo gets no roadmap: it plans from its metarepo's.
- `python3 .jig/jig.py install-hooks` rewrites the hooks.
- `python3 .jig/jig.py rules` runs the rules here, as the hook does.
- `python3 .jig/jig.py survey` inventories the repo against the jig shape; in a metarepo, it also lists what it holds that is one pararepo's.
- `python3 .jig/jig.py update` lists what's needed to reach the current layout, a single decision log's conversion to records included. `--apply` does it.

Jobs, for the hubnode:

- `python3 .jig/jig.py open <name> --spec <path> --owns <files>` opens a job. With `--draft` it opens a draft job, for a spec from files, a merge of specs or a feedback group's bug: it lands, once its read is recorded, with no handoff note, gate or check.
- `python3 .jig/jig.py checkout review <job>`, `checkout check [<name>] [--at <ref>]` and `checkout publish <tag>` make the checkout a review, a check or a publish runs in. `jig reviewed`, `jig checked` and `jig export --check` remove it once the step is recorded.
- `python3 .jig/jig.py share <job> <path>` adds a path to an open job's shares.
- `python3 .jig/jig.py reserve <job> <counter>` gives an open job another scarce number.
- `python3 .jig/jig.py mark <job> <state>` sets a job's state.
- `python3 .jig/jig.py gate <job>` checks a handoff can merge and sets up its scratch checkout.
- `python3 .jig/jig.py merge <job>` merges a gated job, or a draft job whose read is recorded, on the owner's word or a live grant's.
- `python3 .jig/jig.py rig` prints the repo's picture. Each `wave:` line is a roadmap scope's specs that can start now, with the sessions starting them as one wave would start; `/jig:rig` offers it as one decision.

Jobs, for anyone:

- `python3 .jig/jig.py status` lists the jobs, their states, and how far behind trunk each is, then every other worktree in jig's folder: what it is for, or nobody's, and what it holds.
- `python3 .jig/jig.py job` prints this branch's entry on the board.
- `python3 .jig/jig.py next` names each job's next step and who takes it, and the tests its change runs: its systems' tests, then those of the systems that depend on them.
- `python3 .jig/jig.py roles` prints each role's [tier](glossary.md#tier) and [effort](glossary.md#effort).
- `python3 .jig/jig.py flows` prints each [workflow](glossary.md#workflow)'s steps.
- `python3 .jig/jig.py sync` brings trunk into a job.
- `python3 .jig/jig.py reviewed` records that a commit had its review.
- `python3 .jig/jig.py checked` records that the complete check passed.
- `python3 .jig/jig.py handoff` writes the handoff note.
- `python3 .jig/jig.py queue -- <command>` runs a test or check in one of the machine's slots, shared by every repo on it, so parallel jobs don't fight for cores. Inside a run, `queue --token -- <command>` holds one of the machine's tokens while one section runs. With no command it prints the settings (`~/.config/jig/queue.json`) and every run.
- `python3 .jig/jig.py reading-list <files>` lists the systems those files belong to, with their pages and tests, then the pages to read before touching them, the ideas still open on them, and the decision records in force on them.
- `python3 .jig/jig.py systems [<system, page or path>]` queries `.jig/product/systems.json`: a system's page, code, tests, subsystems and neighbours, and whether its page is a board or a deep subsystem, or the systems claiming a file. `jig docmap` is its older name.
- `python3 .jig/jig.py ideas [--label <term>]` lists the ideas still to research, with their labels. In a metarepo it lists its pararepos' too.

Records:

- `python3 .jig/jig.py decision <n>` prints a decision record and its chain of replacements (`12`, `D-0012` or its path; `idea-03` for an idea); a deleted one is read from git, with the record that superseded it. `--page <page>` prints each record whose Touches names the page, or a term on it.
- `python3 .jig/jig.py glossary "<term>"` prints a glossary term: where it sits (product, feature), its definition, its fields and the repo that controls it. `glossary add "<term>" --text <t> [--under <product>[/<feature>]]` writes a term in its sorted place, and `--repo <repo|none> --kind <software|hardware>` writes a product. The glossary is one form: the `# Glossary` title, `# Basic terms`, then a product per `#` with its `Repo:` and `Kind:` lines, a feature per `##`, a term per `###`. `jig merge` re-sorts it.
- `python3 .jig/jig.py roadmap` prints the [roadmap](glossary.md#roadmap)'s states, each phase with its type (Prototype, Pilot or Production). `--product`, `--phase`, `--type`, `--state`, `--owner` and `--label` narrow what it prints, each repeatable. `jig roadmap show` prints what they choose as a chart with no dates, each scope one column past what it waits on, one band per phase past 100 columns (`--width`). `--json` prints the records they choose as JSON, each with its key and state, and `--id <id>` only the phase, scope or No phase list named. Each scope lists its entries in order with their states, each by its [item](glossary.md#item)'s name; `--json` gives each its id and `name`. `--draft` and `--edit` change it: a JSON draft, checked and written. Run in the trunk checkout on a trunk with no roadmap, it commits the roadmap's empty structure first, as the other commands that read the roadmap do.
  `--label <term>` keeps the scopes and items carrying that [label](glossary.md#label), across every product,
  headed by the term's owner.
- `python3 .jig/jig.py roadmap hold <phase>/<scope> <entry>…` (or `"No phase"`) adds entries to the end of what a scope or No phase holds, each an item's id, given as the id or the item's file: a staged doc it gives an id if it has none and tracks with `git add -f`, with the folder of attachments beside it when it has one. Holding in a scope an entry No phase holds moves it there (placing it): the No phase record goes, and a wait on the entry follows it as `<phase>/<scope>/<id>`. `roadmap unhold` takes them off and untracks a staged doc, leaving the file. Both stage the change, in the trunk checkout, for you to commit on trunk. In a [pararepo](glossary.md#pararepo) planning from its metarepo, `hold` gives the item its id if it has none, commits it there, and puts the hold on its open roadmap proposal.
- `python3 .jig/jig.py roadmap record`, in a metarepo's trunk checkout, writes each pararepo item's end that a message brought (`jig inbox`) into the roadmap's `ended` records, staged for you to commit on trunk. A split or join puts the new ids in place, and a cancel takes the waits on it away.
- `python3 .jig/jig.py item id <file>…` gives each [item](glossary.md#item) with no id a ULID, in any checkout on any branch, and prints each item's id. `item show <id>…` prints each item's name and id, the repo whose trunk has the item, its file, state and every scope or No phase list holding it. `item split <id> --into <file>…` and `item join <id>… --into <file>` replace items with new ones naming where they came from (`split-from:`, `joined-from:`), the roadmap's holds and waits following, in one commit on trunk.
- `python3 .jig/jig.py roadmap --draft` writes the roadmap this repo plans from to a draft outside the tree, and
  names the headings this repo may change. `--edit` checks the draft and writes it: on trunk's checkout, or in a
  [pararepo](glossary.md#pararepo), on its open roadmap proposal in the metarepo.
- `python3 .jig/jig.py family` prints the repo's [family](glossary.md#family): its name, type, head and members, each with
  its kind, visibility and publics, who couldn't be reached and who disagrees; for a repo that exports, each public's
  state (whether each remote can be read by anyone and whether that fits its visibility, the newest export against the
  newest release, the open issues and pull requests on its remote, through `gh`, else "unknown"). In a mono family it
  then reports what the family has let sit: staged files and
  proposals with their ages, entries touching labelled work, two names for one thing, and what the metarepo holds
  that is one pararepo's ([What a metarepo holds](metarepos.md#what-a-metarepo-holds)). `status` and `rig` open
  with its first line.
- `python3 .jig/jig.py staging` lists staged files. `resolve` lands one and `drop` deletes one. A file the roadmap holds, in a [pararepo](glossary.md#pararepo) its metarepo's, leaves in one trunk commit naming its id, and its entry stays: `resolve` moves it into the specs folder as the same item, or ends it where it lands, and `drop` needs `--reason "<your words>"`, which the commit carries, and takes the entry out: in a pararepo, once the metarepo records the end. A file for another repo moves into that repo's staging, a held one by its own commit. A staged doc's folder of attachments (`x/` beside `x.md`) goes with it: beside the landed spec or page, its links rewritten, or gone with a drop; `staging` lists a folder with no doc of its name.
- `python3 .jig/jig.py inbox` prints the hubnode's unread messages and marks them read.
- `python3 .jig/jig.py schema check [--dump <file>]`, in a repo whose config sets `data`, reads a schema-only dump of the development database (`pg_dump --schema-only` of `$DATABASE_URL`, or the variable `data.url_env` names) and fails naming each [data rule](data.md) it breaks and the object; `--dump` reads a file instead. It never passes having read nothing. A config still holding `data.production_host` is told the key is no longer read and can be deleted.
- `python3 .jig/jig.py schema setup [--existing]` creates `data.schema` in the development database at `$<url_env>` and marks it `jig development <mark>`, or takes the mark a schema already carries, and records the mark in `.git/jig/dev-database`; D19 fails a database without it. A clone already recording another mark is refused until that file is deleted. `--existing` marks a schema that already holds tables, on the owner's word that it is the development database.
- `python3 .jig/jig.py release` runs the repo's release and tags it, once the version's retro (`/jig:retro`) has settled the deferred findings, when any wait.
- `python3 .jig/jig.py export [<public>] [<tag>]` [exports](workflows.md#exports) a release tag (default the newest) to a public (needed only when the repo exports to several): the public files, private spans cut, scanned and built on their own, committed and tagged in the public's clone under your GitHub name and no-reply address, never pushed. `export --check [<public>] [<tag>]` exits 0 only when each public's clone at the tag is that export, file for file; to check several at once, name the tag. In a private repo that exports, `release` stops after the tag and names the export.

Across repos:

- `python3 .jig/jig.py repos` lists, or adds to, where your repos live, with the kind each one's config says, its family name and its token, and where `/jig:introduce` keeps introductions. `repos family <name> <repo>…` gives those repos one family name, `--remove` takes it off: inside a family repos name each other plainly, and outside it each is its token (`rules-workflow.md`, What a push may hold). It warns when a repo's `head`, `members` or `publics` names a repo outside its family.
- `python3 .jig/jig.py privacy` shows what a refused push holds and what to write instead of each find; it changes nothing. `--allow <code> --why "…"` lets that one push through, on the owner's word. `privacy identity` shows the GitHub name and no-reply address every commit would carry on this computer, and the names, emails, home folders and usernames every commit is searched for; its `--apply` sets them and writes the token key once, `--home <path>` adds another machine's home folder. `privacy history` lists every find in every branch and tag of this repo, and in its GitHub releases with `gh`, read-only; `--replacements` writes a history rewrite's replacements file and mailmap to `~/.config/jig/cleanup/<token>/`, never into a repo.
- `python3 .jig/jig.py sketcher <repo> [--product <name>] --name <slug>` makes a sketcher's folder, `sketches/<slug>/`, in that designer's folder. It writes nothing to the repos list.
- `python3 .jig/jig.py propose <spec> <slug>` opens a proposal branch on the [metarepo](glossary.md#metarepo).
- `python3 .jig/jig.py move-in --product <Name>` moves a pararepo's [roadmap](glossary.md#roadmap) into its metarepo's. It shows each step and its state. `--apply` does the next one.
- `python3 .jig/jig.py move <what> --to <repo>` moves a decision record, an idea, a page or a section to another repo of its family, both ends. It shows each step and its state. `--apply` does the next one.
