# Records

jig keeps a handful of records in a repo, each with one home. Everything it makes lives in a
hidden `.jig/` folder, so nobody mistakes it for your project. A session reads them to learn
what's true, what was decided, and what comes next. They are the pages, the
[decision records](glossary.md#record), the [roadmap](glossary.md#roadmap), [staging](glossary.md#staging), and
releases.

Inside `.jig/`, the checker `jig.py` sits at the root and everything else is sorted three ways.
`product/` holds what the product is and why: the decision records and the ideas. `project/` holds
what gets built and when, plus the talk that decides it: the roadmap, the jobs, the specs,
staging and the inbox. `process/` holds how the work gets done and the records it leaves: the
config, the rulebook, the templates, the scripts, the handoff notes, the retros, the workarounds and the deferred findings.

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
4. An optional Invariants section: pointers only, to the system's entries in `.jig/product/promises.md`.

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

A repo is a tree of [systems](glossary.md#system) and subsystems. `.jig/product/systems.json` gives each
one its page, its code and its tests, and what it depends on. A handoff has to answer for every
page whose system's code its change touched: still true, or updated.
`python3 .jig/jig.py reading-list <files>` prints the systems those files belong to, with their
pages and tests, then which pages to read before touching them, including the system page above
each, and under each page its open scopes, its ideas and its decision records in force. `python3 .jig/jig.py next` names the tests a job's change runs: its systems' tests, then
those of the systems that depend on them. `jig survey` lists a code file in no system, a system
with no tests and a page covering no code. The hook refuses a commit that adds either of the
first two; a new system's page covers no code until its job writes it, so survey alone lists that.
What a code file is comes from the map, never from a guess: a file a system's code claims is
code whatever its ending or folder, and any other product file is code when its ending is in the map's
`code_endings` (jig's twelve source endings where the map has none). Survey and update propose
each other ending of unclaimed product files as a finding the owner answers once. A system is
new only when trunk's map held neither its name, its page nor any of its code globs, so moving
one under another asks for no tests.

## Homes

Each kind of document a session writes has one home, and no other.

- **Guides.** A guide exists when you want one. A guide to one system is part of its page, and
  a guide to the whole repo is the README. One that spans systems is `docs/<name>.md`, listed
  under `guides` in `.jig/product/systems.json`, with a `Draws on:` line naming the page sections
  it explains. A change to one of those pages asks the handoff whether the guide is still true,
  and the hook refuses a guide that restates a figure, a constant's name or a quoted limit its
  sources hold. `jig reading-list` lists a guide only when a task touches a page it draws on.
- **Notes.** What a session leaves for you, such as setup steps or what to check, is a note in
  `.jig/project/notes/`, tracked. `jig rig` lists each under Waiting on you until you delete it.
- **Documents.** A report you rule from, with the data it rests on, is a document in
  `.jig/project/documents/`, committed when it lands. Once specs take it in, it's deleted in the
  commit that adds its entry to `documents.json`: the last commit holding it, and what took each
  part. That entry is the light copy, and git holds the rest.
- **Promises.** `.jig/product/promises.md` holds what the product promises, in five sections:
  Users, Principles, Hard rules, Invariants and Dependencies. Each entry is one line with an id,
  why it holds, what holds it and since when; a dependency has only its id and why, and its
  section names what holds the list. Invariants are grouped by system, and a page points
  to its own. A spec names the promises it rests on, a blocking review finding names the one it
  breaks, and only you change a promise. `jig survey` lists an entry nothing real holds.

`jig survey`, and `jig update`'s dry run, list any of these found somewhere else, with where it
goes. `/jig:update` asks you once about the moves, as `/jig:decide` says.

## Records and ledgers

A repo keeps two kinds of file. A [record](glossary.md#record) is written once and changes
only on its status line: a decision record, a [handoff](glossary.md#handoff) note, a retro. A
decision record is deleted once a later one replaces it, and git keeps it.
A [ledger](glossary.md#ledger) item lives only while it's open: an idea, a workaround, a buffer
claim, a job's deferred findings. Once it's settled, its file is deleted and git keeps it.

## Decisions

Each decision is a file of its own, `.jig/product/decisions/0012-store-read-only.md`: a title that
states it, its date, its status (`in force`, or `superseded by` a later one), the pages it touches,
and four short sections: Context, Decision, Consequences, and what it Replaces. A job writes a new
one as `new-store-read-only.md`, and the merge gives it the next number, rewriting every citation.
A number is never used twice. A record's id is its number, `D-0012`, in every repo.

You change your mind by writing a new record whose Replaces names the old one, and deleting the
old one in the same commit. The folder holds one record per decision in force; git's history
holds the rest, and `.jig/product/decisions/README.md`, which the merge writes, lists every record
on disk with its status. A record still on disk whose status says `superseded by` a later one is
from before, and `jig update` lists it to remove.
Each record names the pages it touches. When two touch one page, the handoff has to say whether
they agree. `python3 .jig/jig.py decision 12` prints a record and what replaced it, from git if it was deleted.

What you still need to research before you can decide it is an [idea](glossary.md#idea), a ledger
item in `.jig/product/ideas/`: the question, what leans on it, and what would settle it. An idea
leaves when it's settled: decided, in the commit adding the record that replaces it, or dropped,
with the reason in the commit message. Ideas carry labels the way scopes do, and
`python3 .jig/jig.py ideas` lists them.

What a release changed is the changelog at the repo's root, in Keep a Changelog's shape: a line per
change under `## Unreleased`, which the release turns into the version's heading.

A workaround in the code gets a record in `.jig/process/workarounds/` beside its `WORKAROUND:`
comment, and both go in one commit when the fix lands. Review findings a job didn't take wait
in `.jig/process/deferred/<job>.md`, until the release's retro, `.jig/process/retros/vX.Y.Z.md`,
settles each one with you and deletes the file. `jig release` waits for that retro.

## Roadmap

Every stand-alone repo and metarepo keeps a roadmap, with its empty structure if nothing else.
`jig init` writes it, `jig update` adds it where it's missing, and a command that finds none on
trunk writes it then. A pararepo with no roadmap of its own plans from its metarepo's; a lone
pararepo may keep its own (`rules-roadmap.md`, Moving in). The roadmap lists
phases in order, and each phase lists its
[scopes](glossary.md#scope). A scope's text says what it is for, and its `holds` lists the work it
plans, in the order it starts, by [item](glossary.md#item) id (`01KCZ3Q8M2V7H4N6PXRB5TAD9E`): staged docs in
`.jig/project/staging/` and [specs](glossary.md#spec). A scope holding entries is done when every one
has ended, so nobody ticks a box to show progress: an item is staged, specced once its spec is
written, under way while a job builds it, done once that job's note lands on trunk, and cancelled
once dropped, split or joined.

`python3 .jig/jig.py roadmap hold alpha/screen <staged doc>` puts an entry
at the end of a scope's list, by its id, and `roadmap unhold` takes it off. Holding a staged doc
gives it an id if it has none and tracks it: it's committed where it is, in `.jig/project/staging/`, with the roadmap
change, on your yes. Staged docs nobody holds stay untracked. When a held doc becomes its spec
(`jig staging resolve`), the same file moves into the specs folder and keeps its id, so the
roadmap doesn't change; a held doc you drop (`jig staging drop <file> --reason "…"`) takes its
entry with it. No spec names its scope: `jig item show <id>` and `jig status` say what holds it.

A metarepo's roadmap also holds its pararepos' items, by their ids, while the files stay in the
pararepo that builds them. The metarepo learns that one ended from a message the pararepo's hook
sends, and `roadmap record` writes it into the roadmap's `ended` list (`{"item", "end", "into"}`).
Until then the item reads under way there.

Each phase has a type, read from its name: a Greek letter (`alpha`, `beta`) is Prototype,
`Pilot A` is Pilot, and any other name, such as `Launch`, is Production. A product's name
from the glossary in front doesn't change that: `Widget Alpha` is Prototype. A stand-alone
repo's phases are one order, whatever product they name. Within a product the types run
Prototype, then Pilot, then Production, and the hook refuses a roadmap on trunk that puts
them out of order.

The roadmap is a JSON file in jig's folder, records nobody reads by hand: `jig roadmap draft` writes
it as a draft to edit, and `roadmap edit` checks it and writes it. `python3 .jig/jig.py roadmap show`
draws it as a chart, each scope in the column one past what it waits on.
`python3 .jig/jig.py roadmap` can show part of the roadmap: `--product Widget --phase alpha` is
what's in Widget alpha, and `--type`, `--state` and `--owner` narrow it the same way, with or
without `show`.

Work you've named but haven't placed in a phase yet is held by the roadmap's `no_phase` list, as
entries as a scope holds them.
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
staged, and while a `.jig/product/cites.json` row is changed, missing, behind or not reached,
or the file has the wrong shape.

## Releases

Every repo ships its own way, through one command. `python3 .jig/jig.py release` runs the repo's
own `.jig/process/scripts/release.sh`. That could build a plugin file for one repo, or a `.dmg` and an
`.exe` for another. jig checks that the files it promised came out, then tags `vX.Y.Z`. After
the tag, `.jig/process/scripts/publish.sh` sends it out.

The first time, `/jig:release` asks what the repo builds and writes the script with you.
