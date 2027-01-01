---
name: update
description: Bring a repo already running jig to this release - replace jig's own files (the checker, the rulesets, the templates), reinstall the hooks, carry out the page moves the owner approved in the findings record, and list what the repo's own files need by hand. Shows the plan and asks before applying; never edits the repo's own files without a yes.
disable-model-invocation: true
---

An entry point: what its dry run finds starts the Survey workflow (`jig flows`) when it needs
a plan, which is the drafter's; the `--apply` and the fixes after it are the worker's.

Run the plugin's copy, not the repo's, which is the older one:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" update
```

That is a dry run. It changes nothing, and its exit code says what you have:

- **0, "up to date".** Say so. If it lists Repo files to review, show each as below and ask
  about each. Compare the repo's copies of jig's skills (below). With neither, stop. If it lists
  moves approved in `findings`, `--apply` carries them out.
- **0, a plan.** Show the plan: the files written from jig, the removals, the git state. Say
  each removal out loud, since the diff is the only other place it shows. Ask. On a yes, run
  it again with `--apply`.
- **1, warnings, or items left to migrate by hand.** Show each warning and what it means for
  the repo, and ask whether to go ahead. A warning is something `update` can leave as it is: a
  board key jig doesn't know, a hook jig didn't write.
- **2, refused or blocked.** A refusal has a fix the owner knows: give each counter a
  `pattern` and `files`, commit tracked changes, or update the plugin when the repo is ahead of
  it. Open jobs are no refusal: the plan lists each, meeting the new jig from its next commit,
  and `jig sync` in its worktree brings it up to date; the moves approved in `findings` are held
  until no job is open. A worktree that is no open job's is a refusal, and its line says what it
  is: its branch or detached commit, whether that is on trunk, the commits trunk doesn't have,
  its uncommitted files and its ignored ones. It ends in one proposal: `git worktree remove` for
  one that is there and holds nothing trunk lacks, keep it for one that holds such work (named on
  the line), `repair` alone for one that moved with the repo folder or that git can't read (the
  next update says whose it is and what it holds), `prune` for one that is gone. Put each
  proposal to the owner with what the line says it holds, and run it only on their yes; `update`
  runs none. A checkout jig made for a step
  (`gate-<job>`, `review-<job>`, `check-<name>`, `publisher-<tag>`, detached) isn't a refusal:
  the plan lists it as jig's scratch checkout and `--apply` removes it, naming the ignored files
  that go with it, unless it holds a tracked change, an untracked file that isn't ignored or a
  merge, which make it a refusal like the rest, naming each file. A refusing dry run still prints
  the plan below the refusal: show it too, so the owner sees what follows the fix. A repo with
  no board is blocked: `/jig:init` or `/jig:adopt` sets it up.

Update converts nothing. A release that changes a format ships a check, listed under Repo files
to review, and hand steps in its release notes: read the notes for each release between the
repo's and this one, and make each step with the owner.

**Repo files to review** are the repo's own files. Show each one's proposed edit and ask about
each; make it only on a yes. Among them: a line of an always-loaded instruction file that runs a
step in the repo's own words (a node or role skill, a command that records a step, a tier or
effort), and a repo skill, command or agent that does one of jig's steps, each shown with what
owns that step now. The owner rewords, keeps or retires it. A custom skill is never edited or
deleted by update, and nothing proposes deleting one, but for a copy of jig's own (below).

Then, after the dry run, read this project's memory index, which the host loaded into the
session. List each entry that sets a model, tier or effort, or says who runs a step or when to
merge, with what owns that step now (`jig roles`, the role or node,
`.jig/process/rules/rules-workflow.md` § Workflow). Retire an entry only on the owner's yes; jig.py never reads memory.

**The repo's copies of jig's skills.** jig's skills load from the plugin. The ones a repo may
customize open, under their frontmatter, with a line that sends a reader to the repo's copy, in
`.claude/skills/<name>/`. For each such skill in `${CLAUDE_PLUGIN_ROOT}/skills/` with a copy there,
compare the two, ignoring that line on both sides. A copy that kept the line sends its reader back
to itself: offer to remove it. Identical: list it as one the owner can delete, since jig's then
loads. Different: show each difference, what jig's says and what the copy says, and ask the owner
to take jig's text or leave the copy's, one answer for each. Change or delete a copy only on a
yes, after `--apply` when there is one, in the same uncommitted change.

**One answer per finding, recorded.** Each finding carries its id, `<kind>:<path>`, and its
recorded state. List the findings with their ids and take one answer for each: yes; defer, and
to where (`redocument`, a later job); or an exception, with the owner's reason in their words.
A recommendation is not an answer, and no question covers some findings and leaves the rest:
"apply the update?" answers the layout only. Record the answers on trunk in one commit, as
`findings` in `.jig/process/config.json` (`.jig/process/rules/rules-docs.md`, Documentation: The findings record):
`"approved"`, `"deferred: <where>"`, `"exception: <reason>"`. A deep page's exception is not a
`findings` entry: it is its folder in `deep_subsystems`, with the rationale. A `process`
or `ending` finding is jig's guess, answered only by an exception (an ending also by listing it
in `code_endings` in `.jig/product/systems.json`, as its line prints it): offer neither yes nor
defer for those. A systems map still at `.jig/process/systems.json` moves first, on its yes: `git mv
.jig/process/systems.json .jig/product/systems.json` in one trunk commit, since `--apply` refuses
until it has. Then run `--apply`: it carries out
each approved move itself — the `git mv`, the system's `page`, the `boards` entry, the entry
dropped — and prints what is left to you for the same commit: the references in other files
and any row of `.jig/product/cites.json` that guards a moved file. In a metarepo it lists the approved moves as a job's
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
on the page instead of in `.jig/product/promises.md`) is fixed where it sits: show its problems and the
edit that answers each, and make it on a yes. A folder of **pages**: before the moves,
ask whether each page is a subsystem to nest under its system's folder rather than a system of
its own. Nest only system/subsystem: a page **below a subsystem** (survey's `deep`) folds into
its subsystem's page, unless the owner approves its folder for `deep_subsystems` with a rationale
as `.jig/process/rules/rules-docs.md` (Documentation) says; that entry lands on trunk on a yes. A page in the
**wrong shape**: a folder page with nothing else in its folder goes flat beside its parent's
page, and a flat page with a folder of its own name moves into it, each with its system's `page`
and `boards` entry; ask before each, and record each answer.
A page
that **covers no file** is a section of the page above it: propose the fold, with every line it
touches, on a yes.
Then make every line the proposal names in one commit — the `git mv`s, the systems' pages,
the stale lines and the `guards` of a cites row naming a moved file. Carry
out each finding on a yes. Never propose adding a line that restates a ruleset in `.jig/process/rules/`: point at it.

**The project in the product** (`.jig/process/rules/rules-docs.md`, Documentation: Product and project) comes off
pages and out of decisions, one item at a time, each only on a yes. jig lists only what is
never product text, and searches no words: a heading like `## Status`, "phase 3" or "launch" in
old text is left alone unless the owner raises it.

