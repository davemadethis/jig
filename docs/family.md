# Family

Some products are several repos: an app, its firmware, the hardware it runs on. They have to agree
on names, decisions and contracts. A [metarepo](glossary.md#metarepo) holds, as docs only,
[what they share](#what-a-metarepo-holds). Each [pararepo](glossary.md#pararepo)
plans from the metarepo's roadmap and cites its docs instead of committing a copy.

## Setup

Three keys in a repo's `.jig/process/config.json` give its place in a [family](glossary.md#family): `docs_only`, `head`
and `family`. [Interoperability](interoperability.md#declaration) says what each holds and which kind of repo they make. No config lists the members.

`jig init` makes an orthorepo. You write the family's keys by hand, the head's first and then each
member's, in a commit on that repo's trunk. The declaration travels with the repos: on a new
machine, clone them, run `python3 .jig/jig.py repos add` in each, and `jig repos` shows the family.
`jig status` prints the family's line: its name, head and members, or the head it couldn't find.

A metarepo's pages sit in genre folders under `docs/`, listed in `genres` in
`.jig/product/systems.json`: products, features and concepts, or your own; the family's principles
are in its `.jig/product/promises.md`.

Two rules hold in a metarepo: it holds no code (M1), and its trunk takes only merges (M4). Deleting
a file counts as a change. jig's own files are excepted, and so is deleting a decision record whose status
names the one that superseded it.

`my_entry` finds which repo in `jig repos` a checkout is, for its family, its links and the privacy search: by its folder, or by the address of its git remote, so a second clone is the same repo there. A message's `to` and a staged file's `target` find a listed repo by its folder alone.

## What a metarepo holds

The metarepo holds only what belongs to no single product: which repo builds which product, rules binding several products with no
artifact, the one roadmap and its cross-product waits, which versions work together, products
with no repo, and the decisions settled between products. A contract with an artifact is led by
the repo holding its files and tests, and the others cite it; a term lives where its code is; a
decision, a page or queued work about one product is the repo's that builds it. What sits in the wrong repo [moves by hand](staging.md#moving-between-repos).

## Naming another repo

Inside a family, repos name each other plainly. Text in a repo names any other by its
[token](registry.md#tokens). `repo_ref` picks which when jig forwards a staged file to that repo. Where this machine has no token key it gives the plain name, and the commit hook then
refuses that text and says how to make the key.

## Settlements

A change that crosses the metarepo and its pararepos is settled by the family's coordinator
(see [Workflows](workflows.md#coordinators)), with each repo's hubnode, through the subnode it keeps
for that repo. Its settlement is one
staged `decisions` item in the metarepo's staging folder. The metarepo's hubnode resolves it into
decision [records](glossary.md#record) on the owner's word, each point's ruling citing
the positions it came from. The pararepos take their parts from those records, as from any
other.
