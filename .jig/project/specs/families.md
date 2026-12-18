---
id: 01MA26XHW1EV4B596QMWEA7BJN
kind: spec
target: this
change: new
destination: .jig/project/specs/families.md
source: the owner, 2026-12-15, with the hubnode (and the links spec, folded in); amended by the owner, 2026-12-17
---
# families: one design for every type of family

Source: the owner, 2026-12-15, with the hubnode, and the `links` spec folded in; amended by the owner, 2026-12-17.

The owner, 2026-12-15: "One design: families. `mono` family: a meta and its paras. `meso` family: a private and its publics. `poly` family: 2 or more orthos. ... each has a "family name": [the owner's family names]... their naming data, search methods, etc should be architected as one design to the extent possible. Let's do the light version now and stage the thorough version for later." And: "regardless of how a repo is related to it's family, it's still only in one family, and those family names belong in the jig config. the detail of how that family works: meso, mono, poly can stay in the repo's config. I'd rather the design mirror the structure of mono (meta/paras) more." And: "it may have many relationships in one family, but it only ever has one family name."

The owner, 2026-12-17: "so all that changes is how families are commonly organized and that they all get a family name with a single head and members. There are still three `kind`s of repos: meta, para, ortho, and now there are also three `type`s of families: mono, meso, poly?" And: "Agreed type should go into the spec as a fix for that collision. Pair's sides are definitely their own thing, not `kind` or `type`, and they're not necessarily `pairs` either since it can be one to many, I'd call them a third thing, `visibility` which is `public` or `private`, and a meso relationship connects them."

Folded in from `links`, the parts that don't conflict. The owner, 2026-12-15: "fold non-conflicting beneficial parts of links into families, families supercedes on conflicts". From `links`' own sources, the owner, 2026-12-14: "where will the record go? if records are duplicated in each repo one can go stale", and "we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions".

The light version is built (`privacy-tokens`): one family name per repo in the registry `jig repos` keeps, and the privacy rule asking only whether two repos share it. This spec is the thorough version.

## Intent
Every family, of any type, is written one way: a family name in the registry, and in each repo's config the family's `type`, its one head, its members, and the repo's `visibility`, read by one function that every question about other repos filters. `meta`/`paras` and `pair`/`side` are gone, a private repo exports to one or more publics, and `jig family`, `jig rig` and `jig status` show the whole family.

## Done when
- [ ] `plugin/templates/jig/process/rules/rules-repos.md` (new) defines, once: a repo's `kind` (`meta`, `para`, `ortho`, moved here from `rules-metarepo.md`), a family's `type` (`mono`: a meta and its paras; `meso`: a private repo and its publics; `poly`: two or more orthos), a repo's `visibility` (`public`, `private`), a family's name, head and members, and the config keys table below. `rules-metarepo.md` and `rules-pararepo.md` keep mono's contracts, pins and pointers and point to it for the terms; `rules-pairs.md` becomes `rules-export.md`, meso's export alone. `grep -rnE "public half|private half|jig pair|\`side\`|\`pair\`" plugin docs tests` prints nothing.
- [ ] The config keys, every key in every repo, `null` where unused:

  | Key | head | member | no family |
  |---|---|---|---|
  | `type` | its family's | its family's | `null` |
  | `head` | `null` | the head's `jig repos` name | `null` |
  | `members` | its members' names | `null` | `null` |
  | `visibility` | `public` or `private` | same | `public` or `private` |
  | `publics` | a private repo's publics, only where it isn't a meso family's head | same | `null` |

  `pin` and `contract_paths` stay mono's, unchanged. The commit hook refuses, from the config alone: a `type` outside the three; `head` and `members` both set or a family member with neither; `kind` not matching `type` (mono: head `meta`, members `para`; poly: `ortho`; meso: any kind); `visibility` missing or neither value; a meso family's member (a public export) not `public`; `publics` on a repo not `private`; a meso head whose `members` aren't its publics (smoke `families`, each refused and a clean one let through).
