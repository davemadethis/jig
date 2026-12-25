# Metarepos

Some products are several repos: an app, its firmware, the hardware it runs on. They have to agree
on names, decisions and contracts. A [metarepo](glossary.md#metarepo) holds, as docs only, what
belongs to no single product (What a metarepo holds, below); a contract with an artifact is led by
the repo holding its files and tests, and the others cite it. Each [pararepo](glossary.md#pararepo)
plans from the metarepo's roadmap and cites its docs, and nothing copies them.

## Setup

A repo's `.jig/process/config.json` says what kind of repo it is: `kind` is `ortho` for a repo of
its own (an orthorepo, what `python3 .jig/jig.py init --visibility public|private` makes), `meta` or `para`. A metarepo and its
pararepos are a mono [family](glossary.md#family), written the way every family is: each config
holds the family's `type` (`mono`), its one `head` (the metarepo, `null` in its own config) and,
in the head's, its `members` (the pararepos it leads), beside every repo's `visibility`. Every key
is in every config, `null` where unused; `.jig/process/rules/rules-repos.md` defines them all, and
the other types of family: `meso`, a private repo and its publics, and `poly`, two or more orthorepos.

`jig init` makes an orthorepo. You write a family's keys by hand, the head's and each member's, in
a commit on that repo's trunk. `python3 .jig/jig.py repos` lists the repos on this machine with the
kind each one's config says, and `jig status` opens with the family's line: its type, head and
members, and who couldn't be reached.

A metarepo's pages sit in genre folders under `docs/`, listed in `genres` in
`.jig/product/systems.json`: products, features and concepts, or your own; the family's principles
are in its `.jig/product/promises.md`.

Two rules hold in a metarepo: it holds no code (M1), and its trunk takes only merges, jig's own
files excepted (M4).

## Citations

A repo cites another's page as `<repo>/<path> § <heading>`, or a decision by its record's
path, `<repo>/.jig/product/decisions/0012-<slug>.md`. Each claim has one home and is stated
only there. Everywhere else cites it. A question the pararepos have to wait on is an
idea in the metarepo's `.jig/product/ideas/`, cited by its path before it's answered; once it's
decided, the record that replaces it is what to cite.

The text a repo relies on is listed in its `.jig/product/cites.json`, one row per cited file or
section, each stamped with the text as it was last read. `python3 .jig/jig.py cites` names each row
whose text changed or is missing, and a release refuses until each is walked. Text a build needs at
a release is a row holding that tag. `.jig/process/rules/rules-docs.md` (Cites) has the whole of it.

A claim lives in the metarepo when it belongs to no single product. Otherwise it lives with its one
owner, and the metarepo cites it there.

## Asking another repo for a change

No repo writes another's text. It stages a file there (see [staging](glossary.md#staging)), and
that repo's owner answers it. A repo working ahead of a text it cites re-stamps the row and stages
its request: the staged request is the only record of the difference.

## Moving claims

A claim found to have only one owner moves to it: down to a pararepo, up to the metarepo, or
sideways to another pararepo. The receiving repo lands the text first, with a line in its log
saying where it came from: it arrives through [staging](glossary.md#staging) and
a job there. Then the sending repo removes its copy, with a line saying where
it went. The hook refuses that line until the receiver has its own.
`python3 .jig/jig.py move <what> --to <repo>` does both steps, one per `--apply`.
The removal runs in a job opened from the move's spec, in any repo, and that job's merge closes
the spec. A moved page moves no roadmap scope: each stays in its phase and product, its `touches`
re-pointed at the page's new path. From a pararepo it prints each line of the metarepo still naming
the old place, for a request staged there. If the receiver drops what was sent, its owner says so,
and deleting the move's spec lets step 1 send it again.

## Editing the roadmap

`python3 .jig/jig.py roadmap draft` writes the [roadmap](glossary.md#roadmap) a repo plans from to a draft outside its
tree, and `roadmap edit` checks it and writes it. A pararepo may change only its own products'
sections. Its edit is one file staged in the metarepo, `roadmap-<repo>.md`, which a later edit
rewrites; the metarepo's hubnode writes it into the roadmap on your yes.

Work lives in the repo that builds it. A pararepo's staged files and specs stay in the pararepo,
and the metarepo's roadmap holds their ids. `roadmap hold` in a pararepo's trunk checkout gives
the item its id if it has none, stages it there, and puts the hold in that same file. When a pararepo's trunk commit ends
a held item, its hook sends the metarepo's hubnode a message on `jig/messages/<repo>`. `jig inbox`
lists it there, and `roadmap record` writes the end into the roadmap's `ended` records for the
hubnode to commit. Until then the item reads under way in the metarepo, and nothing waiting on it
moves.

A metarepo with one pararepo may leave the roadmap to it. When a second joins, each pararepo
keeping its own moves it in by hand, so one roadmap orders the work of them all: it stages its
product and [phases](glossary.md#phase) in the metarepo, and once the metarepo's trunk holds them,
removes its own roadmap file. Its items stay where they are.

## Settlements

A change that crosses the metarepo and its pararepos is settled by the family's coordinator
(see [Workflows](workflows.md#coordinators)), with each repo's hubnode. Its settlement is one
staged `decisions` item in the metarepo's staging folder. The metarepo's hubnode resolves it into
decision [records](glossary.md#record) on the owner's word, each point's ruling citing
the positions it came from. The pararepos take their parts from those records, as from any
other.

## Design sessions

A [designer](glossary.md#designer) is a design session for a repo, or for one thing designed in
it, kept outside it. It keeps the owner's running record of what it designs and drafts what the
repo will get. It reaches the repo only by staging files and writing to its [inbox](glossary.md#inbox).
A metarepo has designers too, its own and one per product: each reads the metarepo's pararepos and
sends only to the metarepo's inbox. On a product or repo ruling, a pararepo designer's word stands
over a metarepo designer's; where both quote the owner and the quotes clash, the hubnode asks the
owner. A [sketcher](glossary.md#sketcher) sketches for any of them.

## What a metarepo holds

The metarepo holds only what belongs to no single product: which repo builds which product, rules binding several products with no
artifact, the one roadmap and its cross-product waits, which versions work together, products
with no repo, and the decisions settled between products. A contract with an artifact is led by
the repo holding its files and tests, and the others cite it; a term lives where its code is; a
decision, a page or queued work about one product is the repo's that builds it. What sits in the
wrong repo moves with `jig move`, on your yes.
