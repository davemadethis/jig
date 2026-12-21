# Metarepo rules

These are a metarepo's rules. Its pararepos keep theirs in `.jig/process/rules/rules-pararepo.md`.

## Metarepo

A set of repos can share one **metarepo**: docs only — definitions, decisions, conventions, the
rules the pararepos share with no artifact (What the metarepo holds). Each **pararepo** (code, firmware,
hardware) cites it at a released tag. The metarepo points; nothing copies it. Three rules do the work:

1. A pararepo writes the metarepo only by branch, via `jig propose` (the pararepo's `rules-pararepo.md`, rule 1).
2. The metarepo holds no code and no copied pararepo content (What the metarepo holds).
3. Only `jig release` tags, so a pin never names something that failed validation.

**What the metarepo holds.** The metarepo holds only what belongs to no single product:
- the split itself: which repo builds which product (the glossary's products, each with its `Repo:` and `Kind:`);
- rules binding several products with no artifact: the family's principles, in `.jig/product/promises.md` (A family's promises, below);
- the one roadmap and its cross-product waits;
- which versions work together;
- products with no repo (`Repo: none`);
- the record of settlements: the decisions between products.

It never holds a contract with an artifact; a decision, term, promise or product description about one
product; a scope restating a pararepo's work (text of its own beyond the order of the items it
holds); a queue of another repo's work (a staged item whose `target` is a pararepo); or a parked
feature of an existing product. A contract with an artifact is led by the repo holding its files
and tests, and the others cite it. A term lives where its code is: one whose code is a pararepo's
is that pararepo's glossary's, not the metarepo's. Any other claim lives with its one owner, and
the metarepo points to it (`<repo>/<path> § <section>`) instead of restating it. Each claim has one
home and is stated only there; everywhere else is a pointer. Inside the metarepo, a decision record and
the pages that cite it as their source are one home.
`jig survey` in a metarepo and `jig family` list what breaks the shape, each with its fix (`jig move`
to the pararepo, or its home named), and refuse nothing: the owner rules per family what moves.
They list a glossary term or feature, not carrying `Binds:`, under a product whose `Repo:` is a
pararepo; a record or idea whose Touches reach one pararepo's product alone (a term carrying
`Binds:` is the metarepo's); a staged item whose `target` is a pararepo; and a scope with text
of its own whose items are all one pararepo's.
A pointer's form, and how a pararepo checks it, are in `rules-pararepo.md` (Citing the metarepo).

**Its roadmap holds every repo's ids.** Work lives in the repo that builds it: a pararepo's staged
files, specs and notes stay there, and the metarepo's roadmap holds their ids, the products' items
born in the metarepo keeping their own (the prefix is where an item was born, never an address).
Each pararepo item's end reaches the hubnode as a message, `jig inbox` lists it, and `jig roadmap
record` writes it into the roadmap for the hubnode to commit (`rules-roadmap.md`, Ends).

A claim found to have one owner moves to it, down to a pararepo as well as up or sideways: `jig move` does both ends, one step per `--apply`, as `rules-pararepo.md` (Moving a claim) says.

The metarepo's decisions are its records in `.jig/product/decisions/` (`rules-decisions.md`,
Decision records), cited by path, `<meta>/.jig/product/decisions/0012-<slug>.md`.

A question that binds the pararepos is an idea in the metarepo's `.jig/product/ideas/` when it is
asked, cited as `<meta>/.jig/product/ideas/03-<slug>.md` before it is answered; it moves to
`proposed`, then is decided (deleted in the commit adding the record whose Replaces names it) or
dropped. Records and ideas are entry files always, and each is recorded by itself: M3 asks no
change line for one. A reversed decision is a new record that replaces the old, which is
deleted in the same commit, git keeping it.

A metarepo and its pararepos are a mono family: the metarepo its head, listing its pararepos as
`members`, each pararepo naming it as its `head` (`rules-repos.md`, for kind, type, visibility and
the config keys). A pararepo's config also holds what only a pararepo sets:

| Key | `ortho` | `meta` | `para` |
|---|---|---|---|
| `pin` | `null` | `null` | the metarepo release it builds on |
| `contract_paths` | `null` | `null` | its contract paths |

The commit hook refuses a config whose `kind` is missing or unknown, or that sets a key its kind
takes `null`. `jig init` writes `kind: ortho`; `jig init --meta` and `jig init --para <metarepo>`
write their kind and keys; every other command reads them and does what that kind of repo needs. Each also writes AGENTS.md's generated block, between
`<!-- jig:meta — ` and `<!-- jig:meta end -->`, so the rules every task meets are always loaded
in jig's words: `jig init --para` the pararepo's header, `jig init --meta` the metarepo's block
(M1, M4, M6, M3, and that only `jig release` tags). A block's lines are jig's, never read as
the repo's procedure. `jig update` lists a metarepo's block when it is missing or older than
this jig's; once trunk's config says `meta` it is rewritten in a job, by `jig init --meta` in the
job's worktree (M4).

**A metarepo's docs tree.** A metarepo's pages are under `docs/`, each in a genre folder:
`docs/<genre>/<name>.md`, or `docs/<genre>/<name>/<name>.md` once it holds more than itself,
with its subsystems below it. A genre is a folder directly under `docs/`, a category of the
ecosystem the metarepo defines (products, features, concepts), so the opposite of a
code repo holds: genre folders are required here, where a code repo's tree names one product's
parts. A genre has no page of its own and adds no depth; its term is an `### <genre>` heading under
`# Basic terms` in `docs/glossary.md`, the one file directly in `docs/`. The optional `genres` in
`.jig/product/systems.json`, beside `deep_subsystems`, lists them (`jig init --meta --genres a,b,c`,
or `--genres product-ecosystem` for those three); without it, any folder under `docs/` is one. jig
reads it only in a metarepo, and the hook refuses it in another kind's map. `jig survey` names a page directly in `docs/`, one in a folder `genres` doesn't declare,
and every other Markdown file outside `docs/` that isn't a root document or a decision register
(a file named `DECISIONS.md`, or holding decision rows), with `docs/<its top folder>/<name>.md`
as where it goes; `/jig:redocument` moves them.
There, a claim's source is a decision record or the pararepo file a pointer names; an invariant's
holder may be a decision record in force, named in its `promises.md` entry (`Held by: record 0012`),
which `jig survey` reads as held while the record is in force; an open question is an idea in its repo's `.jig/product/ideas/`. A dated state
section is checked against the pararepo's trunk and folded into the body or dropped.

