---
id: 01MAXYSB5B6S9HM8XBX0QX8F0J
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-docs-only-and-designer-folder.md
source: the 0.24.0 retro, 2026-12-28
---

# Three small wrong answers

Source: the reviews of the 0.24.0 jobs (bug-one-judge, family-declaration, interoperability-contract-doc, setup-config-access). The owner, 2026-12-28: "settle the 0.24.0 findings as listed". The owner, 2026-12-28: "write the five retro fixes' specs now and build them after jig-modules".
Rests on: none

Build after `jig-modules`

## Intent
A docs-only repo whose version tags were made by hand can still push. A docs-only head that sets a schema for its members is not read as holding a database. `jig designer` never makes a folder where a mount is missing.

## Givens
Each was reproduced in a throwaway repo at ac2d73eb.
- [seen] A docs-only repo with a direct page commit, pushed long ago under a hand-made `v0.1.0`: after a proper merge, `git push origin main` and `jig release --feature` both refuse with M4, naming the old commit. `meta_problems` judges from the last release `jig release` made, and here there is none, so it judges all of history. Nothing the owner can do clears it.
- [seen] A docs-only head whose config sets only `data.schema`: `jig survey` asks for `jig schema check`, `jig update` offers `rules-data.md`, and `hazard_gates` holds a rise in exposure on D24. `docs/data.md` says "A repo with no database gets none of it". Three places read `data` by hand: `data_repo`, `schema_check_missing` in the survey, and `hazard_gates`.
- [seen] `JIG_PATHS` pairing the designer's own folder with a mount that isn't there: `jig designer` makes `record/`, `drafts/`, `staged/` and `handoff.md` at the mount's place and exits 0, because `cmd_designer` looks only for the folder's parent. With the parent folder paired and missing it already refuses.
- [seen] The corrections below, tried on a copy of `jig.py`, end each case, and `jig release --feature` then releases the first repo.

## Done when
- [ ] In a docs-only repo `jig release` never released, `meta_problems` judges from the remote's copy of trunk, as this clone last saw it, pushed with `-u` or not, and from the start where the remote has none. The push and the release above pass; a direct page commit not yet pushed is still refused at both, a hand-made tag on it included (smoke, `metarepo`). Source: bug-one-judge, round 2
- [ ] `rules-docs.md` (M4) and `rules-release.md` say the same: since the last release `jig release` made, or, before the first, since the remote's copy of trunk. Source: the line above
- [ ] One function says a repo has a database: its config sets `data` and it isn't docs-only. `data_repo`, the survey's `schema_check_missing` and D24 in `hazard_gates` read it. The head above gets no survey line, no `rules-data.md` and no D24, and a member's `data.schema` is still checked against its head's (smoke, `data`). Source: family-declaration, round 2; interoperability-contract-doc, round 2
- [ ] `rules-release.md` ("`data` is set") and `docs/data.md` ("a repo that sets `data`", twice) name a repo with a database instead, and `docs/data.md` § The config says a docs-only repo that sets `data` has none. Source: the line above
- [ ] Without `--folder`, where the designer's folder is itself one a `JIG_PATHS` pair names, it must exist, or `jig designer` refuses with nothing made, in the words it uses for a missing parent (smoke, `designer`). Source: setup-config-access, round 1
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh metarepo data survey designer` pass, with their existing cases unchanged. Source: AGENTS.md

## Out of scope
- `jig schema check` typed in a docs-only repo: it runs as before, since someone asked for it.
- A repo `jig release` has released: it is judged from that release, as now.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `meta_problems`; `data_repo`, `hazard_gates` and the survey's `schema_check_missing`; `cmd_designer`
- `plugin/templates/jig/process/rules/rules-docs.md`, `plugin/templates/jig/process/rules/rules-release.md`, `docs/data.md`
- `tests/smoke.sh`, or the tests by module: `metarepo`, `data`, `designer`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- Judge from the newest hand-made tag the remote holds: rejected because a direct commit pushed after that tag stays refused for good, the same fault. This reason is [assumed].
- Judge from the newest hand-made tag, pushed or not: rejected because a tag made by hand on a direct commit would then clear it, which the `metarepo` section refuses. This reason is [seen].
- A new config key saying the head has no database: rejected because docs-only already says it holds no code. This reason is [assumed].
- Never make a designer's folder when `JIG_PATHS` is set: rejected because a new designer under a mounted parent is made that way today. This reason is [seen].

## Decisions
- Interpreted: what the remote already holds is published, and refusing it undoes nothing, so the first judgment starts there. This loosens M4: before the first release, a direct commit that reached the remote with the hook skipped is accepted from then on.
- Interpreted: a docs-only repo has no database, since M1 lets it hold no code.
- Interpreted: `docs/commands.md`, `rules-systems.md` and the database, drafter, update and help skills keep "sets `data`": each says what to do when working on tables, and a docs-only repo has none. So does the `jig schema check` line in `docs/data.md`, a command that runs there as before.
- Interpreted: the remote is the one a plain `git push` of trunk goes to: the one trunk tracks, else `origin`, else the first `git remote` lists.
- The three fixes share one spec because each is a few lines, as they were staged.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
