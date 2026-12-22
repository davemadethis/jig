# Metarepos

Some products are several repos: an app, its firmware, the hardware it runs on. They have to agree
on names, decisions and contracts. A [metarepo](glossary.md#metarepo) holds, as docs only, what
belongs to no single product (What a metarepo holds, below); a contract with an artifact is led by
the repo holding its files and tests, and the others cite it. Each [pararepo](glossary.md#pararepo) cites it as its trunk has it. The metarepo
points, and nothing copies it.

## Setup

A repo's `.jig/process/config.json` says what kind of repo it is: `kind` is `ortho` for a repo of
its own (an orthorepo, what `python3 .jig/jig.py init --visibility public|private` makes), `meta` or `para`. A metarepo and its
pararepos are a mono [family](glossary.md#family), written the way every family is: each config
holds the family's `type` (`mono`), its one `head` (the metarepo, `null` in its own config) and,
in the head's, its `members` (the pararepos it leads), beside every repo's `visibility`. A
pararepo also holds its `pin` and `contract_paths`. Every key is in every config, `null` where
unused; `.jig/process/rules/rules-repos.md` defines them all, and the other types of family:
`meso`, a private repo and its publics, and `poly`, two or more orthorepos.
`python3 .jig/jig.py family` prints the family, read from each member's trunk.

`python3 .jig/jig.py init --visibility public|private --meta` makes a repo a metarepo. Its pages sit in genre folders under
`docs/`, declared at init in `genres` in `.jig/product/systems.json`: products, features
and concepts, or your own; the family's principles are in its `.jig/product/promises.md`. Its entry files, what pararepos cite and what a release
counts, are fixed: its decision records, its ideas, and every page under `docs/`.
`python3 .jig/jig.py init --visibility public|private --para <metarepo>` makes a repo a pararepo of it, reading it on its trunk.
Its `--contract` globs name the files whose changes the metarepo has to hear about; when one names a file the
metarepo still holds, an artifact that belongs with the pararepo that will lead its contract, init pins the release it takes it from until it moves.
`python3 .jig/jig.py repos` lists the repos on this machine with the kind each one's config says.

Three rules do the work:

1. A pararepo writes to the metarepo only by branch, through `python3 .jig/jig.py propose`.
2. The metarepo holds no code, and no copy of a pararepo's content.
3. Only `python3 .jig/jig.py release` tags, so a pin never names a release that failed its checks.

## Citations

A pararepo cites the metarepo as `<metarepo>/<path> § <heading>`, or a decision by its record's
path, `<metarepo>/.jig/product/decisions/0012-<slug>.md`. Each claim has one home and is stated
only there. Everywhere else is a pointer to it. A question the pararepos have to wait on is an
idea in the metarepo's `.jig/product/ideas/`, cited by its path before it's answered; once it's
decided, the record that replaces it is what to cite.

A claim lives in the metarepo when another repo has to agree with it or build against it.
Otherwise it lives with its one owner, and the metarepo points there.

## Sync

`python3 .jig/jig.py sync`, on a pararepo's [trunk](glossary.md#trunk), refreshes a cache of the metarepo's trunk and checks every
citation against it. It names a page the metarepo moved, a heading it renamed, or a decision it dropped,
and reports what changed since the last sync only where this repo cites it. A change to a decision asks
every page that cites it whether it still holds.

When the metarepo releases, its changelog gets a `Works with:` line naming each pararepo's release, and
it stages a pin-bump request in each pararepo that pins a release whose consumed files the release
changed, listing them. A job brings the pararepo up to them and moves the pin: the one config key a
pararepo's branch may change.

## Proposals

A pararepo changes the metarepo by proposal, written up first as a [spec](glossary.md#spec). `python3 .jig/jig.py propose <spec> <slug>` opens a
`propose/<repo>-<slug>` branch on the metarepo with the change on it, the repo by its [token](glossary.md#token) outside the metarepo's family. The metarepo's owner
merges it and releases. A [job](glossary.md#job) whose spec waits on a proposal doesn't pass its [gate](glossary.md#gate) until the
metarepo's trunk has merged it.

`python3 .jig/jig.py propose --withdraw <branch>` takes back a proposal the metarepo will never merge.

## The buffer

A pararepo may work ahead of its metarepo while behavior settles. It can change what a metarepo
claim describes, as often as testing needs. Every such difference is a claim of its own in
`.jig/project/buffer/`: the claim on the metarepo's trunk, what the repo does now, and who decided. It lives
only while it's open: a change of mind deletes it and writes a new one that replaces it.

Before its build, the pararepo's release puts every open claim into one metarepo proposal, except
the claim `jig move-in` keeps for itself. When the metarepo's trunk merges it, the pararepo's next sync
deletes those claims in one commit.

## Moving claims

A claim found to have only one owner moves to it: down to a pararepo, up to the metarepo, or
sideways to another pararepo. The receiving repo lands the text first, with a line in its log
saying where it came from. Down or sideways it arrives through [staging](glossary.md#staging) and
a job there; up it's a proposal. Then the sending repo removes its copy, with a line saying where
it went. The hook refuses that line until the receiver has its own. Old citations keep resolving
through it. `python3 .jig/jig.py move <what> --to <repo>` does both steps, one per `--apply`.
The removal runs in a job opened from the move's spec, in any repo, and that job's merge closes
the spec. A moved page moves no roadmap scope: each stays in its phase and product, its `touches`
re-pointed at the page's new path. If the receiver drops what was sent, its owner says so, and deleting the move's spec lets
step 1 send it again.

A pararepo with a [roadmap](glossary.md#roadmap) of its own can move it into the metarepo's on the owner's yes. A metarepo with one pararepo may leave the roadmap to it. When a second pararepo joins, each pararepo keeping its own moves it in with `jig move-in`, so one roadmap orders the work of them all.
`python3 .jig/jig.py move-in --product <Name>` does it in two steps, one per `--apply`. First it proposes the
pararepo's [phases](glossary.md#phase) under the product's name, with the product's glossary heading (`Repo:` and `Kind:`) when the
metarepo has none yet, on one `propose/` branch. Its scopes keep what they hold, and its No phase
entries come too, all by id. The metarepo's hubnode decides the name and the phases together when
it merges that branch. Then the pararepo's roadmap leaves, and its items stay where they are.
After that, the metarepo holds the one roadmap for every product it lists.

## Editing the roadmap

`python3 .jig/jig.py roadmap --draft` writes the roadmap a repo plans from to a draft outside its
tree, and `roadmap --edit` checks it and writes it. A pararepo may change only its own products'
sections. Its edit lands as a buffer claim and a commit on its open roadmap proposal in the
metarepo, so nothing moves on the metarepo's trunk until it is merged there at the next sync. A
label the metarepo's glossary lacks is left off and staged there as a new term.

Work lives in the repo that builds it. A pararepo's staged files and specs stay in the pararepo,
and the metarepo's roadmap holds their ids. `roadmap hold` in a pararepo's trunk checkout gives
the item its id if it has none, commits it there, and puts the hold on its open roadmap proposal. When a pararepo's trunk commit ends
a held item, its hook sends the metarepo's hubnode a message on `jig/messages/<repo>`. `jig inbox`
lists it there, and `roadmap record` writes the end into the roadmap's `ended` records for the
hubnode to commit. Until then the item reads under way in the metarepo, and nothing waiting on it
moves.

## The family report

`python3 .jig/jig.py family`, run in the metarepo or any of its pararepos, prints the same
report from either: every file waiting in each repo's staging folder, with its age; every
`propose/` branch the metarepo hasn't merged, with its age, whether anything is written on it,
and the specs citing it; each open idea touching a term that labels work not done;
names that may be one thing under two; and what the metarepo holds that is one pararepo's (What
a metarepo holds, below). A file or a proposal older than a week is marked
stale. It writes nothing. `rig` prints one line pointing at it when there's something to see.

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
decision, a page or queued work about one product is the repo's that builds it.

In a metarepo, `python3 .jig/jig.py survey` and `jig family` list what breaks that shape, each
with its fix: a glossary term or feature under a product a pararepo builds (one carrying `Binds:`
is the metarepo's), a decision record or idea whose Touches reach that one product alone, a
staged file whose `target` is a pararepo, and a roadmap scope with text of its own whose items are
all one pararepo's. They refuse nothing: the owner decides, family by family, what moves, and
`jig move` moves it.
