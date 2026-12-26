---
id: 01MANGK5ZK9J78Y4Q5D6437Z49
target: jig
kind: spec
change: new
destination: .jig/project/specs/usher-skill.md
source: the owner / 2026-12-25
---
# usher-skill: a thin `/jig:usher` skill that sets up a repo's optional modules from the owner's own template repo, with no vendor named in `jig`

Source:
- The owner, 2026-12-25, approving the design: "take it away, maestro!"
- The owner, 2026-12-25: "can you move up the usher skill job into this wave?" Then, on the nickname that kept the name out of jig's text: "nickname is gone".
- The design the owner approved, as the coordinator briefed it (not the owner's typed words): the owner's own template repo holds optional setup modules; a generic skill in each flavor reads a user-level machine file for which template and which secrets command to use, then walks the template's checklist with the owner.
- `Interpreted:` Every behavior below beyond that sentence (the file's two keys, the `template.md` shape, the confirm-each-command rule, the vendor-free test) is the coordinator's brief, written down by the stager. The owner's typed words name none of them.

## Intent

Add `plugin/skills/usher/SKILL.md`, a skill and nothing else: no line is added to `jig.py`. On `/jig:usher`, the skill finds the owner's machine file `usher.json`, asks once for what it lacks, then walks the template repo's `template.md` module by module with the owner, so a new repo gets the hosting, data, telemetry, licensing, capture and secrets wiring the owner chose, from one place the owner keeps. No flavor of jig names a vendor: every name lives in the template repo and the owner's own file.

## Givens

- `[seen]` A skill can be user-only and run no jig command at all: `plugin/skills/repos/SKILL.md` carries `disable-model-invocation: true` in its header, and `tests/smoke.sh` pins the exact user-only list (`adopt checkpoint designer feedback grant init introduce relay release repos send update`) under the message "only the skills that change the repo, tag, write user config, speak for the owner or report on jig are user-only". A skill that writes user config and changes the repo is in that class.
- `[seen]` No cap applies to a `SKILL.md`: `RULES_CAP = 200` in `jig.py` counts only `.jig/process/rules/*.md`, and the largest skill today (`hubnode`) is over 500 lines.
- `[seen]` The machine's settings sit beside the repos list, never in a repo: `queue_settings_file()` in `jig.py` is `~/.config/jig/queue.json`, documented as "The machine's settings, beside repos.json: a core count is one machine's, never a repo's", and `identity.json` sits there too.
- `[seen]` The settings folder is resolved by `repos_file()` in `jig.py`: `JIG_CONFIG` (a path to the repos file itself) if set, else `$XDG_CONFIG_HOME/jig`, else `~/.config/jig`. The registry holds names, paths and aliases only (`interoperability-contract-doc.md`, staged; `family-declaration.md`), and `<dir>/process/config.json` is the only standardized process file (`three-folder-boundary.md`, staged).
- `[seen]` `AGENTS.md` and `CLAUDE.md` are counted in rule lines, and `jig survey` asks for a cut above 40 (`cmd_survey` in `jig.py`, the `oversized` report and its "cut to 40 lines" message). The line is advisory: nothing refuses a longer file. `plugin/templates/AGENTS.md` is already near 40 once its unneeded sections are deleted.
- `[seen]` A repo whose config sets `data` and whose `check.sh` does not run `jig schema check` is reported by `jig survey`; the template's `check.sh` carries that step commented (`schema_check_missing` in `cmd_survey`, `jig.py`).
- `[seen]` `.jig/process/scripts/publish.sh` and `package.json` scripts are repo files a skill may edit in the working tree; committing them is the owner's and jig's normal flow, not the skill's.
- `[assumed]` The skill needs no help from `jig.py` to find the settings folder: it applies the same three-step order itself. If that proves clumsy on Windows, a `jig repos` line printing the folder is a later, separate change.
- `[assumed]` `docs/commands.md` and `marketing/FEATURES.md` list a user-facing skill; `AGENTS.md` asks for a features row per feature before code lands.

## Decisions

- **One skill, user-only.** `plugin/skills/usher/SKILL.md` has `disable-model-invocation: true`, so only the owner's typed `/jig:usher` runs it. Its `description` holds no `<` or `>` (a smoke test already refuses them). It names what to read, which command to show and where the rule lives, and states no rule a ruleset states.
- **The machine file.** `usher.json` sits beside `repos.json`, in the folder `repos_file()` names. Keys: `template` (a URL, a local path, or a name registered in the repos list) and `secrets_cli` (a string, or `null` for none). Unknown keys are kept on every write. The skill never writes `repos.json`, and in a repo's `<dir>/process/config.json` only `data.schema` (A data module, below).
- **First run and later runs.** With `usher.json` unset, or lacking `template`, the skill asks once for `template` and, optionally, `secrets_cli`, and saves them. With both set it goes straight to setup.
- **The template's checklist.** The skill reads `template.md` at the template's root, from a local checkout (a URL template is cloned to a temporary folder first). Each `## Module: <id>` section has bullets `Files:`, `Install:`, `Env:` and `Verify:`. The skill offers the modules and walks the owner's choices one at a time. `template.md`'s shape belongs to the template repo; this spec fixes only what the skill reads.
- **Nothing runs unconfirmed.** For every `Install:` or setup command, the skill shows the exact command and waits for the owner's yes before it runs. It never pipes a manifest, or anything fetched, into a shell, and it runs no command a manifest hides in prose.
- **Keys and connectors.** Where a module needs an account, key or project, the skill shows the module's setup link, or uses a connector the session already has, so the owner creates it and adds it to their own secrets manager. The skill never reads or prints a secret value.
- **Env fragments.** The skill keeps only the `.env.tpl` fragments the chosen modules declare, rendered for the declared `secrets_cli`. `Interpreted:` With `secrets_cli` null it writes variable names only, with no reference syntax, and the owner sets values by hand. Before it writes any env file it checks that `.gitignore` ignores the real `.env` and adds the line if not.
- **Wiring.** The skill copies a module's `Files:` into the repo and wires its configs, the repo's `publish.sh`, and `package.json` scripts (including a `db:migrate` when a data module is chosen). It leaves the changes uncommitted.
- **A data module.** `jig schema check` works on PostgreSQL only (`rules-data.md`), so the skill offers it only for a module whose database is PostgreSQL, and only on the owner's yes. The owner, 2026-12-25: "turn the check on for PostgreSQL only, after asking". For any other database it leaves `data` and `check.sh` alone and says why. On the yes, the skill sets `data.schema` in `<dir>/process/config.json` (the one key it may write there, through `jig`'s own config command if one exists, else by showing the edit), and uncomments the `jig schema check` step in `check.sh`.
- **The `AGENTS.md` pointer.** The skill appends one to three lines, pointing to where the repo's secrets and hosting facts live. It counts rule lines first; if the append would pass 40, it moves the overflow to `.jig/process/process.md` and points there, as `rules-docs.md` directs.
- **One-time secret pushes.** Where a module needs the owner to push secrets once, the skill prints the commands for the owner to run themselves, with no value in them.
- **No vendor in `jig`.** `plugin/skills/usher/` names no hosting, billing, telemetry, database, licensing or secrets-manager vendor, and no secrets-CLI binary as a default. A smoke test greps the folder, case-insensitively and by whole word, against a list of such names held in the test file, and fails on any hit.
- **Optional across flavors.** `usher` is not in the contract's required skill list. The one optional paragraph on it in `docs/interoperability.md` is `interoperability-contract-doc.md`'s to write, so neither job waits for the other.

## Done when

- [ ] `plugin/skills/usher/SKILL.md` exists with `disable-model-invocation: true`, no `<` or `>` in its `description`. It states no rule a ruleset states.
- [ ] `git diff` of the job touches neither `.jig/jig.py` nor `plugin/templates/jig/jig.py`: the skill adds no line to `jig.py`.
- [ ] The skill resolves `usher.json` by `JIG_CONFIG`, else `$XDG_CONFIG_HOME/jig`, else `~/.config/jig`, creates it with `template` (and `secrets_cli` when given) on first run, keeps unknown keys on rewrite, and never writes `repos.json` or any `<dir>/process/config.json` except `data.schema` for a data module.
- [ ] With a saved `usher.json`, the skill's first step is the module walk, with no question about the template.
- [ ] Every install or setup command is shown and held for the owner's yes before it runs, and no fetched text is piped into a shell.
- [ ] No secret value is read, written to a tracked file or printed; `.env` is gitignored before any env file is written; a null `secrets_cli` writes names only.
- [ ] Choosing a PostgreSQL data module asks first; on a yes the skill sets `data.schema` and uncomments the `jig schema check` step, and `jig survey` then no longer reports it missing. On a no, or with another database, it changes neither.
- [ ] The `AGENTS.md` pointer is one to three lines, and the repo's rule-line count after it is 40 or under, with any overflow moved to `process.md`.
- [ ] `tests/smoke.sh`'s user-only list reads `adopt checkpoint designer feedback grant init introduce relay release repos send update usher`, and a smoke test fails when any vendor name in its list (or any default secrets-CLI binary name) appears in `plugin/skills/usher/`.
- [ ] `marketing/FEATURES.md` has the row for the skill, `docs/commands.md` has its line and its inventory row, `/jig:help` names it, and `CHANGELOG.md` has its line.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.

## Out of scope

- The paragraph in `docs/interoperability.md`: `interoperability-contract-doc.md` writes it.
- Any code in `jig.py`, including an `usher` command or a `jig repos` change to print the settings folder.
- The template repo itself and its `template.md` content, and the `cjig` and `fjig` copies of the skill, which are staged in their own repos.
- Creating accounts, keys, databases or projects: the owner does that through the links and connectors, and the skill never does it for them.
- Committing, pushing or releasing what the skill wrote.
- A repo-level record that `usher` ran: the `AGENTS.md` pointer is the only trace in the repo.

## Touches

- `plugin/skills/usher/SKILL.md` (new)
- `tests/smoke.sh` (the user-only list, and the vendor-free test)
- `plugin/skills/help/SKILL.md`
- `CHANGELOG.md`
- `marketing/FEATURES.md`, `docs/commands.md`

## Alternatives considered

- `Interpreted:` **An `usher` command in `jig.py`.** Rejected: the walk is judgment and conversation, the part of the work that changes per template, and a command would carry the template's shape into every flavor's code.
- `Interpreted:` **Keep the template and secrets CLI in `repos.json` or a repo's config.** Rejected: the registry holds names, paths and aliases only, and a machine's choice of template is one machine's, as `queue.json` is.
- `Interpreted:` **Let the skill run the template's install steps without asking, for speed.** Rejected: a template can be a remote repo, so each command is shown and confirmed.
- `Interpreted:` **A vendor-free rule only in prose.** Rejected: a smoke test with a name list holds it mechanically; the names live in the test file, not in a skill, a ruleset or this spec.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
