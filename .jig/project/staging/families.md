---
id: 01MA26XHW1EV4B596QMWEA7BJN
target: jig
kind: spec
change: new
destination: .jig/project/specs/families.md
source: the owner, jig hubnode session, 2026-12-15 (and the links spec, folded in); amended by the owner, 2026-12-17
---

# families: one design for every type of family

The owner, 2026-12-15: "One design: families. `mono` family: a meta and its paras. `meso` family: a private and its publics. `poly` family: 2 or more orthos. ... each has a "family name": [the owner's family names]... their naming data, search methods, etc should be architected as one design to the extent possible. Let's do the light version now and stage the thorough version for later." And: "regardless of how a repo is related to it's family, it's still only in one family, and those family names belong in the jig config. the detail of how that family works: meso, mono, poly can stay in the repo's config. I'd rather the design mirror the structure of mono (meta/paras) more." And: "it may have many relationships in one family, but it only ever has one family name."

The owner, 2026-12-17: "so all that changes is how families are commonly organized and that they all get a family name with a single head and members. There are still three `kind`s of repos: meta, para, ortho, and now there are also three `type`s of families: mono, meso, poly?" And: "Agreed type should go into the spec as a fix for that collision. Pair's sides are definitely their own thing, not `kind` or `type`, and they're not necessarily `pairs` either since it can be one to many, I'd call them a third thing, `visibility` which is `public` or `private`, and a meso relationship connects them."

The light version is built in `privacy-tokens`: one family name per repo in the jig config's registry, and the privacy rule asking only whether two repos share it.

The thorough version, for this spec:
- Three words, each its own thing. A repo's `kind` is unchanged: `meta`, `para` or `ortho`. A family's `type` is `mono` (a meta and its paras), `meso` (a private and its publics) or `poly` (two or more orthos). It is called `type` so it never collides with a repo's `kind`. A repo's `visibility` is `public` or `private`, replacing a pair's `side`. The names meta and para stay.
- Every family has a family name, one head and members. mono: the head is the meta. meso: the head is the private repo, listing its publics. poly: the head is the repo the family is named for.
- One config shape for all three types, mirroring mono: the family's head lists its members, and each member names its head. That shape replaces `meta`/`paras` and `pair`/`side`, read by one reader, with type-specific behavior (mono's contracts, pins and pointers; meso's export) only where a type needs it.
- A meso relationship connects one private repo to one or more publics, where `pair` named exactly one. Each end carries its `visibility`.
- A repo may hold more than one role in its one family.
- Family names as first-class terms, and family-wide views in `jig rig` and `jig status`.

Folded in from the `links` spec, the parts that don't conflict with the above. The owner, 2026-12-15: "fold non-conflicting beneficial parts of links into families, families supercedes on conflicts". From `links`' own sources, the owner, 2026-12-14: "where will the record go? if records are duplicated in each repo one can go stale", and "we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions".
- One function reads every family link: the family name from the registry, and the type, head, members and visibility from the configs. It builds the record on each call and never stores it.
- Every question about other repos is a filter on that record: where a buffer claim may move, what the privacy search lets through, where the export writes. No second lookup of the family remains, and a function left as a one-line filter is removed.
- A registered repo whose trunk can't be read is named in the report, as unreached repos are today.
- The handoff note gives `jig.py`'s line count and the count of direct config reads of the family keys, at the job's start and at its handoff.
- A changed config shape ships a check and a hand step, never a conversion in `jig update` (the owner's rule: migrations are by hand); the commit hook refuses the old shape (`meta`, `paras`, `pair`, `side`) and names the step.
- Every smoke section touching families, pararepos, buffer claims, sync, move-in, pin bumps, the inbox, items or pairs passes.

Superseded from `links`: `paras` leaving the metarepo's config (the head lists its members), the rejection of a family field in the registry (the family name lives there), and `related` as a relation (removed).

Beside it, each its own spec: `meta-para-shape` says what a mono family's head holds and `lighter-pinning` when a para pins its meta. This doc changes only how a family's repos are linked, so both apply unchanged to a mono family once it lands. The coordinator (`coordinator`) builds after it.

## Decisions
- Interpreted: the config keys. Every member carries `type`, and `head` (null on the head). The head carries `members` (null on a member). A repo in no family carries `null` in each. This writes "the detail of how that family works ... in the repo's config" (2026-12-15) once per repo, as `kind`'s keys are today.
- Interpreted: `visibility` is `null` on a repo in no meso relationship, where `side` was `none`. Setting `private` on a lone repo would turn on the private half's push refusal, which today needs a pair.
- Where a meso relationship is written when the private repo isn't its family's head: in a meso family the head's `members` are its publics; a private repo inside a mono or poly family lists its publics in `publics`, set only there, so each link is written once. The owner, 2026-12-17, choosing this option: "a."
- Answered: what one private exports to several publics. (1, recommended) `export.json` holds one classification per public, keyed by its name. (2) One classification exported to every public alike. Recommended because one-to-many only means something when the publics differ. The owner, 2026-12-17, taking each recommended option (1): "Take all four".
- The names that say "pair": one ruleset, `rules-repos.md`, defines a repo's `kind`, its family's `type` and its `visibility`, with a family's name, head, members and their config keys; `kind`'s definition moves there from `rules-metarepo.md`. Behavior stays in its files, each pointing at `rules-repos.md` for the terms: `rules-metarepo.md` and `rules-pararepo.md` keep mono's contracts, pins and pointers, and `rules-pairs.md` becomes `rules-export.md`, meso's export alone, its text saying meso relationship and private and public repo. `jig pair export` and `jig pair check` become `jig export` and `jig export --check`, and the pair status folds into `jig family`. The owner, 2026-12-17: "I'd sooner have rules-repos that defines type, kind, and visibility all in one". Interpreted: the behavior files, `rules-export.md` and the `jig export` names are the hubnode's, which the owner approved as proposed: "Make the edit".