A metarepo's entry files are what pararepos cite: what a release counts, what M3 asks a changelog
line for, and what a pararepo caches. They are jig's fixed set, never a setting: the records, the
ideas, and every page under `docs/`, the glossary (`rules-docs.md`, Documentation) included.
Nothing else counts, `.jig/` and the README among them: the README is for outsiders, so its prose
changes without a changelog line. A release's term report reads the glossary's terms, its
headings at the three levels, and names each term added, removed or reworded; across a release
that moved a README's glossary to `docs/glossary.md` (`jig update --glossary`, in a metarepo a
job's, M4), it names each term as moved, and a pararepo's `<meta>/README.md § <term>` is named at
its pin bump with the term's new home, `<meta>/docs/glossary.md § <term>`.

| Gate | Refuses |
|---|---|
| M1 | a source file outside `.jig/` in the metarepo |
| M2 | in every repo, a decision record deleted with no later record replacing it and no move, or edited anywhere but its status line; a record or idea added or changed without its template's fields and sections, or with Touches naming what is no docs page there, a `§` that is no term of that glossary, or a `none` not written `none — <reason>`; a superseded status naming no later record whose Replaces names it back, a Replaces naming a record the folder never held; an unnumbered record on trunk; the README by hand (`rules-decisions.md`, Decision records) |
| M3 | an entry file changed without a line in `CHANGELOG.md` or a decision record, judged on the branch since it left trunk: a line an earlier commit on the branch added covers this one, and a commit that drops the branch's only line is refused; and any change to a released section of `CHANGELOG.md` but ` [YANKED]` |
| M4 | a commit on trunk that isn't a merge (jig's own files under `.jig/` excepted, but not the records and ideas: a decision is reviewed work); a detached HEAD at trunk, or behind it, is trunk |
| M5 | a merge into trunk of a commit `jig reviewed` never recorded. A commit counts as reviewed when a recorded one is its first-parent ancestor and nothing of the job's changed since: handoff notes and the deferred files they write in `.jig/process/deferred/` (committed after the review by design) and syncs of trunk that `jig sync` would make don't count. A draft job's merge counts as reviewed by its read, which `jig merge` requires at the branch's tip. A job's sync of trunk and the gate's scratch merge aren't merges into trunk; a merge on a detached HEAD at trunk, or behind it, is |
| M6 | a subject that doesn't start with the ids it touches (`D-0022: …`, `idea-03: …`, `GLOSSARY: …`; on a branch, `D-?store-ro: …`) |

A fast-forward runs no hook, so a metarepo's release and its pre-push re-check every
first-parent commit since the last release, and refuse any tag `jig release` didn't make: one
whose `CHANGELOG.md` has no heading for it (or, for a tag made before the records, whose
single log `.jig/product/decisions.md` had none).
Pre-push judges the commit pushed to the remote's trunk, which may not be the local trunk's;
a chained `pre-push.local` hook gets the same pushed refs.
In a metarepo the release needs no `release.sh` steps; its level is chosen as Versioning (`rules-release.md`) says.

