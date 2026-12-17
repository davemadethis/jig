---
id: 01MA26XHW1EV4B596QMWEA7BJN
target: jig
kind: spec
change: new
destination: .jig/project/specs/families.md
source: the owner, jig hubnode session, 2026-12-15 (and the links spec, folded in)
---

# families: one design for every kind of family

The owner, 2026-12-15: "One design: families. `mono` family: a meta and its paras. `meso` family: a private and its publics. `poly` family: 2 or more orthos. ... each has a "family name": [the owner's family names]... their naming data, search methods, etc should be architected as one design to the extent possible. Let's do the light version now and stage the thorough version for later." And: "regardless of how a repo is related to it's family, it's still only in one family, and those family names belong in the jig config. the detail of how that family works: meso, mono, poly can stay in the repo's config. I'd rather the design mirror the structure of mono (meta/paras) more." And: "it may have many relationships in one family, but it only ever has one family name."

The light version is built in `privacy-tokens`: one family name per repo in the jig config's registry, and the privacy rule asking only whether two repos share it.

The thorough version, for this spec:
- One config shape for all three kinds, mirroring mono: the family's head lists its members, and each member names its head. mono: the head is the meta. meso: the head is the private repo, listing its publics. poly: the head is the repo the family is named for.
- That shape replaces `meta`/`paras` and `pair`, read by one reader, with kind-specific behavior (mono's contracts, pins and pointers; meso's export) only where a kind needs it.
- A repo may hold more than one role in its one family.
- Family names as first-class terms, and family-wide views in `jig rig` and `jig status`.

Folded in from the `links` spec, the parts that don't conflict with the above. The owner, 2026-12-15: "fold non-conflicting beneficial parts of links into families, families supercedes on conflicts". From `links`' own sources, the owner, 2026-12-14: "where will the record go? if records are duplicated in each repo one can go stale", and "we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions".
- One function reads every family link: the family name from the registry and the roles from the configs. It builds the record on each call and never stores it.
- Every question about other repos is a filter on that record: where a buffer claim may move, what the privacy search lets through, where the export writes. No second lookup of the family remains, and a function left as a one-line filter is removed.
- A registered repo whose trunk can't be read is named in the report, as unreached repos are today.
- The handoff note gives `jig.py`'s line count and the count of direct config reads of the family keys, at the job's start and at its handoff.
- A changed config shape ships a check and a hand step, never a conversion in `jig update` (the owner's rule: migrations are by hand); the commit hook refuses the old shape and names the step.
- Every smoke section touching families, pararepos, buffer claims, sync, move-in, pin bumps, the inbox, items or pairs passes.

Superseded from `links`: `paras` leaving the metarepo's config (the head lists its members), the rejection of a family field in the registry (the family name lives there), and `related` as a relation (removed).
