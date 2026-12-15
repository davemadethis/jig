# Decision records rules

A repo keeps two kinds of file. A **record** is written once and changes only on its status
line: a decision record, a handoff note, a retro. A decision record is deleted once a later
record replaces it, git keeping it, so the folder holds one record per decision in force. A **ledger** item lives
only while it is open, and its file is deleted once it is settled, git keeping it: an idea, a
workaround, a buffer claim, a job's deferred findings. This ruleset covers decisions, ideas, the
changelog and moves between repos.

## Decision records

A decision is a file of its own, `.jig/product/decisions/NNNN-<slug>.md`, written from
`.jig/process/templates/decision.md`, one page at most:

```
# 0012. Store opens graph.sqlite read-only

- **Date:** 2026-11-10
- **Status:** in force
- **Touches:** docs/store/store.md

## Context
## Decision
## Consequences
## Replaces
```

The title states the decision. The Status is `in force`, or `superseded by NNNN`. `## Context`
says what made a choice necessary, `## Decision` what was chosen, `## Consequences` what it
forbids, what it costs and what it makes easy, and `## Replaces` the earlier record it replaces
(its number), an idea as `idea NN (<its last commit>)` (Ideas), or `nothing`. A record says what is
true now, with no leftover not (`rules-docs.md`, Documentation): what was wrong goes in
`## Context`. A record `jig update` converted from the single log keeps who decided as `- **Decided by:**`. A record is about the
product (`rules-docs.md`, Documentation, Product and project): a priority order, a delivery
queue or a phase is the roadmap's, never a record, and a record names no spec, handoff or scope.

**What belongs**: a choice that outlives its spec. A spec's own Decisions stay with the task,
and history stays in git.

**Numbers.** A job writes a new record as `new-<slug>.md`, so no job waits for a number and
pages can cite it before the merge. `jig merge` gives it the next number, past the highest the
folder has ever held in git's history, so a number is never reused, and rewrites every citation
of it in the merge commit (its path, and `D-?<slug>`). A merge that stops on conflicts numbers
them with `jig merge --number`, once they are resolved and added, before its commit. A record
or idea `jig staging resolve` writes on trunk is numbered there the same way (`rules-staging.md`,
Staging); a metarepo's trunk takes records only by a merge, so there the resolve refuses, naming a job. On trunk
every record is numbered: M2 refuses a `new-` record there, and `jig release` refuses to release
one. A record's id is `D-` and its number (`D-0012`); `jig decision 12`, `D-12`, `0012` and its
path name the same record.

**Never edited; deleted once replaced.** A committed record changes only on its status line. A
change of mind is a new record whose `## Replaces` names the old one, and the old one is
deleted in the same commit: git's history keeps its text, and the new record's Replaces says
where it went. A record still on disk whose status says `superseded by <the new one>` (written
when superseded records stayed) is deleted in any later commit; `jig update` lists each. A
record whose Replaces names another that stays on disk with no such status amends it. Replaces
may name a record the folder no longer holds, never a number it has never held. `jig merge`
writes `.jig/product/decisions/README.md`, one row per record on disk with its number, title,
date and status, and `amended by NNNN` where a later record amends it; no one edits it by hand.
Otherwise a record leaves its repo only by moving to another repo of its family, with a move
line (Moves). `jig decision <number>` reads a deleted record from git, with the record that
superseded it.

**Touches** names the pages the decision rules on, comma-separated, as pointers
(`<repo>/<path>`, `<repo>:<path>`, or a path of this repo's own), each page in either form. A
page is a docs page: under `docs/`, or a system's page; in a metarepo, a page under
`docs/`. A pararepo names its metarepo's page for anything they share (a product, feature,
principle or concept: `<meta>/docs/<genre>/<page>.md`, read from the cache at the pin) and its
own pages for what is its alone; a metarepo names only its own pages; a repo with neither names
its own docs pages. A bare `docs/…` is always this repo's page: a metarepo named `docs` is
reached as `docs:<path>`. With no cache at the pin, a metarepo pointer is checked for its shape
only, a docs page. Pages are the shared vocabulary, so two repos laying one feature out in
different folders still meet on it.