- [ ] The hook refuses the old keys `meta`, `paras`, `pair` and `side`, naming each one's new key and saying the move is by hand, by the release notes' steps. `jig update` converts nothing. The handoff note carries those steps for the release notes (smoke: an old-shape config is refused).
- [ ] One function reads every family link: the family name from the registry, and `type`, head, members, `visibility` and `publics` from each member's trunk config through `jig repos`. It builds the record on each call and stores it nowhere. A registered repo whose trunk can't be read is named in it as unreached, as today. `meta_of`, `para_of`, `side_of`, `side_problems`, `families`, `same_family`, `paras_at` and the `Family` class read through it, and any left as a one-line filter is removed.
- [ ] Every question about other repos is a filter on that record: where a buffer claim may move, what the privacy search lets through, where the export writes, who `jig move`, `jig sync`, the inbox and pin bumps reach. No second lookup of the family remains: outside the reader, `grep -nE "get\(\"(type|head|members|visibility|publics)\"|\[\"(type|head|members|visibility|publics)\"\]" plugin/templates/jig/jig.py` prints nothing.
- [ ] The handoff note gives `jig.py`'s line count and the count of direct config reads of the family keys (`meta`, `paras`, `pair`, `side` at the start; the new keys at handoff), at the job's start and at its handoff.
- [ ] A meso relationship connects one private repo to one or more publics. `export.json` holds one classification per public, keyed by its name. `jig export [<public>] [<tag>]` writes one public (the only one when there is one), and `jig export --check` compares each. The private repo's push refusal is on when its `visibility` is `private` and it lists a public (smoke `export`, renamed from `pairs`: two publics, each with its own classification).
- [ ] A repo holding more than one role in its one family works: a para of a mono family that is `private` with `publics` passes the hook, follows its metarepo and exports (smoke).
- [ ] `jig family` prints, in any repo in a family: the family name, its `type`, its head, and each member with its `kind` and `visibility`, its publics, and the unreached; what the pair status showed folds in here, and `jig pair` is gone. `jig status` and `jig rig` open with that family line (smoke `family`, `rig`).
- [ ] `jig init --meta` and `jig init --para <metarepo>` write the new keys. Each config template has every key, `null`.
- [ ] `docs/metarepos.md`, `docs/hooks.md`, `docs/commands.md`, `docs/glossary.md`, `docs/workflows.md` and the skills that say pair, half or side (`publisher`, `hubnode`) use the new words, and `scripts/session-start.sh` reads `visibility`. `marketing/FEATURES.md` (the trunk checkout's) has a row for families, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and every smoke section touching families, pararepos, buffer claims, sync, move-in, pin bumps, the inbox, items or pairs passes while building: `families`, `export`, `metarepo`, `pararepo`, `pararepo_commands`, `sync_buffer`, `buffer_answered`, `pointers`, `family`, `family_report`, `moves`, `move`, `movein`, `inbox`, `pin_bump`, `repos`, `rig`, `privacy`, `items` and `family_items`.

## Out of scope
- What a mono family's head holds: `meta-para-shape`, which writes into `rules-metarepo.md` and `jig family` after this spec. Both apply unchanged to a mono family once this lands.
- When a para pins its meta: `lighter-pinning`, which keeps `pin` a mono key and changes its rules.
- The coordinator, which finds its family and its type through this spec's reader and `jig family`: `coordinator`, which builds after this and `grant`.
- Moving any existing family's configs to the new shape: the owner's, by hand, per family, by the release notes' steps.

## Touches
- `plugin/templates/jig/jig.py`: the one family reader; `kind_of`, `meta_of`, `para_of`, `load_meta`, `side_of`, `side_problems`, `families`, `same_family`, `paras_at`, `family_loc`, `Family`; the commit hook's config checks; `cmd_family`, `cmd_status`, `cmd_rig`, `cmd_pair` (becomes `cmd_export`), `cmd_init`, `cmd_move`, `cmd_sync`, the buffer, inbox, pin-bump and privacy readers; the argument parser.
- A changed record, the config's family keys: written by `jig init --meta`/`--para` and by hand; read by the reader above, the commit hook, `jig family`, `jig status`, `jig rig`, `jig export`, `jig move`, `jig sync`, `jig privacy`, each with a Done when line above.
- `plugin/templates/jig/process/rules/rules-repos.md` (new), `rules-metarepo.md`, `rules-pararepo.md`, `rules-pairs.md` → `rules-export.md`, `rules-release.md`, `rules-workflow.md` (each sentence naming pair or side); the config template; `export.json`'s template.
- `plugin/skills/publisher/SKILL.md`, `plugin/skills/hubnode/SKILL.md`, `plugin/scripts/session-start.sh`.
- `tests/smoke.sh` (`families` new, `pairs` → `export`, the sections above), `docs/metarepos.md`, `docs/hooks.md`, `docs/commands.md`, `docs/glossary.md`, `docs/workflows.md`, `marketing/FEATURES.md`.
- Systems: metarepos (its page and tests), hooks (the `pairs` tests), commands, workflows (`rig`).
- Process homes (`rules-docs.md`, Homes): the terms and the shape are rules, in `rules-repos.md`, enforced by `jig.py` and the hook; nothing goes in `.jig/process/process.md`.
- Shared with the other quality-of-life specs: `rules-metarepo.md`, `rules-pararepo.md`, `jig.py`'s `cmd_family`, `cmd_sync` and `cmd_init` and `tests/smoke.sh` (`family`, `metarepo`, `pararepo`) with `meta-para-shape` and `lighter-pinning`; `docs/metarepos.md` and `marketing/FEATURES.md` with all three after it; `plugin/skills/hubnode/SKILL.md` with `grant` and `coordinator`.
- Reading-list scopes: `docs/metarepos.md` (adopt: the family shape goes into its body), `docs/hooks.md` (adopt: the export section), the rest leave.

## Alternatives considered
- `links`' `paras` leaving the metarepo's config: superseded, the head lists its members. [seen: the owner's "mirror the structure of mono"]
- `links`' rejection of a family field in the registry: superseded, the family name lives there. [seen: "those family names belong in the jig config"]
- `related` as a relation: removed. [seen: the staged doc]
- Calling a family's type `kind`: rejected, it collides with a repo's `kind`. [seen: the owner, 2026-12-17]
- Keeping `pair` and `side`: rejected, a meso relationship can be one to many. [seen: the owner, 2026-12-17]
- Converting old configs in `jig update`: rejected, migrations are by hand. [seen: the owner's rule]
- Checking at commit that the head and each member agree across repos: rejected for the commit hook, which reads one repo; `jig family` names a disagreement instead. [assumed: reading other trunks at every commit is slow and fails offline]

## Decisions
- Interpreted: the config keys. Every member carries `type`, and `head` (null on the head). The head carries `members` (null on a member). A repo in no family carries `null` in each. This writes "the detail of how that family works ... in the repo's config" (2026-12-15) once per repo, as `kind`'s keys are today.
- Every repo carries `visibility`, in a family or not: any repo may be `private` except a public export, and any may be `public`. The owner, 2026-12-18: "a lone repo can definitely be private, where'd that idea come from? any repo can be private except a public export (any can be public also)". The push refusal stays on only where a `private` repo lists a public, so a lone private repo pushes as today.
- Interpreted: the hand step from `side` sets `visibility` on every repo; `side: none` gives no default, so the owner names each one.
- Where a meso relationship is written when the private repo isn't its family's head: in a meso family the head's `members` are its publics; a private repo inside a mono or poly family lists its publics in `publics`, set only there, so each link is written once. The owner, 2026-12-17, choosing this option: "a."
- Answered: what one private exports to several publics. (1, recommended) `export.json` holds one classification per public, keyed by its name. (2) One classification exported to every public alike. Recommended because one-to-many only means something when the publics differ. The owner, 2026-12-17, taking each recommended option (1): "Take all four".
- The names that say "pair": one ruleset, `rules-repos.md`, defines a repo's `kind`, its family's `type` and its `visibility`, with a family's name, head, members and their config keys; `kind`'s definition moves there from `rules-metarepo.md`. Behavior stays in its files, each pointing at `rules-repos.md` for the terms: `rules-metarepo.md` and `rules-pararepo.md` keep mono's contracts, pins and pointers, and `rules-pairs.md` becomes `rules-export.md`, meso's export alone, its text saying meso relationship and private and public repo. `jig pair export` and `jig pair check` become `jig export` and `jig export --check`, and the pair status folds into `jig family`. The owner, 2026-12-17: "I'd sooner have rules-repos that defines type, kind, and visibility all in one". Interpreted: the behavior files, `rules-export.md` and the `jig export` names are the hubnode's, which the owner approved as proposed: "Make the edit".
- A meso family's repos may be any `kind`. Asked whether they are `ortho`, the owner, 2026-12-18: "could be any". A meta or para with publics stays a mono family's member or head holding a meso relationship, written with `publics`, so each repo has one family.
- Answered: "family names as first-class terms" means a family name is a thing jig prints and takes by name (`jig family`, `jig status`, `jig rig`, `jig repos family`), from the registry alone. It gets no glossary entry: family names are the owner's and private, and the registry is per machine. The owner, 2026-12-18, took this reading: "your recommendation".
- Interpreted: the family-wide view in `jig rig` and `jig status` is the line `jig family` opens with (name, type, head, members, unreached). Neither command reads more of the other repos than that.
- Interpreted: `jig export` takes the public's name only when there are several; the classification for a public not in `export.json` is refused, never defaulted.
- Interpreted: a poly family's links and a meso relationship are written into the configs by hand, as `pair` and `side` are today. Only `jig init --meta` and `--para` write family keys.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
