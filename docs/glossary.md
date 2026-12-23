# Glossary

The words jig uses, one heading each: what the word means, and what it doesn't.

# Basic terms

### Trunk

The branch everything merges into, usually `main`. Only the hubnode commits on it. It isn't
a release: a release is a tag on trunk.

### Workaround

A patch for a symptom when the cause isn't fixed yet. It gets a `WORKAROUND:` comment in
the code and a workaround record beside it, or the commit is refused. It isn't a bug fix.

# jig

A Claude Code plugin, plus a checker and git hooks in the repo, for prototyping software and
firmware with AI agents. It isn't an agent or a CI service.

Repo: jig
Kind: software

### Page contract

The shape every docs page keeps: a lead paragraph, sections named for what the system has,
then optional Talks to and Invariants sections, the Invariants only pointers into the promises.
It isn't a style guide for prose.

### Spec

A short Markdown file, written before anything is built, saying what the task is and how
you'll know it's done. It isn't a design document. It names the files it touches, its done
checks, and the choices it made. A spec is an [item](#item).

## Job

One piece of work in flight: a branch, its own git worktree, and a claim on the files it may
change. A job isn't a task list or a ticket. It opens on the board and closes when it merges.

### Batch

Two or more gated jobs merged together, with one complete check on trunk afterward. A failure
is traced to the merge that caused it. A batch isn't a release.

### Board

The two files on trunk that say what's going on: `.jig/process/config.json` for the settings that
rarely change, and `.jig/project/jobs.json` for the open jobs. Only the hubnode edits them, and
`.jig/product/systems.json`, the map of the repo's [systems](#system), the same way. The board isn't a kanban view, and
nobody ticks anything on it.

### Gate

The hubnode's check that a handoff can merge. It confirms the note and the review, then sets up
a scratch checkout of that commit with trunk merged in, where the complete check runs. A gate
isn't the merge itself.

### Handoff

A mergeable chunk of a job, with a note naming the exact commit that was reviewed. A job can
hand off several times. A handoff isn't a merge: the hubnode still gates it.

### Owns and shares

A job's two file lists. A file a job owns is one no other open job may change. A file it
shares, others may change too. They aren't permissions on the file system: a git hook checks
them at every commit.

## Meso relationship

The link from one private repo to one or more publics made from it: a meso family's head and its
members, or a private repo's `publics` in another family. The private repo is the source of truth,
every file it tracks classified public or private for each public; a public holds only what the
export writes, one commit per release. It isn't a fork or a mirror: nothing flows back but what a
job ports.

### Export

`jig export`: a public's files built from a release tag of the private repo, private spans cut,
searched for anything private, built on its own and committed to the public's clone. A find
refuses it, and nothing is written. It never pushes.

### Publisher

The role that runs the export for a release, reads every changed line of the public diff and
reports to the hubnode. It isn't the release: the hubnode still pushes, on the owner's word.

### Token

How text outside a repo's [family](#family) writes that repo: `repo-` and 8 hex digits of a hash
keyed by `~/.config/jig/token-key`, so only the owner's machines can make or read it. A path into
the repo is `<token>/<path>`. `jig repos` prints each token, and
`jig staging` and `jig rig` print the name beside it. It isn't encryption: it only keeps the name
out of the text.

### Visibility

Whether a repo is `public` or `private`, a key of every repo's config. Any repo may be private but
a public export. A private repo that lists publics exports to them and never pushes where anyone
can read.

## Metarepo

A repo of docs only: what belongs to no single product of several product repos, the split
between them, rules binding several products with no artifact, the roadmap and the decisions
settled between them. A contract with an artifact is led by the repo holding its files and tests,
and the others cite it. It holds no code and copies nothing from them.

### Family

The repos that share a family name in `jig repos` (`jig repos family <name> <repo>…`). Each
repo's config gives the family's type, its one head and the head's members: `mono`, a metarepo
and its pararepos; `meso`, a private repo and its publics; `poly`, two or more orthorepos. A repo is
in one family at most, whatever its relationships in it. Inside a family, text names each repo
plainly; outside it, a repo is written as its [token](#token). A repo with no family name is a
family of one.

### Orthorepo

A repo of its own, in no metarepo's family: `kind: ortho` in its config, what `jig init` makes.
It isn't a monorepo.

### Pararepo

A code, firmware or hardware repo that cites a metarepo as its trunk has it, pinning a release only for an artifact it consumes. It changes the
metarepo only through a proposal branch. It isn't a fork or a submodule.

## Record

A file written once, changing only on its status line: a decision record in
`.jig/product/decisions/` (when, what it decided and why, what it replaced), a handoff note, a
release's retro. It isn't a wiki page. A changed mind is a new record that replaces the old one,
which is deleted and kept in git.

### Idea

A question still to research before it can be decided, scoped, built and documented: a file in
`.jig/product/ideas/`, a ledger item. It can carry labels. Deciding one deletes it in the commit
adding the record that replaces it.

### Ledger

What holds an item only while it is open: ideas, workarounds, a pararepo's buffer claims, a job's
deferred findings. A settled item's file is deleted, and git keeps it. It isn't a record.

## Roadmap

The owner's plan for a repo: its phases in order, each phase's scopes, and work named but not
yet placed. It is a JSON file in jig's folder, and `jig roadmap show` draws it. Every stand-alone repo
and metarepo keeps one. A pararepo with none of its own plans from its metarepo's, and a lone
pararepo may keep its own (`rules-roadmap.md`, Moving in). Progress on it is worked out
from merged work, and it isn't a task tracker anyone ticks.

### Item

A staged file or a spec, with one id from the moment it is written to its end: a ULID, made where
the item is written, naming no repo and never renumbered. Its folder is its state: staged in
`.jig/project/staging/`, specced in the specs folder. The roadmap holds its id, so its file can be
renamed or moved and the plan doesn't change. What jig prints for a person names an item by its name, the
file's stem, even after the file is gone; the id is for commands, files and `--json`. An item isn't a
ticket, and its id isn't an address.

### Label

A feature a scope or a `No phase` item touches, listed in its `labels`. Each
label is a glossary term, matched in any case and spacing, so work can be read by feature. A
label isn't a dependency and orders nothing.

### Phase

A stage of a roadmap, in order, with an exit checklist. A phase has no dates. It isn't a
sprint. Its type comes from its name: Prototype (`alpha`, `beta`, …), Pilot (`Pilot A`, …) or
Production (any other name), read after any product's name, in that order within a product. A
stand-alone repo's phases are one order. `jig roadmap --product <product>
--phase <phase>` shows one phase of one product.

### Scope

A named piece of a phase, written `<phase>/<scope>`. Its text says what it is for, and it holds
the work it plans, the ids of [items](#item), in the order that work starts. A scope holding work is
done when every entry has ended; a spec may be held by several scopes. A scope isn't a
ticket, and nobody marks it done.

## Staging

A folder, `.jig/project/staging/`, where a file written in another chat waits for a session in the repo
to land it or drop it. Each file is an [item](#item). It's untracked until the roadmap holds it, and
nothing in it is decided yet.

### Designer

A design session for a repo of any kind, or for one thing designed in it (`--product`), kept
outside it. It holds the owner's running record of what it designs and reaches the repo only
through staging and the inbox. It never edits the repo. A repo can have a designer per product.
On a product or repo ruling, a pararepo designer's word stands over a metarepo designer's.

### Inbox

A folder, `.jig/project/inbox/`, of messages to a repo's hubnode from sessions elsewhere. The hubnode
reads them; it answers only through the owner. It's never committed.

### Sketcher

A session that sketches for one designer, in its own sub-folder of the designer's folder. It
keeps a note of its session, asks before quoting the owner, and never stages or sends. The
designer marks each sketch taken, declined or parked, and stages a ready one.

## Workflow

A fixed order of steps, such as Job (spec, work, review, handoff, gate, check, merge). Each
workflow says which role or node takes each step and whether it starts a new session. It
isn't a CI pipeline: people and sessions take the steps, and jig refuses one out of order.

### Effort

A number standing for how hard a model thinks, from 0 (the most) to 4 (the least).
`plugin/tiers.json` maps each to an effort level. It isn't a time budget.

### Hubnode

The owner's session, in the trunk checkout. It opens jobs, assigns each step, gates and merges.
It builds no feature itself. It isn't a daemon or a server: it's a chat you're having.

### Node

A session in a jig repo: the hubnode, a stubnode or a subnode. A node is a chat with an agent.
It isn't a machine or a process.

### Role

Who a subnode is for its steps: the drafter (spec), investigator (bug), worker (work), reviewer
(review-work, review-change) or checker (check), and in a private repo that exports the publisher (export). A role is named for who takes it, a step for what is done. Each role runs at its own
tier and effort. A role isn't a person or a permission,
and the hubnode's own steps (gate, merge, release) belong to no role.

### Stubnode

A hubnode on a second machine, for the roadmap scopes the hubnode hands it. It works each scope
as the hubnode works a repo, with its own subnodes, and talks to the hubnode by messages through
the repo. It never touches trunk, the board, the roadmap or reserved numbers, and never merges
or releases. It isn't a second hubnode: the hubnode gates and merges what it builds.

### Subnode

Every other session. A subnode takes one role on one job, works only in that job's worktree, and
reports back to the hubnode. It never commits on trunk, pushes or merges.

### System

A part of the product that works on its own, with its code, its tests and its page, mapped in
`.jig/product/systems.json`. A subsystem is a system inside one. A system isn't a folder: its code
globs may reach anywhere.

### Tier

A number standing for a model, from 1 (the strongest) down. `plugin/tiers.json` maps each
number to a model family, at any version, so the rules never name one. A tier isn't a price or a quality score.