- A **page line** naming a spec, a handoff, the roadmap or a scope id in code quotes: propose
  the rewrite that drops the reference and keeps the product fact. A sentence that is all project leaves the
  page, and if its work is still live it becomes a held staged doc.
- A **plan or register file** is listed with where its content goes: `TODO.md`, `BACKLOG.md`,
  `STATUS.md`, `PLAN.md` or a hand-written `ROADMAP.md` to `.jig/project/roadmap.json`; `FEATURES.md` to its
  systems' pages, each row's who and why to a decision record; a root `RULES.md`, `CONVENTIONS.md`,
  `CONTRIBUTING.md` sorted line by line by the test in `.jig/process/rules/rules-docs.md` (Homes), its overflow past
  `AGENTS.md`'s 40 lines to `.jig/process/process.md`. Propose each conversion;
  remove the file in the same change once all of it moved. A file that holds pages goes to
  `/jig:adopt`'s page conversion.

The **glossary's** one form is the `# Glossary` title, then `# Basic terms`, then a product per
`#` with its `Repo:` and `Kind:` lines, a feature per `##` and a term per `###`. A glossary out
of the form is reported and never re-formed: rebuilding it is the owner's call, a change of its
own. A glossary in the README's `## Glossary` section moves to `docs/glossary.md` by hand, with
every pointer to it, in a job.

