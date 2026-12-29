# Decisions

A decision, once made, is written down with its reason, so no session has to ask again or undo it by
accident. What isn't decided yet is an idea. This page covers both, and the workaround, the third thing
a repo has to remember about itself.

## Records and ledgers

A repo keeps two kinds of file. A [record](glossary.md#record) is written once and changes
only on its status line: a decision record, a [handoff](glossary.md#handoff) note, a retro. A
decision record is deleted once a later one replaces it, and git keeps it.
A [ledger](glossary.md#ledger) item lives only while it's open: an idea, a workaround, a job's deferred findings. Once it's settled, its file is deleted and git keeps it.

## Decision records

Each decision is a file of its own, `.jig/product/decisions/0012-store-read-only.md`: a title that
states it, its date, its status (`in force`, or `superseded by` a later one), the pages it touches,
and four short sections: Context, Decision, Consequences, and what it Replaces. A job writes a new
one as `new-store-read-only.md`, and the merge gives it the next number, rewriting every citation.
`jig staging resolve` on trunk numbers the records it lands. `give_numbers` works each number out, past every one the folder ever held, so none is given twice. An [idea](#ideas) that one job both opens and decides gets its number from `decided_new_ideas`, in the same way. A record's id is its number, `D-0012`, in every repo.

You change your mind by writing a new record whose Replaces names the old one, and deleting the
old one in the same commit. The folder holds one record per decision in force; git's history
holds the rest, and `.jig/product/decisions/README.md`, which jig writes whenever it numbers a record, lists every record on disk with its status. A record still on disk whose status says `superseded by` a later one is
from before, and `jig update` lists it to remove.
A draft, staged or written in the repo, is read against the decisions in force before it lands, and
a clash is yours to settle: the draft changes, or the decision does.
Each record names the pages it touches. When two touch one page, the handoff has to say whether
they agree. `python3 .jig/jig.py decision 12` prints a record and what replaced it, from git if it was deleted.

## Ideas

What you still need to research before you can decide it is an [idea](glossary.md#idea), a ledger
item in `.jig/product/ideas/`: the question, what leans on it, and what would settle it. An idea
leaves when it's settled: decided, in the commit adding the record that replaces it, or dropped,
with the reason in the commit message. Ideas carry
[labels](glossary.md#label), and `python3 .jig/jig.py ideas` lists them.

## Workarounds

A patch is allowed. Each one is a workaround: a `WORKAROUND:`
comment in the code, and a record in `.jig/process/workarounds/`. The hook refuses the commit if the record is missing, so nothing gets patched quietly. Both go in one commit when the fix lands.

## Commands

- `python3 .jig/jig.py decision <n>` prints a decision record and its chain of replacements (`12`, `D-0012` or its path; `idea-03` for an idea); a deleted one is read from git, with the record that superseded it. `--page <page>` prints each record whose Touches names the page, or a term on it.
- `python3 .jig/jig.py ideas [--label <term>]` lists the ideas still to research, with their labels. In a metarepo it lists its pararepos' too.
- `python3 .jig/jig.py reading-list <files>` lists the systems those files belong to, with their pages and tests, then the pages to read before touching them, the ideas still open on them, and the decision records in force on them.
