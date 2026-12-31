---
name: adopt
description: Analyze an existing repo and propose how to bring it to the jig shape - trim the always-loaded file, give every stray document a home, fill the gaps, move any existing jobs and hooks onto jig, and convert its pages to the page contract. Proposes a plan; applies nothing without approval.
disable-model-invocation: true
---

An entry point: it starts the Survey workflow (`jig flows`: survey ⇢ spec ⇢ Jobs). Steps 1–3
are the survey and its reading; the plan (step 4) is the drafter's, written as that step
says; step 6's stages are Jobs, each with its own worker. Step 7 converts the pages, the
Redocument workflow.

Produce a migration plan. Steps 1–5 **change nothing**: the deliverable is
`.jig/project/specs/adopt-<repo>.md`, which the owner reads and approves before step 6 carries out any
of it.

## 1. Measure

```sh
python3 .jig/jig.py survey                                     # repo already has jig
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" survey    # it doesn't — nothing to install
```

The checker surveys any repo from outside it, so this pass installs nothing.

The survey gives you: every markdown file with its size, last commit, and how many other
files reference it; which ones have no home; always-loaded files over 40 lines; source files
with no docs page and docs pages with no source. Its last section, *How parallel work is
coordinated today*, lists what the repo already has under its standard name and what each
maps to: note the hooks, any board or ownership file, the record of past merges, and every
branch not merged into trunk.

## 2. Classify every document

Each one gets exactly one job and one home:

| Home | Job |
|---|---|
| `AGENTS.md` | rules an agent needs on every task — and nothing else |
| `CLAUDE.md` | one line importing AGENTS.md |
| `README.md` | for people outside the repo |
| `docs/<system>.md` | what the code is now, one page per system; a subsystem stays a section until it has something to say that its system's page doesn't, then gets `docs/<system>/<subsystem>.md`, no deeper without the owner's `deep_subsystems` entry; a page is flat until it holds other files (subsystem pages, files it links, `datasheets/`), then moves into a folder named for it, `docs/<system>/<system>.md`, with them beside it |
| `.jig/project/specs/` | a task in flight |
| `.jig/process/workarounds/` | patches that are in the code, a record each |
| `.jig/process/deferred/` | review findings that are not, a file per job until the release's retro |
| `docs/<board>.md` | one per board, a system or a subsystem like any other, in its folder once it holds files (`docs/<board>/<board>.md` beside its `datasheets/`), listed in `boards` in `.jig/product/systems.json`: components, wiring, toolchain, flash |
| `docs/…/datasheets/` | the vendor documents a page leans on, in that page's folder; one two pages use, in the nearest folder both share |
| `docs/datasheets/` | a vendor document two systems use: reference files only, never a page |
| `.claude/skills/` | reusable know-how, loaded on demand |
| git history | everything else |

Then decide per file: **keep** · **merge into X** · **move to Y** · **split** · **delete**.

Judgment, in order:
0. **Is it a document at all?** A directory that ships markdown as code — skill files,
   templates, fixtures, a docs site's source — gets a `not_docs` glob (`dir/**`) in the plan,
   not a move. Survey reads trunk's board, so after `jig init` and a commit, re-run survey and
   judge only what is still listed.
1. **Does anything read it?** Zero inbound links and months since the last commit is the
   signature of a document written once and never consulted. Deleting it loses nothing —
   git still has it.
2. **Is it rules, state, or history?** Rules go by the test in `.jig/process/rules/rules-docs.md` (Homes): AGENTS.md, a skill, or `.jig/process/process.md`. State (what the code
   does now) goes to `docs/`. History — round contracts, changelogs of decisions already
   made, "what we did in sprint 12" — is history. Git keeps history.
3. **Is it duplicated?** Three files describing the architecture means one file and two
   deletions, not a merge of all three.
4. **Would an agent loading it make better decisions?** If not, it's costing tokens for nothing.

## 3. The always-loaded diet

If `AGENTS.md` is over 40 lines, that is the highest-value item in the plan — a long one gets
ignored wholesale, so every rule in it is weakened by the ones around it.