Not every decision rules on a page. One that rules on a term, such as how products are named,
names it in the glossary: `docs/glossary.md § <term>` (`<meta>/docs/glossary.md § <term>` from
a pararepo), the term a heading there at any of its three levels, matched whole. A genre's term
is its glossary heading. `§` names a glossary term only, never a heading of another page, and a
term holding a parenthesis can't be named. A term may hold a comma: what follows it up to the
next pointer is the term's. One that rules on no page and no term, such as a rule for the whole
repo, says so as the whole field: `none — <reason>`, with an em dash or ` - `. The review reads
the reason.

**The rule sentence.** `## Decision` opens with what the decision rules, as *When <situation>,
<outcome>.*, or *Always, <outcome>.* Two records that contradict each other govern one
situation with different outcomes, and this sentence is where a reader sees that side by side.
No hook judges it; the review reads it.

**Peers.** Two records in force are peers when their Touches name one page, in either form, or
one names a page above the other's, or both name one glossary term. A pointer to the whole
glossary meets every term, and a term never meets the pages of its genre. A record that touches
none has no peers. Peers come from this repo's records; in a pararepo, from the metarepo's at the
pin; in a metarepo, from each registered pararepo's on its trunk (`jig repos`). Records jig
can't read (no cache, a cache at another pin than the pin, a pararepo not found) are named.
`jig decision <n> --peers` prints a record's peers with their rule sentences; `<repo>/<n>`
picks the repo when the number is in more than one. In a metarepo, `jig survey` names each of
its pages two pararepos' records touch while none of its own does: that ruling is probably the
metarepo's.

**Checked** by the hook (M2), on every commit that touches the folder: a record is
deleted only in the commit adding the record whose Replaces names it, in a later one once its
status names that record, or by a move, and never edited but on its status line; a record added or changed has its
template's fields and sections, and Touches whose every page and term is there, or
`none — <reason>`; a superseded status names a later record whose Replaces names it back; a
Replaces names a record the folder holds or once held; on trunk, every record is numbered; and the README is
jig's. On a branch the folder is judged from where the branch left trunk, so a later commit may
correct an earlier one as their squash would.

`jig decision <n>` prints a record and its supersedes chain, oldest first, and names what holds
now; `jig decision --page <page>` lists the records touching a page; `jig reading-list --claims`
reads them as it reads pages.

## Ideas

What is still to be researched before it can be decided, scoped, built and documented is an
idea: a ledger item, `.jig/product/ideas/NN-<slug>.md`, written from
`.jig/process/templates/idea.md`. Its fields are Date, Status (`open`, or `proposed` when an
answer is put forward) and Touches, then `## Question`, `## What leans on it` and `## How it's
settled`. A job writes it as `new-<slug>.md`, and `jig merge` numbers it as it numbers a record,
from the ideas' own numbers, never reused. Its id is `idea-` and its number (`idea-03`). A
question that binds others is written as an idea when it is asked, so it can be cited before
it is answered. An idea changes in place while it is open.

An idea leaves by deletion, one of three ways, each refused otherwise:

- **decided**: the commit deleting it adds the record whose `## Replaces` names it as
  `idea NN (<its last commit>)`, or, for an idea the same job opened (`new-<slug>.md`), as
  `idea ?-<slug>`, which `jig merge` rewrites to `idea NN (<its last commit>)`, numbering it
  past the ideas' highest;
- **dropped**: the commit message says why, on a line `Dropped idea NN: <reason>` (the
  commit-msg hook reads it);
- **moved**, in a repo of a family, with its move line (Moves).

**Labels.** An optional `- **Labels:**` field names glossary terms, each a term a scope's labels
name here, checked by the same rule and refused by field. Against the repo's own glossary every
idea's labels are judged, so a glossary change that drops a term an idea names is refused.
Against the metarepo's (a family planning from its roadmap), only the labels a commit adds or
changes are judged, since the metarepo changes its glossary in commits of its own; with the
metarepo out of reach they pass with a warning.

