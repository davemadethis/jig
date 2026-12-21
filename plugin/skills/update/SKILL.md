---
name: update
description: Bring a repo already running jig to the current layout - move jig's files from old paths, rewrite the board, replace the tool files, reinstall the hooks, and carry out the moves the owner approved in the findings record. Shows the plan and asks before applying; never edits the repo's own files without a yes.
disable-model-invocation: true
---

An entry point: what its dry run finds starts the Survey workflow (`jig flows`) when it needs
a plan, which is the drafter's; the `--apply` and the fixes after it are the worker's.

Run the plugin's copy, not the repo's — the repo's is older and may have no `update`:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" update
```

That is a dry run. It changes nothing, and its exit code says what you have:

- **0, "up to date".** Say so. If it lists Repo files to review, show each as below and ask
  about each; otherwise stop. If it lists moves approved in `findings`, `--apply` carries them
  out, layout current or not.
- **0, a plan.** Show the plan: moves, files written from jig, removals, board edits, git
  state. Say each removal out loud — an old tool's script or rendered board, a merged entry,
  a review ledger's taken rows — since the diff is the only other place it shows. Ask. On a
  yes, run it again with `--apply`.
- **1, warnings.** Show each warning and what it means for the repo, and ask whether to go
  ahead. A warning is something `update` can leave as it is and still produce a working
  repo: a file at an old path, an unknown board key, a hook jig didn't write, code that names
  a moved path.
- **2, refused or blocked.** A refusal has a fix the owner knows: merge each open job
  (`jig merge`) or delete its entry from `.jig/project/jobs.json` on trunk, give each counter a
  `pattern` and `files`, move an untracked file out of a move's way, or update the plugin.
  Each worktree line names its own command — `git worktree remove` for one that is there,
  `repair` then `remove` for one that moved with the repo folder, `prune` for one that is gone,
  look then delete for a folder git doesn't know. Before any `remove` or delete, show what is
  uncommitted in it. Run each only on a yes; `update` runs none. A checkout jig made for a step
  (`gate-<job>`, `review-<job>`, `check-<name>`, `publisher-<tag>`, detached) isn't a refusal:
  the plan lists it as jig's scratch checkout and `--apply` removes it, naming the ignored files
  that go with it, unless it holds a tracked change, an untracked file that isn't ignored or a
  merge, which make it a refusal like the rest, naming each file. A refusing dry run still prints
  the plan below the refusal: show it too, so the owner sees what follows the fix. A block means the layout is one
  jig doesn't recognize. Say why the update would fail, then show the owner the drafted
  problem: the change to jig that would recognize it — which `LAYOUT` row, board default or
  `STEPS` entry to add, with a done-when the plugin owner can test. Save nothing; on the
  owner's word, the owner runs `/jig:feedback`. Apply nothing, and stop.

**Roles and workflows: jig's standard, in every repo.** A `workflow` key in
`.jig/process/config.json` (the old system's) is replaced with jig's standard, with no keep option and
no exception: an entry carries no reason, so nothing tells a one-run instruction written there
from a choice. The plan lists it under Removed with its old values and the standard; say both
out loud. An owner who wants other settings sets `roles` afterwards, each entry with a reason
(`.jig/process/rules/rules-workflow.md`, Workflow). A `roles` key is the new system's and stays as it is. jig's
retired AGENTS.md lines are jig's words, so the plan replaces each with the template line that
took its place, and `--apply` makes it (in a metarepo they are a job's, M4); the old `check:`
line waits, listed, until `check.sh` reads `--full`.

Under Repo files to review, a line of an always-loaded instruction file that runs a step in the
repo's own words (a node or role skill, a command that records a step, a tier or effort), and a
repo skill, command or agent that does one of jig's steps, are each shown with what owns that
step now. Ask about each: the owner rewords, keeps or retires it, and you edit a line only on
a yes. A custom skill is never edited or deleted by update, and nothing proposes deleting one;
a skill that does none of jig's steps is not listed at all.

Then, after the dry run, read this project's memory index, which the host loaded into the
session. List each entry that sets a model, tier or effort, says who runs a step or when to
merge, or names `jig workflow`, with what owns that step now (`jig roles`, the role or node,
`.jig/process/rules/rules-workflow.md` § Workflow). Retire an entry only on the owner's yes; jig.py never reads memory.

**Repo files to review** are the repo's own files an old convention left behind. Show each
one's proposed edit and ask about each; make it only on a yes.

**One answer per finding, recorded.** Each finding carries its id, `<kind>:<path>`, and its
recorded state. List the findings with their ids and take one answer for each: yes; defer, and
to where (`redocument`, a later job); or an exception, with the owner's reason in their words.
A recommendation is not an answer, and no question covers some findings and leaves the rest:
"apply the update?" answers the layout only. Record the answers on trunk in one commit, as
`findings` in `.jig/process/config.json` (`.jig/process/rules/rules-docs.md`, Documentation: The findings record):
`"approved"`, `"deferred: <where>"`, `"exception: <reason>"`. A deep page's exception is not a
`findings` entry: it is its folder in `deep_subsystems`, with the rationale. A `process`, `old-id`
or `ending` finding is jig's guess, answered only by an exception (an ending also by listing it
in `code_endings` in `.jig/product/systems.json`, as its line prints it): offer neither yes nor
defer for those. A systems map still at `.jig/process/systems.json` moves first, on its yes: `git mv
.jig/process/systems.json .jig/product/systems.json` in one trunk commit, since `--apply` refuses
until it has. Then run `--apply`: it carries out
each approved move itself — the `git mv`, the system's `page`, the `boards` entry, the entry
dropped — and prints what is left to you for the same commit: the references in other files,
`contract_paths`, the buffer claims. In a metarepo it lists the approved moves as a job's
(M4): ask the hubnode to open one and make them there. Everything else on
the list (an edit, a fold, a nest) you make by hand on its yes; jig acts on the record, never
on an answer in chat.

**Off their homes** (`.jig/process/rules/rules-docs.md`, Homes) is survey's list, in the dry run
too: a note, a report or its data, or a guide somewhere else; a principle, hard rule, invariant
or dependency list outside `.jig/product/promises.md`; a promise held only by prose; a systems map
still at `.jig/process/systems.json`. Question each one: propose its move, recommended, and ask for
an exception only where the repo gives a reason for one. Put them all to the owner as one
decision, asked once as `/jig:decide` says. Move nothing yourself: each approved move is made by hand.

Some of them are survey's home findings. A **rules** file off root: sort it line
by line by the test in `.jig/process/rules/rules-docs.md` (Homes): a rule every task needs into `AGENTS.md`, the
rest of how the repo is worked into `.jig/process/process.md` (from `.jig/process/templates/process.md`
when absent, and add `AGENTS.md`'s pointer line naming its trigger ("Before a release, read `.jig/process/process.md` § Release")), and only a fact the product must keep into `.jig/product/promises.md` (Invariants, under its system), its page pointing to it; repoint the lines named, delete it — but a package's own rules
file in a monorepo may stay on the owner's word, so ask before proposing the delete. A **copy** of jig's rules:
delete it and point what names it at the ruleset in `.jig/process/rules/` that holds it. A page at home but **off the page contract** (no lead paragraph, an invariant stated
on the page instead of in `.jig/product/promises.md`, the old Now / Rules / Checks shape) is fixed where it sits: show its problems and the
edit that answers each, and make it on a yes. A folder of **pages**: before the moves,
ask whether each page is a subsystem to nest under its system's folder rather than a system of
its own. Nest only system/subsystem: a page **below a subsystem** (survey's `deep`) folds into
its subsystem's page, unless the owner approves its folder for `deep_subsystems` with a rationale
as `.jig/process/rules/rules-docs.md` (Documentation) says; that entry lands on trunk on a yes. A page in the
**wrong shape**: a folder page with nothing else in its folder goes flat beside its parent's
page, and a flat page with a folder of its own name moves into it, each with its system's `page`
and `boards` entry; ask before each, and record each answer.
A **holder of the old page contract** (a check of the Now / Rules / Checks headings, a counter
over numbered headings, an always-loaded line that makes page rules bind or cites a page by
number) is listed with its fix and never proposed for deletion: it converts with the pages,
accepting both shapes while a `/jig:redocument` run is under way (`.jig/project/redocument.md` on
trunk) and the new one once no page is in the old shape. A counter that matches no line, with
no run under way, numbers nothing: the plan lists its removal under Removed and `--apply`
removes it from the board, which is jig's. Once no run is under way, the rest are edited where
they sit. A page
that **covers no file** is a section of the page above it: propose the fold, with every line it
touches, on a yes.
Then make every line the proposal names in one commit — the `git mv`s, the systems' pages,
`contract_paths`, the stale lines and, in a pararepo, a buffer claim per cached pointer. Carry
out each finding on a yes. Never propose adding a line that restates a ruleset in `.jig/process/rules/`: point at it.

**The project in the product** (`.jig/process/rules/rules-docs.md`, Documentation: Product and project) comes off
pages and out of decisions, one item at a time, each only on a yes. jig lists only what is
never product text, and searches no words: a heading like `## Status`, "phase 3" or "launch" in
old text is left alone unless the owner raises it.

