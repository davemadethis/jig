# Designers

A [designer](glossary.md#designer) is a design session for a repo, or for one thing designed in
it, kept outside it. It keeps the owner's running record of what it designs and drafts what the
repo will get. It reaches the repo only by staging files and writing to its [inbox](glossary.md#inbox).
A metarepo has designers too, its own and one per product: each reads the metarepo's pararepos and
sends only to the metarepo's inbox. On a product or repo ruling, a pararepo designer's word stands
over a metarepo designer's; where both quote the owner and the quotes clash, the hubnode asks the
owner. A [sketcher](glossary.md#sketcher) sketches for any of them.

## Folders

A designer's folder is outside every repo, and holds `record/`, `drafts/` and `staged/`. The
[list of repos](registry.md) points to it, under the repo's entry, one for the repo and one for each
product. One folder is one designer's.

## Sketches

A sketcher works in `sketches/<slug>/` inside its designer's folder, and keeps its own `record.md` and
`handoff.md` there. Every other file in it is a sketch. The designer marks each one it has looked at, in
`record/sketches.md`: taken, declined, parked, or staged by the sketcher. `jig designer` lists the
folders with a sketch not yet marked.

## Commands

- `python3 .jig/jig.py designer <repo> [--product <name>]` makes the session that repo's designer: it makes the folder, writes the pointer and prints what is there. `--folder` names another folder, and `--drop` takes the pointer off and leaves the folder.
- `python3 .jig/jig.py sketcher <repo> [--product <name>] --name <slug>` makes a sketcher's folder, `sketches/<slug>/`, in that designer's folder, which must be readable here. It writes nothing to the repos list.