`jig ideas [--label <term>]` is the research list: each idea with its status, labels and
touched pages, in a metarepo each registered pararepo's too, read on its trunk and named by repo.
`jig decision idea-NN` prints an idea, and one the folder no longer has from git, with the record
that decided it. `jig reading-list <paths>` shows each page's ideas, then its records in force, and peers read them.

## The changelog

What changed, grouped by release, is `CHANGELOG.md` at the repo root, in Keep a Changelog's
shape, which `jig init` writes. It opens with two lines saying so, that versions are
MILESTONE.FEATURE.PATCH (`rules-release.md`, Versioning), and what breaking means here. Then two
kinds of section, top to bottom:

- `## Unreleased`: change lines since the last release.
- `## vX.Y.Z - YYYY-MM-DD`: one per release, newest first, with a plain hyphen.

**Change lines** go in Keep a Changelog's groups and order: `### Added`, `### Changed`,
`### Deprecated`, `### Removed`, `### Fixed`, `### Security`, an empty group left out. A line is
one change, with an area prefix where it has one (`GLOSSARY: Add "vault"`). A change that is a
decision is recorded once, as its record; the one duplicate allowed is a `**Breaking:** …
(0007).` pointer in its group. Any change a reader of the release can act on gets a line.

**Writing it.** Anyone writing the changelog writes for anyone deciding whether to take this
release:

- Lead with what changes for that reader, in their words, not the code's. One change per line,
  in the imperative or the past tense, the same throughout a section.
- Say what a reader must do when they must do it: a breaking change says what to change, in a
  `**Breaking:**` line; it doesn't set the release's level (`rules-release.md`, Versioning).
- No commit hashes, file lists or internal names a reader can't act on; link a page by its
  heading instead.
- Deprecate before removing: a removal names the release that deprecated it.
- A yanked release keeps its section, with ` [YANKED]` on its heading and one line under it
  saying why and what to pin instead.

**Released sections** are frozen: they are what that version told its readers. Any change to
one is refused (M3), except adding ` [YANKED]` and its line. `jig release` renames
`## Unreleased` to the version's heading and adds an empty one above it. A repo that never
releases just grows Unreleased. On a branch, the changelog is judged from where the branch left
trunk, as the records are.

## Moves

In a repo of a family (`rules-metarepo.md`, `rules-pararepo.md`), a claim is handed to the repo
that owns it, down to a pararepo, up to the metarepo, or sideways to another pararepo
(`rules-metarepo.md`, What the metarepo holds). A record, an idea, a page or a section moves;
`jig move` runs both steps. The commit removing it here adds its **move line** under
`## Unreleased` `### Removed`, its forwarding address:

```
- D-0040: moved to app/.jig/product/decisions/0016-store-read-only.md.
- idea-03: moved to app/.jig/product/ideas/02-sync-cadence.md.
- docs/ui.md: moved to app/docs/ui.md.
- docs/ui.md § Build: moved to app/docs/ui.md § Build.
```

A record leaves only this way, and a moved record lands in the receiver unnumbered, its
Touches `none — moved from <repo>` and its Replaces `nothing` (its chain stays here), numbered
there by that repo's merge. A page or an idea needs no line to leave, but takes it all the same,
so readers see it moved, not removed.

The hook checks a move line the commit adds: it is under `## Unreleased` `### Removed` (a move
line anywhere else is refused, and nothing reads one there); it is the only move line for its
record, idea, page or section, in the changelog or the commit (a line not yet released may be
corrected in place); the repo is of this one's family (a metarepo's `paras`; for a
pararepo, its metarepo and the `paras` its metarepo's trunk lists), and a repo with no
family is refused, saying so; the commit removes what moves, and a record that another in force
supersedes doesn't move (its successor is what moves); and the target is on that repo's trunk,
read through `jig repos`, whose changelog there has the **moved-from line** naming this repo's
thing ("land it there first, with its moved-from line").

The moved-from line is the move's record at the receiving end, under `## Unreleased`
`### Added`, one form for all four, as the move line is:

```
- .jig/product/decisions/0016-store-read-only.md: moved from meta/.jig/product/decisions/0040-store-read-only.md.
- docs/ui.md § Build: moved from meta/docs/ui.md § Build.
```