- An **`## Undefined` entry** is listed as the held staged doc it would become. Ask per entry:
  parked work goes to No phase (the default); an open product question becomes an idea in
  `.jig/product/ideas/` that the page cites; a present-tense product fact goes into the page body,
  undated. Make the second and third by hand first. Then `jig update --apply --sweep` moves the
  rest to staged docs `no_phase` in `.jig/project/roadmap.json` holds, creating it when absent, and removes the emptied
  sections; a section holding other text stays, to move by hand. In a pararepo with no roadmap
  of its own it writes nothing and refuses: propose the product to the metarepo first (a
  glossary product with a `Repo:` line naming this repo), then `jig move-in`, then sweep again. The roadmap is trunk's (R5), so
  run it there; in a metarepo the pages are a job's (M4): ask the hubnode to open the job the
  run names, and run `--apply --sweep` again in its worktree, which removes the sections whose
  entries trunk's roadmap holds. A clean tree is required.
- A **page line** naming a spec, a handoff, the roadmap or a scope id in code quotes: propose
  the rewrite that drops the reference and keeps the product fact. A sentence that is all project leaves the
  page, and if its work is still live it becomes a held staged doc.
- A **decision record** the owner names as project scope (none is listed): sort it with them. A record
  is never edited; a new record replacing it deletes it, and git keeps it. **Split**: a new record replacing it keeps the product part, and the project
  part goes to the roadmap. **All project**: a new record replacing it says the choice is the
  roadmap's now, and the work, if still live, becomes a roadmap item. **Keep**: it is a product
  decision. Before `--merge-log`, a register row the owner strikes has `struck` in its Status cell,
  and the merge leaves it out; in a metarepo that edit is a job's and, like any register change
  before the merge, it takes a `CHANGELOG.md` line (M3). A row that a struck row supersedes is
  struck too, or the merge refuses: it would come back in force. A register section that is a
  delivery queue goes to the roadmap or is deleted before the merge.