Propose, line by line, what stays: commands an agent can't guess, workflow, repo-specific
gotchas, each a rule every task needs. Everything else moves by the test in `.jig/process/rules/rules-docs.md`
(Homes): the rest of how the repo is worked, code style included, to a section of
`.jig/process/process.md`; a release step to `.jig/process/scripts/release.sh`; a fact about the product to its
system's page; history to git. How the repo is worked never goes to a page. A repo's
`CONTRIBUTING.md`, `CONVENTIONS.md` or rules file is sorted line by line by the same test. Per-round
or per-sprint sections are almost always history.

**Forwarding addresses are history too.** A line that only says "X is now at Y" records a
move, not a rule; propose removing it from every document the plan touches. A numbered heading
already resolves the citation by search.

## 3b. When the repo's rule contradicts the template

The template is a default for repos that have not decided. A repo that has decided — a rule
with a date, a reason, and a test behind it — outranks the default. Do not propose replacing
it because the template says otherwise.

List each such conflict in the plan under **Decisions**, with: the repo's rule and its stated
reason, the template's rule, what the research says if it says anything, and a recommendation.
Recommend keeping the repo's rule unless it is one the research shows harmful: an always-loaded
file too long to be read, a prose rule where a hook would do, a workaround with no record.
A style preference — comment style, naming, formatting — is the repo's to keep.

When a rule has separable parts, say which part is contested. A rule that says "comments state
what the code does, and never cite a section number" is two rules; the second survives whatever
is decided about the first.

## 3c. A rule change is not done when the rule text changes

For every rule the plan changes — whether the repo's or the template's gives way — the plan
must say two more things, or the repo ends up stating one rule and living another:

1. **The test or hook that enforced the old rule.** Name it. It changes in the same stage as
   the rule, never a later one.
2. **The code that followed the old rule.** *Sweep* it in its own job, or *grandfather* it:
   the new rule applies to changed code and old code migrates as touched. Grandfather by
   default for style rules — an agent rewriting comments it did not write will invent reasons.

## 4. Write the plan (the drafter's)

`.jig/project/specs/adopt-<repo>.md`, using the spec template as `/jig:drafter` finds it, plus:

- **Inventory** — a table: file, lines, inbound links, verdict, destination, why.
- **AGENTS.md before/after** — the proposed 40-line version in full, and a list of what left
  and where it went.
- **Gaps** — which jig pieces are missing and what `init` would add.
- **Systems** — the repo's systems (`.jig/process/rules/rules-systems.md`): each one's page, code and tests, from the pages it has; propose the map, not new pages.
- **Stages** — ordered, each independently mergeable. Deletions last, after the content that
  replaced them has landed.
- **Risks** — anything a reader might disagree with, named rather than buried.

## 4b. Parallel work already coordinated some other way

The repo may already coordinate parallel work: the standard GitHub shape — topic branches,
worktrees, `CODEOWNERS`, a PR template, branch protection, husky or pre-commit hooks — or a
homebrew system with its own board and hooks. The goal is one system to manage, not a better
one, and the path has to be safe for work that is mid-stream.

"Job" is jig's word; `.jig/process/rules/rules-jobs.md` defines it in standard terms. Use the repo's own words in
the plan and never assume it calls anything a job. What matters is whether it has the
*parts*:

| If the repo has… | it maps to jig's… |
|---|---|
| `CODEOWNERS` | `owns` / `shares` on the board |
| a PR / merge-request template | the handoff note |
| branch protection, required reviews, a merge queue | the gate |
| husky, pre-commit, lefthook, or hooks in `.git/hooks` | the hooks (to be replaced) |
| `CLAUDE.md`, `.cursorrules`, copilot instructions | `AGENTS.md` |
| ADRs, a folder of decision records | `.jig/product/decisions/`, moved by hand (step 6.6) |
| a release log, `CHANGES.md` or a `CHANGELOG.md` in its own form | `CHANGELOG.md` in jig's form, moved by hand (step 6.6) |
| branches not merged into trunk | jobs to adopt |
| a homebrew board with owners and states | the board |
| a step that links or installs into each new worktree | `.jig/process/scripts/setup.sh` |
| a step run on trunk after each merge that regenerates tracked files | `.jig/process/scripts/derive.sh`, its outputs in `derived_files` |

If any of those are present, the plan's first stages are the migration stages in step 6.

