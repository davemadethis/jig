---
name: survey
description: Read-only inventory of this repo against the jig shape - stray documents, oversized always-loaded files, docs that drifted from the code, missing pieces. Use to check a repo, or periodically to catch strays.
---

A standalone tool, and the checker's survey step when a workflow runs it (Survey, in
`jig flows`): the plan from what it finds is the drafter's.

Run it. Nothing is written, and nothing needs to be installed first:

```sh
python3 .jig/jig.py survey            # if the repo has jig
python3 "${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py" survey   # if it doesn't
```

Add `--json` to pipe it somewhere.

Report the output, then say what it means in a few lines:

- **Oversized always-loaded file.** Over 40 rule lines and the whole file starts getting
  ignored, so every rule in it is weakened by the ones around it. Highest-value fix. A cut line
  goes where survey's line says (`.jig/process/rules/rules-docs.md`, Homes): never to a page.
- **No home in the taxonomy.** Each document gets one job and one home — AGENTS.md rules,
  `docs/` what the code is now, `.jig/project/specs/` a task in flight, `.jig/process/workarounds/` patches in the code,
  `.jig/process/deferred/` review findings not in it,
  a skill a procedure agents run, `.jig/process/process.md` the rest of how the repo is worked, `README.md` outsiders, git for history. Zero inbound links
  means nothing in the repo points at it, not that nobody reads it; git keeps it either way.
  Each line says which commit added the file, the job that brought it and the handoff notes
  naming it. From that and what it is `named by`, propose a home for each stray, by these rules:
  - A licence or release-source file that ships with code stays, and gets a `not_docs` glob.
  - A harness's README says when the harness runs. When it runs before a release, its steps go to
    `.jig/process/process.md` § Release and its command to `AGENTS.md`'s Commands or the release
    script; when it runs while working, to its system's page in `docs/`. The README is then
    deleted, or kept as a pointer under `not_docs`.
  - A prototype's notes are deleted when the prototype wasn't kept (git keeps them); otherwise
    what they established goes to its system's page, and the file is deleted.
  - Anything else goes where its line in `.jig/process/rules/rules-docs.md` (Homes) says.

  Put each proposal to the owner, and wait for the answer on each before anything is moved,
  deleted or listed.
  If a directory ships markdown as code, list it under `not_docs` in `.jig/product/systems.json` as a glob
  such as `dir/**`. Survey names any `not_docs` glob that matches no file.
- **Rules files, copies, pages.** Survey checks every Markdown file against the homes
  `.jig/process/rules/rules-docs.md` (Documentation) lists, by shape. An `AGENTS.md`, `CLAUDE.md` or `GEMINI.md` off
  root is a second rulebook; a file with three of the rulesets' sentences is a copy that froze; a
  page in the wrong folder (an Invariants section or a retired Undefined one, or
  any file a system names as its page, whatever its format) is printed with where it goes. Each line carries its fix; `/jig:update` proposes the same ones
  with everything they touch.
- **Pages off the page contract.** A page describes what is built: a lead paragraph, sections
  named for what its code has, optional Talks to (what crosses the boundary), optional
  Invariants, pointers only into `.jig/product/promises.md`. Survey names an invariant stated on
  a page, and a page with no lead paragraph.
- **Paths trunk no longer has.** A page under `docs/` names, in backticks, a file or folder that
  was deleted or moved. Read the code: if it moved, the page names the new path; if it is gone,
  fix or cut the sentence that describes it. Only paths trunk once held are listed, not one that
  never existed.
- **Off their homes.** A note, a report or its data, or a guide outside its home; principles,
  hard rules, invariants or dependency lists outside `.jig/product/promises.md`; a promise held
  only by prose or by a test or check step the repo doesn't have; a document not yet committed;
  and a systems map still at `.jig/process/systems.json` (`.jig/process/rules/rules-docs.md`, Homes).
  Each line names where it goes; `/jig:update` proposes the moves as one decision card.
- **Pages that own no files, and structure maps.** A page below a system whose system's code
  covers no file is a section of the page above it; one no system names is unmapped, its files
  unknown until they are named; one whose every file another page covers is the same
  subsystem as that page, or a seam. Each folds on the owner's yes. A JSON file that declares
  the docs structure beside `systems.json` must change with it: keep one, or derive one from the
  other. `--levels` prints every page's level with its evidence (own files, maps, CODEOWNERS,
  manifests, imports); the owner approves a level, survey only proposes it.
- **The project in the product.** A page or a decision record says what the product does
  today; phases, order and parked work are `.jig/project/roadmap.json`'s. Survey names an
  `## Undefined` heading on a page or an entry file, and a spec, handoff or roadmap path or a
  quoted scope id on a page or in a record, each with where it goes. It searches no words that
  may be the product's ("phase 3", `## Status`, "launch"): leave those unless the owner asks.
- **Each finding's state.** A file finding carries its id, `<kind>:<path>`, and the owner's
  recorded answer from `findings` in `.jig/process/config.json`: not answered, approved and not done,
  deferred and where, or an exception with the owner's reason. An answer given in chat and not
  recorded there is not answered. The last line counts the unanswered and the approved-not-done.
  Two kinds are jig's guesses, proposed for the owner to answer once by an exception: `process`
  (a page line naming a `.jig/` path, `process:<page>:<path>`) and `ending` (an ending of product files no system claims,
  `ending:.css`, also answered by listing it in `code_endings` in `.jig/product/systems.json`,
  which replaces jig's default list once written: write the full list survey prints).
  An answered one stays listed with its outcome and is not counted.
- **Exceptions that answer no finding.** The page moved, by a job or a remap, or no longer
  breaks the rule. jig never drops an exception: the owner drops it on trunk, or records it
  again at the page's new path. Not listed while a page conversion's remap is on trunk.
- **Remap rows that keep a page where survey moves it.** `.jig/project/redocument.md` on trunk keeps a
  page in a form jig's rule moves it from, and no exception is recorded. Say so plainly: an
  approval left it, silently. The owner moves it in the remap or records the reason.
- **No systems, or gaps in them.** Handoff can't tell which page a change touches, nor `jig next`
  which tests it runs, until systems are mapped (`.jig/process/rules/rules-systems.md`). Survey lists a
  code file in no system, a system with no tests and no `check`, and a system's page covering no code. Where the
  map has `test_files`, it also lists the test files no system names, the globs that match no file, and the `tests`
  entries `test_files` matches nowhere or in part; `/jig:update` (After `--apply`, step 2) says what to offer. A file
  a system's `code` claims is code whatever its ending or folder; the rest is code by the map's
  `code_endings`.
- **Missing pieces.** What `/jig:init` would add.
- **How parallel work is coordinated today.** What the repo already has, under its standard
  name (`CODEOWNERS`, PR template, husky, worktrees, unmerged branches, a homebrew board), and
  what each maps to in jig. Speak in the repo's terms when reporting this.

Offer, in one line, the command survey's last line names, or fix the one or two things that
stand out now. A repo with no board gets `/jig:adopt`; so does a repo on jig with pages outside the
docs tree, for its page conversion. `/jig:update` when its pages are at home but off the contract. Don't start
moving files in this skill.