The **AGENTS.md** lines are the few the template still needs there: the Rulebook line and a
Commands line for a `.jig/process/scripts/` file the repo has. Show each line with where it goes
and make it only on a yes. Then read `AGENTS.md` against `.jig/process/rules/`: a line that
restates what a ruleset holds (where documents live, the docs shape, a board's page, the job
rules) is offered, one at a time, for the template's line that points at the ruleset instead.
Every other line is the repo's wording.

**What tied a repo to another before the cites list** is listed under what is left to do by hand:
a `.jig/project/buffer/` folder, a `.jig/process/meta-cache/` folder, each `propose/` branch, a
`jig:meta` block in `AGENTS.md`, and each page or spec citing a family repo with no row in
`.jig/product/cites.json`. jig converts none of it. Take each line with the owner, by the step it
prints: a branch is merged or deleted, an open claim becomes a request staged in the repo it asks
or is settled as nothing, a citation gets its row (`.jig/process/rules/rules-docs.md`, Cites), and
the folders go last.

## After `--apply`

`update` stages its changes, commits nothing, and runs `.jig/process/scripts/check.sh` where the
repo has one. A `check.sh` holding nothing but jig's template was listed under Removed and is
gone: with nothing to check, a repo has none. Take out the `AGENTS.md` line update names. Where
the code shows a command to check it with, offer to write `check.sh` from
`.jig/process/templates/check.sh` and keep the line instead (`/jig:init`, step 3, says how). Then:

1. Fix what the check shows with the owner, in the same uncommitted change, until it passes.
   Those are the repo's files: you edit them with the owner; `jig.py` never does.
2. Look at what the repo does by hand that a script of jig's now covers.
   Where `.jig/process/scripts/derive.sh` is still the template, don't ask the owner whether the repo regenerates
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
   If the config sets `data` (`.jig/process/rules/rules-data.md`) and `jig survey` says
   `check.sh` doesn't run `jig schema check`, offer to uncomment its step (to write `check.sh` first, where there is none), and to list each table the database already
   holds under its system's `tables` with `"spec": "adopted"`, on the owner's word.
   Where `check.sh` has a complete part and `.jig/product/systems.json` no `test_files`, read the commands
   `check.sh --full` runs now, draft `test_files` from them (`.jig/process/rules/rules-systems.md`, The map: a
   by-path option where the runner needs one, its cores from `$JIG_QUEUE_WIDTH`), with a `check` for a system
   a command guards that isn't a test file, and write it on one yes. Don't change `check.sh --full`, and
   say if it doesn't run every file `test_files` matches and every `check`: a release counts nothing else.
   `jig check --system` alone isn't enough there, since it misses the files no system names.
   Then show what `jig survey` lists of the repo's tests: systems with no tests and no check, test files no
   system names, globs that match no file, and `tests` entries `test_files` matches nowhere or in part. For an entry
   matched nowhere, give both answers and pick neither: a helper goes under a glob in the system's
   `tests`, where it owes nothing, and a test run by hand stays listed. Offer to stage one spec in this repo
   (`/jig:stage`) that sorts the list and, where survey says jig saw about one core in use, gives the test
   runner its cores. Do neither yourself: only the repo knows which test guards what, and whether its tests can
   run side by side.
3. Commit on trunk. The hooks read trunk's `.jig/jig.py`, so the next commit is checked by the
   new copy.
4. Tell the owner that `/jig:autostart` shows the command that lets their desktop app start the
   sessions `jig next` names without a permission prompt; it holds the command, this skill doesn't.