- A **plan or register file** is listed with where its content goes: `TODO.md`, `BACKLOG.md`,
  `STATUS.md`, `PLAN.md` or a hand-written `ROADMAP.md` to `.jig/project/roadmap.json`; `FEATURES.md` to its
  systems' pages, each row's who and why to a decision record; a root `RULES.md`, `CONVENTIONS.md`,
  `CONTRIBUTING.md` sorted line by line by the test in `.jig/process/rules/rules-docs.md` (Homes), its overflow past
  `AGENTS.md`'s 40 lines to `.jig/process/process.md`. Propose each conversion;
  remove the file in the same change once all of it moved. A file that holds pages goes to
  `/jig:redocument`.

The **single log**, `.jig/product/decisions.md` with `.jig/product/ideas.md` beside it, is jig's
layout before records: `jig update --apply` converts it (STAMP 17), in two runs, like the folders.
The first installs the checker; the second writes a record per entry (numbered as its `D-NNN`,
its prose placed under Context, Decision and Consequences), an idea file per idea, `CHANGELOG.md`
from the log's release sections, a workaround record per `workarounds.md` row, a buffer claim per
open `buffer.md` row, and `deferred.md` moved whole to `.jig/process/deferred/before-records.md`,
and rewrites every citation of the log to its record's path. Show what it lists: each part of an
entry it couldn't place (left whole under `## Decision`), and each superseded entry it brought back
from git. In a metarepo the conversion commit is jig's own on trunk (M4 keeps it); its pararepos
read the old log as records all the same, and `jig sync` names their citations to rewrite.

