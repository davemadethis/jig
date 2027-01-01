# Repo rules

What a repo is, and how it is tied to the repos it works with. What each tie does lives in its own
ruleset: what a docs-only repo holds and how one repo relies on another's text in `rules-docs.md`
(Cites), what one asks of another in `rules-staging.md`, what a private repo exports in
`rules-export.md`, and what text may name another repo in `rules-workflow.md` (What a push may hold).

## The config keys

What `.jig/process/config.json` says of the repo and its family. The first three keys are written
only where they hold:

| Key | Value | In |
|---|---|---|
| `docs_only` | `true` | a repo that holds docs and no code |
| `head` | the `jig repos` name of the repo that heads its family | every member |
| `family` | the family's name | the head |
| `visibility` | `public` or `private`: who may read the repo | every repo |

`jig init --visibility public|private` writes the last. The visibility is the owner's
declaration: with no `--visibility`, init refuses and writes nothing. The first three are written
by hand, each in a commit on that repo's trunk.

Every config also holds `name`, `flavor` (`jig`), `version` and `trunk`, which `jig init` writes.
`jig repos add` refuses a repo that lacks one; `jig repos`, `jig survey` and `jig update` name it with its hand step.

The commit hook refuses a value outside the table, a `visibility` that is missing, `head` beside `family`, naming this repo or
naming a repo with a head of its own (a head has no head), and `head` beside `docs_only`
(a docs-only repo is its family's head). It refuses `kind`, `type`, `members`, `meta`, `paras`,
`pair` and `side`, naming each one's hand step, and while trunk's config holds one, every other
commit, every push, `jig release` and `jig export` refuse too: jig can't tell what the repo may
hold or what may leave it. It refuses `publics` the same way, and one that lists a repo on trunk
stops every push, release and export. `jig update` lists those steps, and a missing `visibility`, and changes neither.

## Family

A **family** is a head and the repos whose configs name it. A repo is in at most one. Nothing
lists the members: jig reads the config in the checkout of each repo in `jig repos`, whichever flavor of
jig it runs, and this repo's own on its trunk, on each call, so
a machine that has the repos has the family, and a member not on this machine isn't known here.
A public belongs to no family, and needs no config.

What a repo is called follows from those keys, and is written nowhere:

- **metarepo** (`meta`): a docs-only repo. It holds what belongs to no single product of its family.
- **pararepo** (`para`): a repo whose head is a metarepo. It plans from the head's roadmap and
  cites its docs.
- **orthorepo** (`ortho`): any other repo, one whose head holds code included. It keeps its own roadmap.

Where the head isn't on this machine, a member is taken for a pararepo, so it is given no roadmap
of its own, and `jig status` and `jig rig`, below their links' count if any, open by naming the head
that is missing. Otherwise they open with `Family <name>: head <head>, members <names>`.
