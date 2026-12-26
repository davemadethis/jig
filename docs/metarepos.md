# Metarepos

Some products are several repos: an app, its firmware, the hardware it runs on. They have to agree
on names, decisions and contracts. A [metarepo](glossary.md#metarepo) holds, as docs only, what
belongs to no single product (What a metarepo holds, below); a contract with an artifact is led by
the repo holding its files and tests, and the others cite it. Each [pararepo](glossary.md#pararepo)
plans from the metarepo's roadmap and cites its docs, and nothing copies them.

## Setup

A repo's `.jig/process/config.json` says two things about its place among repos: `docs_only: true`
in a repo that holds docs and no code, and `head`, the name in `jig repos` of the repo that heads
its [family](glossary.md#family). The head's config gives the `family` its name. Nothing lists the
members, and jig reads the rest off those keys: a docs-only repo is a metarepo, a repo whose head is
one is a pararepo, and any other is an orthorepo. `.jig/process/rules/rules-repos.md` defines each key.

`jig init` makes an orthorepo. You write the family's keys by hand, the head's first and then each
member's, in a commit on that repo's trunk. The declaration travels with the repos: on a new
machine, clone them, run `python3 .jig/jig.py repos add` in each, and `jig repos` shows the family.
`jig status` opens with the family's line: its name, head and members, or the head it couldn't find.

A metarepo's pages sit in genre folders under `docs/`, listed in `genres` in
`.jig/product/systems.json`: products, features and concepts, or your own; the family's principles
are in its `.jig/product/promises.md`.

Two rules hold in a metarepo: it holds no code (M1), and its trunk takes only merges (M4). Deleting
a file counts as a change. jig's own files are excepted, and so is deleting a decision record whose status
names the one that superseded it.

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
the spec. A move changes no roadmap. From a pararepo it prints each line of the metarepo still naming
the old place, for a request staged there. If the receiver drops what was sent, its owner says so,
and deleting the move's spec lets step 1 send it again.

## Editing the roadmap

The metarepo's hubnode writes its [roadmap](glossary.md#roadmap) on your yes, with
`python3 .jig/jig.py roadmap draft` and `roadmap edit`. A pararepo asks for a change to its products'
sections by staging a `kind: roadmap` file in the metarepo; in the pararepo those commands refuse
and say so.

Work lives in the repo that builds it. A pararepo's staged files and specs stay in the pararepo,
and the metarepo's roadmap holds their ids. The pararepo asks for a
hold in that same way, naming the item by its id (`jig item id`). `jig roadmap`, in the metarepo or
any pararepo, reads each item's state on its own repo's trunk as it runs, so work that lands in one
repo shows done in all of them. An item whose repo isn't on this
machine reads `not reached`, and whatever waits on it keeps waiting.

A family has one roadmap when its metarepo has one. Where the metarepo has none, each pararepo keeps
its own, as a stand-alone repo does. To bring them together, each pararepo stages its
product and [phases](glossary.md#phase) in the metarepo, and once the metarepo's trunk holds them,
removes its own roadmap file. Its items stay where they are.

## Waiting on another repo's work

A spec or staged file can wait on an item of any repo `jig repos` lists: `after: app:<item id>` in its
header. `jig open` refuses the spec until that item is done on the other repo's trunk. When the
other repo isn't on this machine it refuses too, and names the repo as not reached.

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
wrong repo moves by hand, on your yes: a spec in each repo, the one that deletes waiting on the one
that lands.