A root **`CHANGELOG.md`** jig didn't write and a **decision register** (`DECISIONS.md`, or a metarepo's
page of decision rows) merge into records (`.jig/process/rules/rules-decisions.md`, Before records). Run
`jig update --merge-log` and show what it prints: where each row lands, each rejected row it
leaves out, each superseded row git couldn't say who accepted or when (check its record
before the commit), each piece with no home (it stays in its old file, to move by hand), the
`append_files` and counter rewrites, the files that still name the old ones, and
the records themselves. Say each removal out loud. On a yes:

- **in a metarepo**, the merge is a job, as any change to its files is: ask the hubnode to open
  one (`jig open merge-log --shares CHANGELOG.md <register>`), run `--apply --merge-log` in its
  worktree and commit there, and hand it off and merge it like any job. Then, on trunk,
  `--apply --merge-log` again rewrites the board (`append_files`, the counter): commit that;
- **elsewhere**, `--apply --merge-log` on trunk does all of it: commit it there.

Then, on a yes each, move what had no home and repoint the files it named. A refusal names rows whose records wouldn't
pass M2: show them, and fix the register with the owner first.

A **folder of decision records** (ADRs: one file per decision, `0001-slug.md`, each with a
status) merges the same way, into records, empty or already in use, its records taking the
next numbers. Show the numbers it appends, each record it leaves out or refuses (a status word jig
doesn't read, a superseder that isn't there, a numbered file with no status: fix those with the
owner first), each citation it rewrites and each it can't, the files still naming the folder,
what it keeps (a template, the index's prose), and each line of the new records the hook would
refuse. On a yes, `--apply --merge-log`, edit those lines, and commit.

The **glossary's** one form is the `# Glossary` title, then `# Basic terms`, then a product per
`#` with its `Repo:` and `Kind:` lines, a feature per `##` and a term per `###`.
`jig update --apply` adds the title to a glossary whose first heading is `# Basic terms`, changing
no other line. The hook runs trunk's checker, so the run installing the new one only says the
heading waits: commit it, then run `jig update --apply` again. `jig update --apply` also rewrites
each `Owner:` line as `Repo:` and `Kind: software`; where two products name one repo, it leaves
`Kind:` off both, so ask the owner which is the software and which the hardware, and write those
lines. In a metarepo both changes, the title and the `Owner:` rewrite, are a job's (M4): trunk's
run lists them and writes neither. Once that update is committed, open a job sharing
`docs/glossary.md` and `CHANGELOG.md`, run `jig update --apply` in its worktree, which makes
them and nothing else, and commit with a changelog line, the subject starting `GLOSSARY:`. A
glossary out of the form is reported and never re-formed: rebuilding it is the owner's call, a
change of its own.

A **glossary** in the README's `## Glossary` section, or in a root `GLOSSARY.md`: its home is
`docs/glossary.md`, since pages cite its terms and docs point only at docs. Show the owner
`jig update --glossary`: the terms it moves, under `# Basic terms` as `###` headings, below the
`# Glossary` title (a table moved as it is, listed with what else the one form refuses, to rebuild
before committing), and every line whose pointer to the old home it rewrites in the same change,
then the pointers it can't rewrite. On a yes, `jig update --apply --glossary`, and commit what it
staged. While trunk's checker is older than the title, as before this update is committed, the
move writes the glossary without it and says so; after both commits, `jig update --apply` adds it.
Then repoint, with the owner, each pointer it left. In a metarepo the move runs in a job's
worktree (M4):
`jig open glossary-move --shares README.md docs/glossary.md <the files it rewrites>`, the run
there, and one changelog line (`GLOSSARY: moved to docs/glossary.md`). Pararepos' citations of `<meta>/README.md § <term>` are theirs: each is named, with its new
home, at that pararepo's next `jig sync`.

The **AGENTS.md** lines are the few the template still needs there: the Rulebook line, a
Commands line for a `.jig/process/scripts/` file the repo has or this run adds, and a block jig retired
to replace with the Rulebook line, or delete when the line is already outside it. Show each line
with where it goes and make it only on a yes. Then read `AGENTS.md` against `.jig/process/rules/`: a
line that restates what a ruleset holds (where documents live, the docs shape, a board's page,
the job rules) is an old template line frozen in place; offer, one at a time, to replace it with
the template's line that points at the ruleset instead. Every other line is the repo's wording,
and there is no template diff to read.

**Metarepo pointers**, in a pararepo, are the cached metarepo pointers that dangle. Show each
line. One that names the commit that removed what it points to offers a buffer claim
in `.jig/project/buffer/`: ask, and add the claim as offered only on a yes (the next `jig release` proposes it). One the
repo never had is the metarepo's to fix, by `jig propose`. One that says "pending on <branch>"
was covered by a `pointers` or `proposal` answer whose branch the metarepo's trunk hasn't merged yet: offer
nothing, since it resolves when it merges. One that says "the metarepo's rewrite in <branch>
missed it" is merged and still dangling: offer its claim like any other. Never edit the metarepo
here.

**Contract removals**, beside it, are trunk commits that deleted or moved away a contract path
with nothing answering them. Each offers one buffer claim: add it only on a yes, and change
`contract_paths` for a moved file only on the owner's word.

## After `--apply`

`update` stages its changes, commits nothing, and runs `.jig/process/scripts/check.sh`. Then:

1. Fix the stale references in code with the owner, in the same uncommitted change, until the
   check passes. Those are the repo's files: you edit them with the owner; `jig.py` never does.
   Stale references in Markdown are worth fixing too — offer the list, don't sweep it unasked.
   A warning that a moved file finds paths from its own location (`$0`, `BASH_SOURCE`,
   `__file__`, `__dirname`, `import.meta.url`, ...) is code to fix the same way: its folder depth changed, so a
   `/..` count in that line is off. Offer the edit.
2. If `update` added `.jig/process/scripts/setup.sh`, fill it the way `/jig:init` does. Then name
   anything in the repo that already does its job by hand — a check script that borrows the
   main checkout's environment, `ln -s` steps in a skill — and offer to remove each once
   `setup.sh` covers it.
   If it added `.jig/project/roadmap.json`, the roadmap's empty structure, as a new `jig init` writes
   it, say so in one line and ask nothing: every stand-alone repo and metarepo keeps one,
   phases and items added later on the owner's word. A hand-written root `ROADMAP.md` holds it
   back: it is listed under the files to review, its content to move into `.jig/project/roadmap.json`
   first. A pararepo gets none: it plans from its metarepo's.
   If it converted `.jig/process/docmap.json` to `.jig/product/systems.json`, each page is a system
   now, its globs its code, its tests empty. Propose the tree to the owner
   (`.jig/process/rules/rules-systems.md`): each system's tests (the test files, or the suite's
   sections, that guard it; a test asserting a whole system's facts, a schema or a route table,
   among them), a subsystem nested where the conversion left it a system, `depends` where a
   change to one can break another, and a system for each code file survey lists in none. Make
   it on the owner's word, in its own commit on trunk.
   If it added `.jig/process/scripts/release.sh`, leave the TODO: `/jig:release` fills it on the first
   release. If it added `.jig/process/scripts/publish.sh`, leave its TODO too: `/jig:release` asks what
   a release publishes on the next release.
   If it added `.jig/process/scripts/derive.sh`, don't ask the owner whether the repo regenerates
   files: look. Find the tracked files that are generated: a "generated" or "do not edit"
   header, a `linguist-generated` line in `.gitattributes`, an output path in a tracked script
   or build file, a file `check.sh` rebuilds and compares. Read each one's generator and judge
   it by the test in `.jig/process/rules/rules-jobs.md` (Keeping merges mechanical): built from several sources
   that separate jobs change, and rebuildable at every merge. Show each file with its verdict
   and the reason, such as "one source each: regenerated in its job" or "rendered by hand: the
   merge can't rebuild it", or "a lockfile: the branch's own build needs it, so its job
   commits it". For the files that pass, propose filling `derive.sh`, listing
   them in `derived_files` in `.jig/process/config.json`, and removing the hand-run step it replaces;
   a file `check.sh` compares with its sources loses that comparison when it moves. Make it on
   a yes. If no file passes, say so in one line, leave the template, and ask nothing. A
   generator in `setup.sh` moves to `derive.sh`: `setup.sh` must leave tracked files alone.
   If the config sets `data` (`.jig/process/rules/rules-data.md`, which update writes only then),
   copy `${CLAUDE_PLUGIN_ROOT}/templates/skills/database/` to `.claude/skills/database/` when that
   folder isn't there; never overwrite one that is. If `jig survey` says `check.sh` doesn't run
   `jig schema check`, offer to uncomment its step, and to list each table the database already
   holds under its system's `tables` with `"spec": "adopted"`, on the owner's word.
