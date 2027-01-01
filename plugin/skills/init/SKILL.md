---
name: init
description: Set up the jig system in the current repo. Copies AGENTS.md and CLAUDE.md to root and jig's checker, rulebook and scripts into one hidden .jig folder, and fills what can be inferred.
disable-model-invocation: true
---

## Before copying anything

First, a repo already on jig: if `.jig/process/config.json` exists, copy nothing and recommend
`/jig:update`.

`init` is for a repo with nothing to reconcile. Stop and recommend `/jig:adopt` instead
when the repo already has a shape of its own — any of:

- an `AGENTS.md` or `CLAUDE.md` with real content
- any way of coordinating parallel work already: `CODEOWNERS`, a PR template, husky or pre-commit hooks, hooks in `.git/hooks`, worktrees, or a homebrew board
- more than a handful of markdown files outside `README.md`

Run `python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" survey` to see which apply; it
installs nothing. If any do, name the conflicts you'd expect (a rule that contradicts the
template, a docs layout that differs, a second set of hooks) and stop. Adopt is user-invoked,
so say that they run it, and offer to copy the files anyway if they'd rather.

## Copy

Templates live in `${CLAUDE_PLUGIN_ROOT}/templates/`. Everything jig makes lives in one hidden
folder, `.jig/`, so every visible folder stays the repo's own. `AGENTS.md` and `CLAUDE.md` go
at root, because tools look for them there. The repo's own `docs/` and `.claude/` get nothing.
Copy, **never overwriting** a file that already exists:

```
templates/jig/      → .jig/       (the checker; process/: rulebook, scripts, templates; project/: staging/.gitignore)
templates/AGENTS.md → AGENTS.md
templates/CLAUDE.md → CLAUDE.md
```

Nothing else. Each record's template is in `.jig/process/templates/` (a page, a spec, a handoff note,
the process page, a hardware page, a skill, a decision record, an idea, a workaround, a deferred file, a retro, a
glossary term and product, and the roadmap's records as JSON examples): `/jig:drafter` copies the
spec's, each record and ledger item starts from its template, and the first process placed there creates `.jig/process/process.md`.

First ask the owner whether this repo is public (anyone may read it) or private: jig reads the
answer, never guesses it, and init refuses without it (`.jig/process/rules/rules-repos.md`, The config keys).
Then run `python3 .jig/jig.py init --visibility public` or `--visibility private` — it writes the board, `CHANGELOG.md`, the roadmap's
empty structure (`.jig/project/roadmap.json`: a stand-alone repo keeps one, and a
family has one, its metarepo's, so a pararepo's goes once its config names its `head`), and installs the git hooks
that enforce the rules. A root `ROADMAP.md` of the repo's own holds the roadmap back: init says
so, and its content moves into `.jig/project/roadmap.json` first, with `jig roadmap draft` and `jig roadmap edit`. Those hooks are the real enforcement and work with or without any AI tool.
Jobs' worktrees go in `.git/jig/worktrees/`, so nothing needs gitignoring.

**A metarepo** holds shared definitions, decisions and conventions for several other repos, and
no code. If the owner says this repo is one, or it has no code and other repos cite it, ask
first. Its pages sit in genre folders, `docs/<genre>/<name>.md` (`.jig/process/rules/rules-docs.md`,
Genre folders), so ask which genres it uses, offering two templates:

