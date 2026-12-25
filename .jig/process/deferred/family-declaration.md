# Deferred: family-declaration

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | A public last exported by an older jig still has `head` in its config, so it is listed as a member of the private repo's family | `jig.py`, `family_heads` | The next export rewrites that config, and the export's own search ignores it [seen] |
| 1 | optional | Each privacy search reads every registered repo's trunk config: 0.42-0.48 s against 0.14-0.15 s with 20 repos | `jig.py`, `family_heads` | The families live in the repos' configs by design, and the read is cached within a command [seen] |
| 2 | should-fix | A docs-only head told to set `data.schema` for its members is then read as a repo with a database: `jig update` offers `rules-data.md`, `jig survey` asks for the schema check, which it can't pass, and D24 may ask for a restored backup; `docs/data.md` says a repo with no database gets none of it | `jig.py`, `data_repo`; `docs/data.md`; D1 | Only a head with no database whose member has one meets it, main already refused such a member, and a fix changes what counts as a data repo, which the spec leaves open [seen] |
| 2 | optional | A `head` naming this repo by an alias is accepted | `jig.py`, `family_problems` | Its own name is refused, and `jig status` shows the slip at once [seen] |
| 2 | optional | A head with members can take a head of its own; its members are refused only at their next config commit | `jig.py`, `family_problems` | `jig repos` shows both families, and the rule claims no more [seen] |
| 2 | optional | The list of refusals omits a `head` naming this repo or a repo with its own head | `docs/hooks.md` | It points to `rules-repos.md`, which has both [seen] |