3. Commit on trunk. The hooks read trunk's `.jig/jig.py`. Coming from `jig/`, `.aidev/` or
   claude-lane's `.claude/claude-lane/`, it exists only once this commit lands, so this one
   commit goes unchecked. Coming from the
   first `.jig/` layout (root `specs/` and `ledgers/`), trunk's old checker judges it and
   refuses the new `jig.py` under R7, because that copy checks jig's own file: if R7 on
   `.jig/jig.py` is its only refusal, commit this one with `--no-verify` and say why. The
   next commit is checked by the new copy.
   Coming from 0.17 or 0.16, with every file at `.jig/`'s root, while trunk's checker is older
   than this one: that checker refuses a commit moving the log, the ideas log and the roadmap,
   so the first run writes `.jig/jig.py` alone and lists the move into `.jig/product/`,
   `.jig/project/` and `.jig/process/` as waiting. Commit it, then run `/jig:update` again now:
   that run makes the move and every other step due, and the checker this commit installed
   judges its commit.
4. If the Steps listed `.jig/roadmap.md` as waiting to convert to `.jig/project/roadmap.json`, run
   `/jig:update` again now: with step 3's commit on trunk the new checker judges the
   conversion, which an older one refuses. Only this second run, the checker on trunk reading
   JSON, lists what the conversion can't carry as it is (`.jig/roadmap.md waits to convert …,
   which can't carry these as they are`). Show the owner each line it names, and for each take
   their word: move it into its phase's note, fix it, or delete it. Edit `.jig/roadmap.md` as
   they say, commit it on trunk, and run update again; it converts once nothing is listed. That run writes `.jig/project/roadmap.json`, removes
   `.jig/roadmap.md` and a `ROADMAP.md` jig generated (the first run already added the
   `roadmap:` line to AGENTS.md's Commands); show `jig roadmap show` and the diff, and commit on the owner's yes.
5. In a pararepo (`kind: para` in `.jig/process/config.json`), then run `jig init --para` and commit
   only what it changed (`AGENTS.md`, and the config if it rewrote it). Its header is generated by
   the new checker, which judges it only once step 3's commit is on trunk.