**A pin-bump request.** After its tag, a metarepo's `jig release` stages a request in each pararepo
its config's `members` lists, found through `jig repos`, whose trunk config names it as `head`, when
the release broke something that pararepo cites: a citation that resolved at the previous tag and
dangles at the new one, or a decision id the release removed or superseded, cited as
`<metarepo>/<path> § <id>`. Every repo's decision ids are `D-####`, so a bare id is the pararepo's own.
A rewording, an idea accepted or a glossary term reworded doesn't select it: its own `jig sync`
reports those. The request is `.jig/project/staging/pin-bump-<metarepo>.md`, `kind: pin-bump`, `destination:
.jig/process/config.json`, with `from`, `pin` and `release` in its header and, from the pin to the new tag,
the `**Breaking:**` lines, the citations to rewrite with each new home jig can name, and the removed
or superseded ids with the files that cite them. What the metarepo moved down is listed as moved,
with its new home: `D-0040 (moved: .jig/product/decisions/0016-<slug>.md, this repo)` in the repo that received
it, and a page or heading cited ends `: now <home>`, never reading as removed or missing; the
release's line counts them as `n moved`. A later release rewrites it in place, covering the whole
gap from the pin, while it is open (its release above the pin) and something in that gap breaks what
the pararepo cites; when nothing does, the release leaves it as it stands and prints a skip line.
Once the pin holds it, it is answered, and a later release rewrites it only when that release breaks
something. A file of that name that isn't this metarepo's request is left alone and named.
The release prints a line per pararepo: staged, with counts, or skipped and why (not in `jig repos`,
on an older jig layout, not citing it, already pinning the release, or citing nothing it broke).
A request that can't be written doesn't undo the tag. jig commits nothing in a pararepo: the pin is
its buffer: a job there rewrites the uses the request lists and moves the pin, the one config key
a pararepo's branch may change (R5).

**The family report.** `jig family`, in a metarepo or any of its pararepos, prints the same
report from either, read through the metarepo's checkout and each pararepo `jig repos`
reaches; one it can't reach is named and skipped. It writes nothing and exits 0. Five
sections, each `nothing` when empty: **Staged**, every file in each member's `.jig/project/staging/`
with its repo, `target`, `kind` and age in days (its file's modification time: staging is never
committed), `stale` past 7 days; **Proposals**, every `propose/` branch in the metarepo not
merged into its trunk, or with nothing written on it, with its age (its opening commit's date;
for an older branch, its first commit past trunk), `empty`, `stale` past 7 days, and the
pararepo specs citing it (`meta: <meta> proposal <branch>`) or `cited by no spec`; **Entries
touching labelled work**, each idea in the metarepo's `.jig/product/ideas/` and each record not yet released
whose Touches names `docs/glossary.md § <term>` for a term labelling a scope or item not done
(`rules-roadmap.md`, Roadmap, Labels), with those scopes and their owning repos: a pending ruling each should read
before its next pin; **Two names**, two glossary terms equal once folded as labels are, and two
scope or item ids under different products (the metarepo's own sections count as one) equal
once folded, or one the other with whole hyphen-words added at its start or end; **One pararepo's,
in the metarepo**, what breaks the shape (What the metarepo holds), each with its fix. Listed for the
owner, never refused. `jig rig` points at it (`rules-workflow.md`, Workflow).

Two rules for the metarepo's own pages:

- **Newer wins.** A later decision, or a pararepo page a decision makes the authority, overrides
  older page text it contradicts, whether or not that text is marked Accepted. The update changes
  the claim where it lives (What the metarepo holds); when the home is a pararepo, it already
  says it, and the metarepo points. Any restatement elsewhere becomes a pointer to the home. Only
  when the claim lives in the metarepo does the update give the new text, on the decision and the
  pages that cite it as their source; it keeps an old "Accepted (who, date)" only on what it
  still covers. A decision changes only when the stale claim is one: a new record replaces it,
  and the old one is deleted (`rules-decisions.md`, Decision records). A
  pararepo citing the old record hears of it at its next pin bump, with the successor named. A page update needs no new sign-off: the decision behind it is
  already the owner's.
- **Every copy.** A metarepo spec that changes a claim lists every place that states it, found
  by meaning, not only by its words, and its done-when covers each one: the claim's home is
  updated (a decision and the pages citing it as their source; when the home is a pararepo, it
  already says it, and the metarepo points), and every other place becomes a pointer to it.
  The list starts from `jig reading-list --claims <id or term>…`: every tracked line naming
  the decision record (a superseded one hops to its successor) or the glossary term, its peer
  records by Touches, each marked `home`, `pointer` (a `§` reference or a link to the home)
  or `copy`. It finds names only; a copy in other words is the spec writer's to find.

**A family's promises.** A metarepo's `.jig/product/promises.md` holds the family's principles,
and each pararepo's lists only its own (`rules-docs.md`, Homes). A genre folder of principles is
no genre: `jig survey` lists its pages for `/jig:update` to move into `promises.md`.
