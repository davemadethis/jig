# dev-database-only: D19 checks that a session's database is the development one jig set up

Source: the owner, 2026-12-15, in jig's hubnode session: "I want jig to set up the database, and [the deployment tool] to host and deploy it. What achieves that?" Then, told that staging goes with production (the deployment tool hosts it, deploys to it and holds its credentials) while jig sets up and checks only the development side: "This is the way to do it." (staged as dev-database-only.md)
Scope: 1.0.0/release-0-21-1

## Intent
D19's host check becomes positive: `jig schema setup` marks the development database's schema with a random mark and records the mark in the clone, untracked, and `jig schema check` refuses any database whose schema doesn't carry that mark. Staging and production are refused without jig ever knowing their addresses, and a branch of the development database passes because it carries the mark.

## Done when
- [ ] `jig schema setup`, in a repo whose config sets `data`, connects with `psql --no-password` to the database at `$<url_env>`. On a schema with no mark, no tables or views, and no comment, it creates `data.schema` if it is absent, writes `COMMENT ON SCHEMA <schema> IS 'jig development <mark>'` (the mark: 16 random hex digits, `secrets`), and writes the mark to `.git/jig/dev-database`. It prints neither the URL nor its host (smoke `data`, with a stand-in `psql` on PATH, as the section already stands in for `pg_dump`).
- [ ] `jig schema setup` on a schema that already carries a `jig development` mark writes nothing to the database and records that mark, so a second clone or machine agrees with the first. If this clone already records a different mark, it refuses and names `.git/jig/dev-database` to delete first, and so it does before marking an unmarked schema, new or `--existing`, so a clone never switches databases silently (smoke `data`).
- [ ] `jig schema setup` refuses an unmarked schema that holds tables, views or a comment, saying it marks only a new development database; `--existing` marks it all the same, on the owner's word that this is the development database. With no `psql` on PATH or no URL in `$<url_env>` it fails and says what it lacks (smoke `data`).
- [ ] `jig schema check`, with the private-data hazard listed and a mark in `.git/jig/dev-database`, reads the schema's comment from the dump (`parse_dump` reads `COMMENT ON SCHEMA`) and fails with `D19 $<url_env>: is not the development database this clone set up` when it doesn't carry `jig development <mark>`: no mark, or another mark. With `--dump` the finding names the dump file. A dump carrying the mark passes D19 (smoke `data`).
- [ ] `jig schema check` with the hazard listed and no `.git/jig/dev-database` (CI, a fresh clone) prints `D19: no development database is recorded in this clone (jig schema setup), so the check of which database this is did not run`, counts no finding for it, and runs every other rule (smoke `data`: the check passes on a dump that holds the other rules).
- [ ] The commit hook, where it reads migrations for D23, refuses a migration whose text holds `jig development`, so a database built from the migrations (staging, production) never carries the mark (smoke `data`).
- [ ] D19's search of tracked files outside the migrations looks for a PostgreSQL URL holding a password (`postgres://` or `postgresql://`, a user, `:`, a password, `@`) and fails naming the file and line; a line carrying `jig D19: <reason>` passes, as D15's line marker does (smoke `data`).
- [ ] `rules-data.md` D19 says what the check holds now (the mark, the record, the password search, the hook's refusal) and nothing of a production host, and that the development database and its branches are never a branch, copy or restore of production, and staging and production are never copied, restored or promoted from the development database or its branches: they are built from the migrations; D26 says its comparison leaves out the schema's `jig development` comment. `docs/data.md` (The schema check, Adopting the standard), `docs/commands.md` (`jig schema setup` beside `jig schema check`) and the `database` skill's Set up once (`jig schema setup` creates and marks the schema; `--existing` only on the owner's word; the `data` config line without `production_host`) say so. `CHANGELOG.md` has a line under Unreleased.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and smoke `data` pass while building.

## Out of scope
- `jig schema hash-host`, `data.production_host`, `host_hash`, `names_host` and the search for the production host: spec `privacy-tokens` removes them. This spec is built after it and touches none of them.
- The rest of setting up a database (roles, `search_path`, TLS): the `database` skill's steps, unchanged.
- Hosting, deploying and migrating staging and production, and their credentials: a deployment tool's, which needs nothing from jig. No 1Password, no key and no call to another tool.
- A chat session's database connector: the owner's to set; D19's read-only line stays as written.

