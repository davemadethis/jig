---
id: 01MAK8DZY8VHCBH73YASNBZA5X
target: jig
kind: spec
change: new
destination: .jig/project/specs/family-declaration.md
source: the owner / 2026-12-23
after: family-machinery-goes.md
---
# family-declaration: a repo says whether it is docs-only and which repo heads its family, and nothing else about its family is declared

Source: the owner, 2026-12-23: "if family membership lives in the machine then it doesn't travel as well across machines. A new machine downloading each repo and running jig would know they're families if the repo declared it. Perhaps that should change." To the declaration put to him as one proposal: "Works for me."

Build after `family-machinery-goes`

## Intent

A repo's config says two things about its place among repos: whether it is docs-only, and which repo is its family's head. The head's config holds the family's name. No list of members exists anywhere, the family types `meso` and `poly` are gone, and `meta`, `para` and `ortho` are names jig reads off those facts.

## Givens

- `[seen]` Today a config carries `kind` (`ortho`, `meta`, `para`), `type` (`mono`, `meso`, `poly`), `head`, `members`, `visibility` and `publics` (`rules-repos.md`, The config keys), and the commit hook checks them against each other.
- `[seen]` A family's name is kept only in the machine's registry, "never in a repo" (`rules-repos.md`, Family).
- `[seen]` `jig.py` tests a repo's kind in about 93 places (`is_meta`, `is_para`, `kind_of` and literal comparisons); many are in code `family-machinery-goes.md` deletes, which is why this builds after it.
- `[seen]` `poly` only labels a family of standalone repos and checks its head and members are standalone. `meso` is the export written as a family, with `publics` as a second spelling of the same list.
- `[assumed]` Dropping `type` and its checks saves 150 to 250 lines. A guess until traced.

## Decisions

The owner, 2026-12-23, each quoted:

- "meso and poly go; keep visibility and one list of export targets"
- A family's shared docs live in their own docs-only repo, never inside a member that holds code. On hosting them in a member: "I dont want any of these three problems...", and "I like it being in it's own docs-only repo."
- One repo-level docs-only trait replaces the scattered tests of a repo's kind, and no rule attaches to a folder inside a repo: "Yes, 2A."
- A public repo may carry no declaration: "a public repo can simply not include it's config. if we're shipping a part, it should be independtly useful anyway"
- Each member names its head, the head holds the name, no member list is kept, a shipped public part is not a member, and the three names are read off the facts: "Works for me."
- The names stay in use: "I think we should still call shared doc repos a meta since we're used to it."
- Families stay: "We still need families", first for "defining top level db schemas".

Filled in by the trim session:

- The owner, 2026-12-24: "keys are docs_only, head, family and held". The keys are `docs_only` (true or absent), `head` (the head's name in the machine's list of repos; absent in a head and in a repo with no family) and `family` (the family's name, in the head only). `visibility` and `publics` stay as they are. `kind`, `type` and `members` are refused by the commit hook, naming each.
- `Interpreted:` A family with a docs-only repo has it as head. A family without one has one chosen member as head, which carries `family` and nothing else.
- `Interpreted:` A docs-only repo is a meta. A repo whose `head` is docs-only is a para. Any other repo is an ortho. jig prints these names where it prints a kind today and reads them from one function.
- `Interpreted:` A family is the repos on this machine whose `head` names the same repo, and that repo. With the head not on the machine, jig says so once in `jig rig` and `jig status`, and says what it cannot do: read the family's name, its roadmap or its schema.
- `Interpreted:` The machine's registry keeps each repo's name and path. `jig repos family` goes, and the registry's family names with it.
- `Interpreted:` `publics` is the one list of export targets, for any private repo. A public written by an export carries no `head`.
- The owner, 2026-12-24: "Every repo with a database keeps a schema, members must match their head". The schema name is already each repo's own config key, `data.schema`, and the commit hook already refuses a pararepo whose schema differs from its metarepo's on its trunk (D1). This spec keeps that check and changes only who it compares: a member with its head, whatever the head is.
- `Interpreted:` While trunk's config holds a removed key (`kind`, `type`, `members`, or an older jig's `meta`, `paras`, `pair` or `side`), jig refuses every commit but the one that removes them, and every push, release and export, naming the hand steps. It is the refused keys' own test: no old value is read.
- `Interpreted:` A repo whose head isn't on this machine reads as a para, since jig can't tell; the one line in `jig rig` and `jig status` says so.
- `Interpreted:` A public is outside the private repo's family, so an export whose text names the private repo is refused.
- `Interpreted:` A repo's own publics are written plainly in its text, though they are in no family: its config lists them, and anyone may read them.
- `Interpreted:` The commit hook refuses `head` beside `family` or `docs_only`: a head has no head, and a docs-only repo is its family's head.
- `Interpreted:` `jig update`'s check lists a config still holding `kind`, `type` or `members`. The hand steps: set `docs_only` in the docs repo, set `head` in each member, set `family` in the head, delete the three keys.