- **product ecosystem**: `products`, `features`, `concepts` (the family's principles are in `.jig/product/promises.md`);
- **custom**: the folder names the owner gives.

Then run the plain `init`, and write by hand, in the same commit: `docs_only: true` and `family`,
the family's name from the owner, in `.jig/process/config.json` (`.jig/process/rules/rules-repos.md`, The config keys), the
folder names in `genres` in `.jig/product/systems.json`, and an `### <genre>` term for each under
`# Basic terms` in `docs/glossary.md`, where each genre is defined once: a genre gets no page of
its own. Delete the `# <this repo>` product `init` seeded there: a docs-only repo builds none. Write each definition with the owner, or name it as remaining. When other repos hold a
release of its text, also set `"held": true` (`.jig/process/rules/rules-docs.md`, Cites).

**A member of a family** is any repo with another at its head: after the plain `init`, register the
head (`jig repos add`), write `head`, its name there, in this repo's config by hand, and run the
same `init` again. Where the head is a metarepo this repo is a pararepo. If the metarepo has a roadmap,
the family plans from it, and that second `init` removes this repo's empty one; if it has none, this repo keeps its
own. For a family whose repos each keep their own, delete the empty roadmap the metarepo's `init` wrote,
in a commit on its trunk.

Then:

1. **Firmware?** If the repo has `sdkconfig`, `platformio.ini`, `idf_component.yml`, `west.yml`, `*.ino`, or a `main/` with C, keep the "Firmware" section of `AGENTS.md` and copy nothing else for it: when a board is ready to spec, `/jig:hardware` writes its page from a definition the owner gives, and lists the skills that fit it. Otherwise delete the "Firmware" section. If unsure, ask one question.
2. `chmod +x .jig/process/scripts/*.sh`.
3. **Fill what the code tells you.** In `AGENTS.md` Commands: detect the build system (`package.json`, `Cargo.toml`, `pyproject.toml`, `CMakeLists.txt`, `idf.py`, `platformio.ini`) and replace the matching `TODO` lines. Leave anything you can't infer as `TODO` — don't guess.
   **The check.** `init` writes no `.jig/process/scripts/check.sh`. Where the code shows a command
   to check it with, copy `.jig/process/templates/check.sh` there, `chmod +x` it, uncomment or
   write the steps, and delete the example steps you don't use. Keep `need <tool> "<how to install
   it>"` on each step, so a missing tool fails the check. Use its `--optional` form only for a step
   the owner says may be skipped. Then add this line to `AGENTS.md` Commands, after `run`:

   ```
   - check:  `.jig/process/scripts/check.sh` (the quick part: runs on every stop; must pass before you're done). `check.sh --full` adds the complete suite: the check step's, on trunk, once for the merges since the last
   ```

   Where the code shows no command, write no `check.sh` and ask nothing: jig then starts no check.
   The quick part always has a command: the build, a lint, or the language's own syntax check.
   `check.sh` has two parts: the quick one (build, lint, fast unit tests) runs on every stop;
   the complete one, after `--full`, holds the full suite and slow or end-to-end tests, run only
   by the checker at a gate. A suite you can't split yet goes in the complete part. With nothing
   slow, leave the complete part empty: the quick part alone is a whole check.
   **The map's runners.** With a `check.sh` and test files, offer the map's two keys with step 4's tree
   (`.jig/process/rules/rules-systems.md`, The map): `test_files`, the globs of the repo's test files and the
   runner's command with `{files}`, its cores from `$JIG_QUEUE_WIDTH`; and a `check` on a system guarded by a
   command that isn't a test file, such as a firmware build. `jig check` then runs just what a change
   touches. Leave `check.sh --full` as it is, and say that it must itself run every file `test_files`
   matches and every `check`: a release counts nothing else. `jig check --system` alone isn't enough
   there, since it misses the files no system names.
   In `.jig/process/scripts/setup.sh`, install from what is there, and leave a TODO for anything else:
   `uv.lock` → `uv sync`; `poetry.lock` → `poetry install`; `requirements*.txt` → a venv and
   `pip install -r`; each `package-lock.json`, `pnpm-lock.yaml` or `yarn.lock` → that tool's
   install in its directory; `.gitmodules` → `git submodule update --init --recursive`; a
   gitignored `.env` in the main checkout → the copy line. Install, never link, unless the
   owner asks: a linked environment hides an undeclared dependency from the gate.
   Leave `.jig/process/scripts/release.sh` as the template: in a plain repo the first `jig release` refuses until
   it is filled, and `/jig:release` fills it with the owner then. A metarepo or pararepo releases
   with jig's defaults. Leave `.jig/process/scripts/publish.sh` as the template too: until its TODO line
   goes, a release skips it, and `/jig:release` asks what a release publishes on the next release.
   Leave `.jig/process/scripts/derive.sh` as the template unless a tracked file passes the test in
   `.jig/process/rules/rules-jobs.md` (Keeping merges mechanical). Find the tracked files that are generated: a
   "generated" or "do not edit" header, a `linguist-generated` line in `.gitattributes`, an
   output path in a tracked script or build file, a file `check.sh` rebuilds and compares. Read
   each one's generator, judge it by that test, and show each with its verdict and reason.
   Propose `derive.sh` only for those that pass; if none does, ask nothing. The generator goes there, never in `setup.sh`, which must leave tracked files alone,
   and every file it writes is listed in `derived_files` in `.jig/process/config.json`.
4. **Lay out the systems.** `init` wrote an empty `.jig/product/systems.json`. Propose the repo's
   tree of systems (`.jig/process/rules/rules-systems.md`): each part of the product that works on
   its own, with its page (`docs/<system>.md`), its code globs and its tests (the test files, or
   the suite's sections, that guard it), a subsystem nested where one part of a system has files
   of its own, and `depends` where a change to one can break another. A repo with no code yet
   gets the systems the owner names, or none. Write it on the owner's word and commit it on
   trunk; survey lists what it leaves out.
   `init` also wrote `.jig/product/promises.md` from its template, five sections: Users,
   Principles, Hard rules, Invariants and Dependencies (`.jig/process/rules/rules-docs.md`, Homes). Fill
   Users with the owner, in their words, and leave the rest for the specs that find them; in a
   pararepo, Principles lists only its own, the family's being its metarepo's.
5. **A database?** If the repo has a relational database (migrations, a `DATABASE_URL`, an ORM's
   schema) or the owner says it will, ask whether it takes jig's data rules
   (`${CLAUDE_PLUGIN_ROOT}/templates/jig/process/rules/rules-data.md`, PostgreSQL only). On a yes,
   set `data` in `.jig/process/config.json` with the owner (`schema`, `app_role`, `migrations`; the
   rest as the `database` skill's Set up once lists them), then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" update --apply`, which writes
   `.jig/process/rules/rules-data.md`; uncomment the `jig schema check` step
   in `check.sh`, writing the script first where there is none (step 3); and list each table the database holds under its system's `tables` with
   `"spec": "adopted"`. A repo with no database gets none of it.
6. Write one sentence for the Project line in `AGENTS.md` from the README or the code. Mark it `(inferred)` so the owner corrects it.
7. If the repo already has a `CLAUDE.md` with content, don't replace it; append `@AGENTS.md` and say so.
8. Offer to register the repo with `/jig:repos add`, so a chat can find its `.jig/project/staging/`.
9. Tell the owner that `/jig:autostart` shows the command that lets their desktop app start the sessions `jig next` names without a permission prompt; it holds the command, this skill doesn't.
10. Report: files created, TODOs remaining, the git hooks installed, and that jobs are available (`/jig:hubnode`, `/jig:subnode`) but need no setup until a second session starts.

Keep `AGENTS.md` under 40 rule lines (blank lines, headings and table rows don't count), as
`jig survey` counts them. If it's longer after filling, move lines out: a rule every task needs
stays; the rest of how the repo is worked, code style included, to a section of
`.jig/process/process.md`; a release step to `.jig/process/scripts/release.sh`; a fact about the product to its
system's page; history to git. How the repo is worked never goes to a page.
