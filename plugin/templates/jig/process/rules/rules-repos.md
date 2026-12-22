# Repo rules

What a repo is, and how it is tied to the repos it works with. The behavior lives in its own
rulesets, each pointing here for the terms: a mono family's contracts, pins and pointers in
`rules-metarepo.md` and `rules-pararepo.md`, a meso relationship's export in `rules-export.md`,
and what text may name another repo in `rules-workflow.md` (What a push may hold).

## Kind

A repo's **kind** is `kind` in `.jig/process/config.json`: `ortho` for an **orthorepo**, a repo
of its own; `meta` for a **metarepo**, a family's shared definitions, docs only; `para` for a
**pararepo**, code, firmware or hardware citing its metarepo as its trunk has it, pinning a release only for an artifact it consumes. Each kind's gates
are on only when trunk's config says it.

## Family

A repo is in at most one **family**. A family has one **name**, kept in the machine's registry
(`jig repos family <name> <repo>…`), never in a repo: names are the owner's and private. A family
has one **head**, and its **members**. A repo may hold more than one relationship in its family,
but it has one family name.

A family's **type** says what ties it:

| Type | Head | Members |
|---|---|---|
| `mono` | a metarepo | its pararepos |
| `meso` | a private repo | its publics, each written by the head's export |
| `poly` | an orthorepo | two or more orthorepos |

A meso family's repos may be any kind. A repo that is a mono or poly family's head or member and
also exports keeps its one family, and lists its publics in `publics`: a **meso relationship**,
connecting one private repo to one or more publics, written once.

## Visibility

Every repo has a **visibility**, `public` or `private`, in a family or not. Any repo may be
private except a public export, and any may be public. A repo that is private and lists a public
exports to it (`rules-export.md`); a private repo that lists none pushes as any repo does.

## The config keys

Every key in every repo's config, `null` where unused:

| Key | head | member | no family |
|---|---|---|---|
| `kind` | its kind | its kind | its kind |
| `type` | its family's | its family's | `null` |
| `head` | `null` | the head's `jig repos` name | `null` |
| `members` | its members' names | `null` | `null` |
| `visibility` | `public` or `private` | same | same |
| `publics` | a private repo's publics, only where it isn't a meso family's head | same | `null` |

`pin` and `contract_paths` are a pararepo's alone (`rules-metarepo.md`, Metarepo).

The commit hook refuses, from the config alone: a `kind` or a `type` jig doesn't know; `head`
and `members` both set, or a `type` with neither; `kind` not matching `type` (mono: head `meta`,
members `para`; poly: `ortho`; meso: any kind); `visibility` missing or neither value; a meso
family's member not `public`; `publics` on a repo not `private`, or in no family; a meso head
that isn't private, or that lists `publics` instead of its `members`. It also refuses the keys an
older jig wrote, meta, paras, pair and side, naming each one's new key: the move is by
hand, by the release notes' steps, and `jig update` converts nothing. Nor does it set `visibility`:
where it is unset, update lists the config under Repo files to review, for the owner to name.
While trunk's config holds side or pair, every other commit, every push, `jig release` and
`jig export` refuse, naming those steps: jig can't tell yet what may leave the repo.

`jig init --visibility public|private` writes every key. The visibility is the owner's
declaration: with no `--visibility`, `jig init` refuses and writes nothing. `jig init --meta` writes a mono family's head and
`jig init --para <metarepo>` a member. A poly family's links and a meso relationship are written
by hand; a public's config is the export's.

## The family record

One reader builds a family's record on each call and stores it nowhere: the name from the
registry, and each repo's keys from its trunk config, the others found through `jig repos`. A
registered repo whose trunk can't be read is named in it as unreached. Every question about other
repos filters that record: where a claim may move, what the privacy search lets through, where
the export writes, who `jig move`, `jig sync`, the inbox and pin bumps reach.

The hook reads one repo, so the record says where two disagree: `jig family` names a member the
head doesn't list, or one that names another head.

`jig family` prints, in any repo in a family, the line `Family <name>: <type>, head <head>,
members <names>`, with who wasn't reached; then each repo reached with its role, kind,
visibility and publics; each disagreement; for a repo that exports, its publics' status
(`rules-export.md`); and, in a mono family, the family report (`rules-metarepo.md`, The family
report). `jig status` and `jig rig` open with that line.