A `new-<slug>.md` written there is numbered with its record at the merge, the line with it. The
hook checks a moved-from line the commit adds: it is under `## Unreleased` `### Added`
(anywhere else it is refused, as a misplaced move line is); its repo is of the family; and on
that repo's trunk the thing is still there (the move pending), or that repo's move line for it
points here; neither, it is refused, naming the file it read. A commit removing or rewriting a
moved-from line is refused while that repo's trunk has a move line pointing here: it is that
move's record. Family members are matched by checkout, as `jig repos` finds them, so an alias is
no stranger; a pararepo whose metarepo can't be reached reads no family, and its lines pass with
a warning naming the metarepo. A record that replaces a moved one is refused: its home is the
other repo now. A target that repo lacks is refused, naming the file it read, and one in a repo
that can't be reached passes with a warning.

Released, the line is frozen like any change line, so the map from old path to new home needs
no history: a supersedes chain that reaches a moved record ends at its pointer, and `jig
decision`, `jig reading-list --claims`, `jig sync` and the pin-bump request name it, matched by
number (`D-2` is `D-0002`). At the receiving end, `jig decision <n>` prints `moved from
<pointer>`. For a moved record, `jig decision` reads it from git, with the commit and release it
stood in.

## Before records

A repo whose trunk still has the single log, `.jig/product/decisions.md` (and
`.jig/product/ideas.md` beside it), is on an older layout: `jig update --apply` converts it, in
two runs (`/jig:update`). Each entry becomes a record numbered as its `D-NNN`, its prose placed
under Context, Decision and Consequences (a part it can't place stays whole under Decision, and
the run names it); a superseded entry the log removed comes back from git as a superseded record;
each idea becomes an idea file; the log's `## Unreleased` and release sections become
`CHANGELOG.md`; and every citation `§ D-NNN` of the log becomes its record's path. A repo that
also has a folder of decision records keeps the folder's numbers, its log entries taking the
next ones. A citation of `<log> § D-001` left unrewritten (a metarepo's page, a pararepo's)
names, by number, the record or idea that holds that entry now, since the log and the ideas file
ran one sequence and the counter still counts it; in a repo that renumbered, the old log's title,
which git keeps, names the record. A pointer into another repo's log (`M/.jig/product/decisions.md
§ D-001`) is that repo's pin bump's to rewrite, not this conversion's. Until trunk has the records, a pin of an older metarepo is read as records all the
same.

`jig update` lists a root `CHANGELOG.md` jig didn't write, a decision register, and a **folder
of decision records** (the ADR layout, adr-tools or MADR: a folder that directly holds two or
more files named `<n>-<slug>.md`, `adr-` before the number allowed, each with a status jig reads,
one of them decided) as files to review, and changes none of them on its own. `jig update
--merge-log` shows the records they would make; on the owner's yes, `--apply --merge-log` writes
them and removes the old files, in one write:

- each release section keeps its lines as written in `CHANGELOG.md`, its heading in the
  changelog's form;
- an accepted row or record becomes a record, dated when it was accepted, its who kept as
  `- **Decided by:**` (or `not recorded`), a row superseded by another becoming the one the
  newer record replaces; an open or proposed one becomes an idea;
- a rejected or deprecated one is left out, since git keeps it, its number still taken;
- an ADR folder's records take the next numbers above every one the repo has named, never their
  own; a relation naming a record by number names its new one, and the run lists what it can't
  map; in the same change every tracked Markdown file's citation of a record (a path or link to
  its file, `record N`, `ADR N`) becomes the new record's path, the rest listed to change by hand;
- in the board, `append_files` and a `reserve` counter over the old files count the records
  instead.

Nothing the owner wrote is dropped. What has no place in a record (a preamble, a note naming
several ids, a section of its own) stays in its old file, which keeps only that, and the run
lists each piece to move by hand. A row the old checks refused is refused here too, before
anything is written. In a metarepo the merge is a change to its files, so it is a job: run on
trunk, `--apply --merge-log` refuses and names `jig open`; in the job's worktree it writes
everything but the board, the job merges like any other, and `--apply --merge-log` on trunk then
rewrites the board. Elsewhere it runs on trunk, board included.