List every job the predecessor's board shows as open, by name with the numbers it holds;
those are the whole difficulty. **Walk the predecessor's board, not git's branch list.** A job
that is claimed but has no commits yet is "merged" by git's definition — `git branch
--no-merged` will not show it — but it holds reserved numbers that must come across or they
will be handed out twice. The survey's *branches not merged into trunk* is a cross-check for
work the board forgot, not the list. Count stale worktrees too, and plan to remove the ones
whose branch has merged.

## 5. Stop

Present the plan in chat as a short summary: counts, the biggest wins, and anything you were
unsure about. Ask for approval, and go no further without it.

## 6. Carry it out

On approval, execute the stages — one job each if the repo has jobs, one commit each if
not. Each stage can be undone by reverting it. Never delete a file in the same stage that
created its replacement.

When the repo already coordinates parallel work (4b), these stages come first, in this order.

### 6.1 Install files, hooks off

Copy `${CLAUDE_PLUGIN_ROOT}/templates/jig/` to `.jig/` as `/jig:init` does, and
`chmod +x .jig/process/scripts/*.sh`. `AGENTS.md` and `CLAUDE.md` are the plan's diet, not this copy.
Where the diet moves lines to `.jig/process/process.md`, create it from
`.jig/process/templates/process.md`, and add `AGENTS.md`'s pointer line naming its trigger ("Before a release, read `.jig/process/process.md` § Release").
Write `.jig/process/scripts/check.sh` the way `/jig:init` does (step 3), only where there is a command to run,
and keep its quick part and `format.sh` fast: the Stop hook has a time limit.
Fill `.jig/process/scripts/setup.sh` the way `/jig:init` does. It replaces whatever the predecessor
did to set up each new worktree, which goes with the predecessor in 6.5.
Then ask the owner whether this repo is public (anyone may read it) or private, as `/jig:init`
does: jig reads the answer, never guesses it, and init refuses without it. Run init with it:

```sh
python3 .jig/jig.py init --visibility <their answer> --no-hooks
```

That writes an empty board (`.jig/process/config.json`, `.jig/project/jobs.json`) and systems map (`.jig/product/systems.json`), and leaves the
predecessor's hooks running. Now fill `config.json` by hand, from the predecessor's board:

| `config.json` | from the predecessor |
|---|---|
| `trunk` | its main branch |
| `common` | files every job may touch |
| `append_files` | files whose conflicts resolve by appending |
| `reserve.<counter>` | each scarce number it allocates, as a `pattern` + `files` that find every number ever taken: jig hands out the next above those, and refuses a counter without them |

And in `.jig/product/systems.json`, its systems (`.jig/process/rules/rules-systems.md`), proposed to the
owner and written on their word: each with its page, its code (from the predecessor's file →
documentation map, if it has one, less the repo's own tooling: build, CI, release and dev
scripts map to no page) and its tests, the test files or suite sections that guard it.

A counter's `files` must name every file its numbers live in — if the rules moved from
`AGENTS.md` to `docs/**`, the pattern must cover both, or R6 enforces nothing.

Commit on trunk. The predecessor still enforces; jig enforces nothing yet.

### 6.2 Adopt every open job

For each job on the plan's list (4b) — whether the repo called it a job, a feature branch, a
workstream, or nothing — in the trunk checkout:

```sh
python3 .jig/jig.py open <name> --branch <its branch> --worktree <where it lives> \
    --reserve schema=<held> --owns <its owns> --shares <its shares> \
    --after <its after> --state <its state>
```

`open` sees the branch exists and adopts it: no new branch, no new worktree, the numbers it
already holds recorded and fenced off from the counter. The record keeps `branch` only when it
isn't the job's name, and `worktree` only when it isn't `.git/jig/worktrees/<branch>`. `--owns` and `--shares` come from
`CODEOWNERS` if there is one, or from the predecessor's board, or from `git diff --name-only
trunk...branch` — the files it has already touched are at minimum its `shares`. Keep the
worktree where it is — R2 checks the path the record keeps, so `.claude/worktrees/x` is as
good as `.git/jig/worktrees/x`. Commit `jobs.json`.

A job with uncommitted work is fine; its next commit is judged by whichever hooks are
installed at that moment, and its ownership and numbers are the same under both.

Then prune. A predecessor that never removed worktrees for merged jobs leaves dozens behind;
`git worktree list` shows them. For each whose branch is merged, the command depends on what
git sees, so look at uncommitted work first and pick by case:

- Its path exists: `git worktree remove <path>`.
- Its path is gone, but the checkout moved with a renamed repo folder (its `.git` file names
  the record): `git worktree repair <folder>`, then `git worktree remove <folder>`. A bare
  `remove` on the old path drops git's record and leaves the checkout on disk, where neither
  command can reach it.
- Its path is gone and no folder holds it: `git worktree prune`.
- A folder in the predecessor's worktrees folder that git doesn't record, or that has no
  `.git` file, is not a checkout git knows: look, then delete it by hand.

Do this before cutting hooks over, so the cutover touches only live checkouts.

### 6.3 Cut the hooks over

```sh
python3 .jig/jig.py install-hooks --replace
```

`--replace` removes the predecessor's hooks instead of chaining them as `.local`. Without it,
both systems enforce every commit — the default chaining is right for a lint or format hook you
want to keep, wrong for a predecessor coordination system. Husky and pre-commit users: those
tools manage `.git/hooks` themselves, so uninstall them (`npx husky uninstall`,
`pre-commit uninstall`) rather than letting `--replace` delete files they will rewrite.
Confirm with `ls .git/hooks`.

Worktrees share `.git`, so this one command switches every live session at once. Each subnode
runs `python3 .jig/jig.py rules` in its worktree; `ok` means its job came across clean.

### 6.4 Switch the skills and the always-loaded file

- Remove the predecessor's hubnode and subnode skills; `/jig:hubnode` and `/jig:subnode`
  take over. Subnodes check in again with the new skill.
- In `AGENTS.md`, replace the predecessor's process section with a pointer to `.jig/process/rules/`.
- Leave its handoff records where they are. They are history; `jig survey` skips tooling
  directories, and new notes go to `.jig/process/handoffs/`.

### 6.5 Prove it, then delete the predecessor

One job completes a full cycle on the new system — build, review, `jig reviewed`,
`jig handoff`, `jig gate`, merge — before anything is deleted. Then remove the
predecessor's script, board, rendered list, rulebook, and installer in one commit. Its tests,
if any, go with it.

### 6.6 Decisions and the changelog, by hand

jig converts neither: a job moves them, its diff the owner's to read.

- **A folder of decision records** (ADRs, MADR, a register of decision rows). Each decision
  in force becomes one record in `.jig/product/decisions/`, written from
  `.jig/process/templates/decision.md` as `new-<slug>.md`, which the merge numbers
  (`.jig/process/rules/rules-decisions.md`, Decision records): its context, its decision, its
  consequences, who made it and when, from the old record. A superseded decision is no record:
  git keeps it. A proposed one is an idea in `.jig/product/ideas/`. The old folder or register
  is deleted in the job's last commit, and every reference to it repointed at the record.
- **A release log.** `CHANGELOG.md` takes jig's form (`rules-decisions.md`, The changelog):
  `## Unreleased`, then a heading per release, newest first, each change line under Keep a Changelog's groups, `### Added`,
  `### Changed`, `### Fixed` and the rest. The old log's lines move under their releases as written.

## 7. Convert the pages

When `jig survey`'s last line says there are pages outside the docs tree, convert them: read
`${CLAUDE_PLUGIN_ROOT}/skills/adopt/pages.md` and follow it. It is a run of its own, on a
quiet board, after step 6: a remap the owner approves, one job per page, the old docs removed
last. A jig repo whose pages have drifted outside the docs tree starts here.

### What does not migrate

- **A job built on another job's branch** (`on`). jig syncs against trunk only. Merge or
  rebase such a job before adopting it.
- **Intake of a branch that predates any board.** Adopt it by hand with `open --branch`.
- **A rendered human-readable board.** `jig status` is the view.
- **Repo-specific docs tests.** They stay the repo's; where they check a page shape or number rules, they convert with the pages.
- **CODEOWNERS itself.** GitHub keeps reading it for review assignment; jig's `owns` is
  exclusive write during an open job, a stronger claim. Keep both; derive `owns` from it.
