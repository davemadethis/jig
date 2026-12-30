# Pages

The product is described under `docs/`, one page per system. A page says what's true of its system on
[trunk](glossary.md#trunk) today, in plain present tense. It isn't a rulebook, a plan or a changelog.

## The page contract

Every page keeps the [page contract](glossary.md#page-contract):

1. A lead paragraph, with no heading, saying what the system is and why it exists.
2. Sections named for what the code has (Schema, Renderer, Sync), never Overview or Notes.
3. An optional Talks to section: what crosses the system's boundary.
4. An optional Invariants section: pointers only, to the system's entries in `.jig/product/promises.md`.

A page stays a single file until it has something else to hold, like a datasheet or a subsystem's
page. Only then does it get a folder.

## The glossary

Your own words live in `docs/glossary.md`, one heading per
term, so any page can point at one. It takes one form: the `# Glossary` title first, then
`# Basic terms`, then each product as a `#` heading with a `Repo:` line (the repo that builds it, or
`none`) and a `Kind:` line (`software` or `hardware`), each feature as a `##` under its product, and
each term as a `###`. A term belongs to the repo its product's `Repo:` names. The hook refuses a
change that breaks the form, `jig merge` keeps it sorted, and `jig glossary` reads and adds terms.

## What a page may point at

Docs point only at docs. The root files may point into `docs/`, but a page never points back
out. A page also never names a plan, a [phase](glossary.md#phase) or a [handoff](glossary.md#handoff). The hook refuses those lines.

## Levels

A page sits at one of two levels: a system's, or a subsystem's under it. A page any deeper is folded
into its subsystem's page, unless the map's `deep_subsystems` gives its folder a reason. `jig survey`
says which level a page belongs on, from the code it covers and what imports that code.

## The always-loaded file

Agents read one instructions file at the root on every task, and a long one gets ignored
wholesale. jig keeps it under 40 lines: what the project is, its commands, and the rules every
task needs. Everything else loads only when a task calls for it. The rulebook,
`.jig/process/rules/`, one ruleset a file, holds every rule the hooks enforce.
A file, a ruleset or a page that drifts from this shape is named on the [tune-up line](commands.md#the-tune-up-line).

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

## Findings

What survey and update list about pages are findings, and each has an id: its kind, then its path or the thing it names. `finding_id` makes the id a finding is listed under; jig builds one of the same shape itself to look an answer up, or to keep it when a page moves. Your answer to one is kept under that id in the config's `findings`: approved,
deferred, or an exception with its reason. So a finding is asked once.

## Commands

- `python3 .jig/jig.py glossary "<term>"` prints a glossary term: where it sits (product, feature), its definition, its fields and the repo that controls it. `glossary add "<term>" --text <t> [--under <product>[/<feature>]]` writes a term in its sorted place, and `--repo <repo|none> --kind <software|hardware>` writes a product. The glossary is one form: the `# Glossary` title, `# Basic terms`, then a product per `#` with its `Repo:` and `Kind:` lines, a feature per `##`, a term per `###`. `jig merge` re-sorts it.
