# Records

jig keeps a handful of records in a repo, each with one home. Everything it makes lives in a
hidden `.jig/` folder, so nobody mistakes it for your project. A session reads them to learn
what's true, what was decided, and what comes next. They are the pages, the
[decision log](glossary.md#decision-log), the [roadmap](glossary.md#roadmap), [staging](glossary.md#staging), and
releases.

Inside `.jig/`, the checker `jig.py` sits at the root and everything else is sorted three ways.
`product/` holds what the product is and why: the decision log and the ideas. `project/` holds
what gets built and when, plus the talk that decides it: the roadmap, the jobs, the specs,
staging and the inbox. `process/` holds how the work gets done and the records it leaves: the
config, the rulebook, the templates, the scripts, the handoff notes and the ledgers.

## The always-loaded file

Agents read one instructions file at the root on every task, and a long one gets ignored
wholesale. jig keeps it under 40 lines: what the project is, its commands, and the rules every
task needs. Everything else loads only when a task calls for it. The rulebook,
`.jig/process/rules/`, one ruleset a file, holds every rule the hooks enforce.

## Pages

The product is described under `docs/`, one page per system. A page says what's true of its
system on [trunk](glossary.md#trunk) today, in plain present tense. It isn't a rulebook, a plan or a changelog.

Every page keeps the [page contract](glossary.md#page-contract):

1. A lead paragraph, with no heading, saying what the system is and why it exists.
2. Sections named for what the code has (Schema, Renderer, Sync), never Overview or Notes.
3. An optional Talks to section: what crosses the system's boundary.
4. An optional Invariants section: only the facts that must hold, each saying why and what test holds it.

A page stays a single file until it has something else to hold, like a datasheet or a subsystem's
page. Only then does it get a folder. Your own words live in `docs/glossary.md`, one heading per
term, so any page can point at one. It takes one form: the `# Glossary` title first, then
`# Basic terms`, then each product as a `#` heading with a `Repo:` line (the repo that builds it, or
`none`) and a `Kind:` line (`software` or `hardware`), each feature as a `##` under its product, and
each term as a `###`. A term belongs to the repo its product's `Repo:` names. The hook refuses a
change that breaks the form, `jig merge` keeps it sorted, and `jig glossary` reads and adds terms.

Docs point only at docs. The root files may point into `docs/`, but a page never points back
out. A page also never names a plan, a [phase](glossary.md#phase) or a [handoff](glossary.md#handoff). The hook refuses those lines.

## Docs move with code

A repo is a tree of [systems](glossary.md#system) and subsystems. `.jig/process/systems.json` gives each
one its page, its code and its tests, and what it depends on. A handoff has to answer for every
page whose system's code its change touched: still true, or updated.
`python3 .jig/jig.py reading-list <files>` prints the systems those files belong to, with their
pages and tests, then which pages to read before touching them, including the system page above
each. `python3 .jig/jig.py next` names the tests a job's change runs: its systems' tests, then
those of the systems that depend on them. `jig survey` lists a code file in no system, a system
with no tests and a page covering no code. The hook refuses a commit that adds either of the
first two; a new system's page covers no code until its job writes it, so survey alone lists that.

## Decision log

Every repo keeps one decision log, `.jig/product/decisions.md`. It holds
decision entries, each saying who decided, when, and what it replaced. It also holds plain change
lines in Keep a Changelog's groups, under one heading per release.

You change your mind by writing a new entry that supersedes the old one. The old one comes out
in the same commit. So the log shows what holds now, and git keeps the rest. Each entry names
the pages it touches. When two entries touch one page, the handoff has to say whether they agree.

`python3 .jig/jig.py update` can fold an old changelog and decisions file into the log, when
you say yes.

What you still need to research before you can decide it lives beside the log, in the
[ideas log](glossary.md#ideas-log), `.jig/product/ideas.md`. An idea keeps its decision id, so deciding
it moves it into the log under that id. Ideas carry labels the way scopes do, and
`python3 .jig/jig.py ideas` lists them. A log from an older jig kept its open questions in a
section of its own, and `python3 .jig/jig.py update` moves them over, word for word.

## Roadmap

Every stand-alone repo and metarepo keeps a roadmap, with its empty structure if nothing else.
`jig init` writes it, `jig update` adds it where it's missing, and a command that finds none on
trunk writes it then. A pararepo keeps none: it plans from its metarepo's. The roadmap lists
phases in order, and each phase lists its
[scopes](glossary.md#scope). A scope's text says what it is for, and its `holds` lists the work it
plans, in the order it starts: staged docs (`staged:<file>`, a file in `.jig/project/staging/`) and
[specs](glossary.md#spec) (`spec:<name>`). A scope holding entries is done when every one is, so
nobody ticks a box to show progress: a staged doc is waiting, a spec is waiting until a job
opens it, under way while that job builds it, and done once it has landed.

`python3 .jig/jig.py roadmap hold alpha/screen staged:screen-request.md` puts an entry at the end
of a scope's list, and `roadmap unhold` takes it off. Holding a staged doc tracks it: it's
committed where it is, in `.jig/project/staging/`, with the roadmap change, on your yes. Staged docs
nobody holds stay untracked. When a held doc becomes its spec (`jig staging resolve`), the
entry turns into the spec in the same commit, and a held doc you drop (`jig staging drop
<file> --reason "…"`) takes its entry with it. A spec's `Scope:` line names the scope holding
it, and the hook keeps the line and the holds saying the same thing.

Each phase has a type, read from its name: a Greek letter (`alpha`, `beta`) is Prototype,
`Pilot A` is Pilot, and any other name, such as `Launch`, is Production. Within a product the
types run Prototype, then Pilot, then Production, and the hook refuses a roadmap on trunk that
puts them out of order.

The roadmap is a JSON file in jig's folder, records nobody reads by hand: `jig roadmap --draft` writes
it as a draft to edit, and `--edit` checks it and writes it. `python3 .jig/jig.py roadmap show`
draws it as a chart, each scope in the column one past what it waits on.
`python3 .jig/jig.py roadmap` can show part of the roadmap: `--product Widget --phase alpha` is
what's in Widget alpha, and `--type`, `--state` and `--owner` narrow it the same way, with or
without `show`.

Work you've named but haven't placed in a phase yet is held by the roadmap's `no_phase` list, as
entries of the same two kinds: a spec it holds says `Scope: No phase`.
`python3 .jig/jig.py roadmap` prints the roadmap's states.

A scope can name the features it touches as [labels](glossary.md#label),
its `labels` list (`["teleport", "wallet-compatibility"]`), each a term of the glossary (the metarepo's, in a
family). A misspelt label is refused, and a label orders nothing. `roadmap --label <term>` lists
the work carrying one, across every product.

A spec builds what it builds. Its scope holds it among the scope's other entries, and the work
it doesn't build stays there, in those entries and the scope's text, until a later entry takes
it. `## Out of scope` never defers: it closes with the spec, so work
worth building later goes onto the roadmap as a scope or a held staged doc. The gate shows what
closes with the spec.

Pages and decisions describe the product. The roadmap holds the project: what comes next, and
in what order.

## Staging

A spec, a doc, a user story, a feature request or a roadmap change written in some other chat
goes into the repo's staging folder. It waits there until a session in
the repo lands it or drops it. A feature request comes back as a spec that lists everything it
had to fill in, so you can correct the reading before anything's built.

`python3 .jig/jig.py staging` lists what's waiting. A release is refused while anything is still
staged.

## Releases

Every repo ships its own way, through one command. `python3 .jig/jig.py release` runs the repo's
own `.jig/process/scripts/release.sh`. That could build a plugin file for one repo, or a `.dmg` and an
`.exe` for another. jig checks that the files it promised came out, then tags `vX.Y.Z`. After
the tag, `.jig/process/scripts/publish.sh` sends it out.

The first time, `/jig:release` asks what the repo builds and writes the script with you.