## Done when

- [ ] A commit to a config holding `kind`, `type` or `members` is refused, naming the key (smoke).
- [ ] With three throwaway repos, one `docs_only` with `family` set and two naming it as `head`, `jig repos` shows one family of three under that name, on a machine whose registry holds only names and paths (smoke).
- [ ] With only a member on the machine, `jig rig` says its head is not here and names it (smoke).
- [ ] `jig.py` has one function that answers docs-only and one that names a repo meta, para or ortho, and a plain search finds no other read of a `kind` key and no `meso` or `poly`.
- [ ] A docs-only repo refuses a commit that adds code; a repo with `head` set to a repo that holds code is an ortho and may hold code (smoke).
- [ ] `jig export` writes a private repo's release to each repo in `publics` as before (the `export` smoke section passes with configs in the new shape).
- [ ] A member whose config names a schema other than its head's is refused at commit, naming both; a repo with no database carries no schema key and is not asked for one (smoke).
- [ ] The privacy check writes a repo naming the same head plainly and any other repo as its token, as it does for a family today (the `privacy` smoke section passes with configs in the new shape).
- [ ] `rules-repos.md` states the three keys and the derived names, and is shorter than it is today.

## Out of scope

- Where the export list lives and how it selects files: the staged exports spec changes that, after this.
- Folder kinds under `docs/` in a docs-only repo (genres): unchanged here.
- The `held` key, which says a repo's text is held by others: `cites-list.md`'s. It says nothing about a family.
- Moving any repo's config: hand steps, checked by `jig update`.

## Touches

- `plugin/templates/jig/jig.py` (`metarepo`'s links and `kind_of`, `pairs`, the registry, `push privacy`'s test of what is in the family, `data`, `rig`, the commit hook, `update`)
- `plugin/templates/jig/process/rules/rules-repos.md`, `rules-export.md`, `rules-docs.md`, `rules-data.md` (D1's wording)
- `docs/data.md` (the `schema` row and the refusal it describes), and a new decision record replacing the one on table names and schema, whose text says a metarepo and its pararepos share one name
- `plugin/templates/jig/process/config.json` (the template), `plugin/skills/init/`, `plugin/skills/repos/`
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (`kinds`, `families`, `family`, `repos`, `export`, `data`)

## Alternatives considered

- Keep the family in the machine's registry: rejected by the owner, "it doesn't travel as well across machines". Reason is [seen].
- Have the head list its members: rejected because a member cloned alone could not know its head; the owner, "If it only has a para how does it know the head?" Reason is [seen].
- Host a family's shared docs in a folder of a member that holds code, with rules scoped to the folder: rejected by the owner for its three problems (pins muddled by the host's tags, one roadmap file shared with the member's own work, a trunk rule scoped to a folder). Reason is [seen].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