## Touches
- `plugin/templates/jig/jig.py`: `cmd_schema` and its parser (the `setup` action, `--existing`), `parse_dump` (`COMMENT ON SCHEMA`), `schema_findings` (D19), the hook's migration loop beside `d23_problems`
- `plugin/templates/jig/process/rules/rules-data.md` (D19, D26)
- `plugin/templates/skills/database/SKILL.md` (Set up once, Don't)
- `docs/data.md`, `docs/commands.md`, `CHANGELOG.md`
- `tests/smoke.sh` (`data`)
- Systems: `data` (page `docs/data.md`, tests `data`) and `commands` (page `docs/commands.md`)
- Records: `.git/jig/dev-database`, one line, the mark: written by `jig schema setup`, read by `jig schema check`; and the mark itself, the schema's comment in the development database, written by `jig schema setup`, read by `jig schema setup` and `jig schema check`, refused in migrations by the commit hook. Each has its Done when line above.
- Deletes: in the `database` skill, `production_host` and `jig schema hash-host` from Set up once (`privacy-tokens` doesn't touch the skill); in `rules-data.md` and `docs/data.md`, the line `privacy-tokens` leaves saying D19 has no host check until this lands.

- Kept separate from bug-foldin-unticked: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-mark-gated-board: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-owner-docs: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-share-owned-path: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-wrapped-invariants: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cards-every-turn: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from check-records: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cross-system-guides: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cross-variant-staging: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from empty-check: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from handoff-review-flow: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from hubnode-guardrails: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from jig-modules: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from lighter-pinning: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from meta-para-shape: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from one-header-reader: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from per-repo-mcp: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from promises: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from record-and-handoff: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from roadmap-waits: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from setup-config-access: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from skills-point-only: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from standards-rulesets: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from survey-page-paths: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from tests-by-module: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from trim: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from update-1-0: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from worker-chain: the owner wants this built now, for 0.22.0's first deploy, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer

## Alternatives considered
- Record the development database's host in `.git/jig/` and compare the URL's host with it — rejected because a branch of the development database has a host of its own on Neon, so every branch would need recording, and the owner's words are "or a branch of it" — reason is [assumed]
- Keep a list of hosts to refuse (staging's, production's) — rejected because the owner's ruling is that jig never knows their addresses; that was `production_host`, which `privacy-tokens` removes — reason is [seen]
- Mark the database with `COMMENT ON DATABASE` — rejected because `pg_dump --schema-only` without `--create` doesn't print it, so the check would need a second connection; a schema comment is in the dump the check already reads — reason is [assumed]
- Record the mark in `~/.config/jig/`, per machine — rejected because the record is a clone's: the brief's case of a fresh clone with no record is the clone, and `.git/jig/` is already where a clone keeps its untracked state, shared by all its worktrees through `git_common()` — reason is [seen]
- Drop D19's search of tracked files altogether — rejected because a password in a tracked file is a credential every session in every clone holds, which is what D19 forbids, and the search needs no address to find it — reason is [seen]

## Decisions
- Where jig records the development database today: nowhere. `cmd_schema` has two actions, `check` and `hash-host` (`jig.py`'s schema parser, `choices=["check", "hash-host"]`), and nothing in `jig.py` runs `psql` or writes to a database; the `database` skill's Set up once is steps the model runs by hand; the only trace of the development database jig reads is the URL in `$<url_env>`, an environment variable (`cmd_schema`: `os.environ.get(var)`). So this spec adds the record, `.git/jig/dev-database`, beside the clone's other untracked state (`COPIED`, `WAKES`, `WATCH_OFF` in `.git/jig/`, found through `git_common()`), which every worktree of the clone shares. Seen in the code on trunk at f1a8f57.
- What D19's scan of tracked files becomes: a search for a PostgreSQL URL holding a password. D19's rule is "No agent session holds a production credential"; with no address to look for, the credential is what a tracked file can carry, and any tracked file is read by every session. The staged file's own example ("no database URL with credentials in it"). Seen in `rules-data.md` D19 and the staged file.
- The mark lives in the database, not only on the machine: a branch copies its parent's schema, comment included, so a branch passes with nothing recorded for it, and a database built from the migrations never has it, since the hook refuses a migration carrying it. The mark is no credential: knowing it opens nothing.
- Interpreted, accepted by the hubnode (2026-12-15): "jig sets up the database" is read as `jig schema setup` creating the schema and marking it; the roles, `search_path` and TLS stay the skill's steps, so the change is no larger than the check needs. Repos that already have a development database mark it with `--existing`, on the owner's word, since their databases already hold tables.
- Interpreted, accepted by the hubnode (2026-12-16): D19 says the development database and its branches are never a branch, copy or restore of production, and staging and production are never copied, restored or promoted from them, being built from the migrations (Done when 8): the mark holds only while that does, since a dump or a promoted branch carries the schema's comment.
- The owner, 2026-12-16, on that D19 clause: "keep the D19 clause as written". It settles the Interpreted line above.
- Interpreted, accepted by the hubnode (2026-12-15): D19 stays under the private-data hazard, as it is marked now; this spec changes how it is held, not when it is on.
- Built after `privacy-tokens`, which removes the production host; the hubnode's brief.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
