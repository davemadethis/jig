# Handoff: unified-exports

Commit: 9b91f631bd2196a33c46d3aa528915b3e6b6fd7b
Date: 2026-12-30
Spec: .jig/project/specs/unified-exports.md
Id: 01MANGK3Y7XZ65SE80M2E4SKBZ
Deferred: .jig/process/deferred/unified-exports.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`.jig/product/exports.json` is the one list of what leaves a repo: each entry names its target, public or private, and picks its files by `systems` or `paths`, with `root`, `private`, `allow`, `standalone_check` and `forbid_patterns`. It replaces `.jig/process/export.json` and the config's `publics`, which nothing reads; `jig update` and `jig survey` list each with its hand step.
The commit hook checks the list, `jig export` writes and scans each target, `jig gate` runs a changed export's standalone check, and `jig export --check --json` reports each target.
An export into a private target leaves its `.jig/` and `AGENTS.md` alone and replaces every other tracked file. On the export's commit there only the hooks jig installed are skipped, as the owner ruled on 2026-12-30: "Skip only jig's". Every other hook runs, and a refusal from one leaves the target as it was.
`Interpreted:` where a private target keeps its own hooks among its files (`core.hooksPath` on a folder of the checkout, as husky sets it), the export refuses before it writes and names the folder. The export would take away the files those hooks need, and none is skipped. This is the worker's choice, not the owner's ruling.
`Interpreted:` the export writes no `.jig/process/config.json` into a public, and the next export removes the one there. The session-start branch that named a public export goes with it. The hubnode approved both before the build; the reviews left it as an open scope question, since Done when says a public entry exports "exactly as before".

## Done-when evidence
Every smoke case below is in tests/smoke.sh § export_targets or § export, run with `python3 .jig/jig.py queue -- bash tests/smoke.sh <section>…`; `gate` has no section of its own, and its cases are in § export_targets.
- The hook validates exports.json, `root`, `systems` selections, public entries, private targets, a private target's own files, jig's hooks skipped and others run, forbidden patterns, `--check --json`, the gate's standalone check, the leftover export.json: § export_targets → 29 PASS, 0 FAIL at 9b91f631; § export passes at 82d28223.
- `rules-export.md`: `wc -l` gives 101, as it began. The FEATURES row's text went to the hubnode with this handoff, since `marketing/` is gitignored: it isn't in this diff.
- `check.sh`: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc 0 at 82d28223 and at 9b91f631.
- Sections run at 9b91f631: export_targets (29 PASS, 0 FAIL).
- Sections run at 82d28223, one line of `export.py` earlier: export_targets, export, rules, families, survey, update, repos, privacy, release, workflow, help, folders, modules, boundary, pararepo, glossary, homes → 599 PASS, 1 FAIL. The failure was in § export_targets: a refusal named a folder and not the file in it. 9b91f631 fixes it; the other 16 sections weren't rerun on it.
- Not run: every other section, and the complete suite.

Existing tests changed, with their source in the spec:
- tests/smoke.sh § update (the config's key list): `publics` out of the expected keys ← The file (config `publics` is removed)
- tests/smoke.sh § families, "init writes the visibility": asserts no `publics` key ← The file
- tests/smoke.sh § families, "publics on a repo that isn't private": now "the old list of publics, empty or not" is refused naming exports.json ← The file
- tests/smoke.sh § families, the by-hand steps `jig update` lists: `pair`'s step names exports.json ← The file
- tests/smoke.sh § families, "a pararepo that is private and exports": writes exports.json in place of `publics` and export.json ← The file
- tests/smoke.sh § export, setup (`expj`, new helper `expy`, `pubs` removed, `ptag` moved above the section): entries written in the new shape ← The file
- tests/smoke.sh § export, "exports to nothing": message text, no `publics` key ← The file
- tests/smoke.sh § export, "naming a first public with no export.json is refused": removed, there is one list now ← The file
- tests/smoke.sh § export, "a public listed with no classification" / "a classification for a repo not listed": removed, replaced by "two entries that write one target" ← The file
- tests/smoke.sh § export, neither / both / .jig/ glob / AGENTS.md: message wording for selected and private ← The file
- tests/smoke.sh § export, the `pex` helper: builds an Entry ← The file
- tests/smoke.sh § export, every `check` key: `standalone_check` ← The file
- tests/smoke.sh § export, the exported tree's file lists and "no jig folder goes out": no .jig/process/config.json in a public ← As built, A public's config
- tests/smoke.sh § export, two publics and ember-docs: entries added by `expy` ← The file
- tests/smoke.sh § export, "session start in a public export": removed ← As built, A public's config
- tests/smoke.sh § export, the pre-push refusal: names exports.json, not the visibility ← The file
- tests/smoke.sh § export, an older jig's family keys: `members`' step names exports.json ← The file
- tests/smoke.sh § export, "the skills and rules say what each part does": the hubnode skill's `jig export <export> <tag>` ← Private targets (an entry isn't always a public)
- tests/smoke.sh § export's cases with `root` moved, whole, to the new § export_targets so the two halves run side by side; their entries in the new shape; twin-b's glob now lies under its root ← The file, `root` (a selection outside it is refused)

## Review
Round 1, review-work 94849912..58a40dcc: 1 blocking (a private target's jig hooks refused the export) — fixed as the owner ruled; taken: 1 should-fix, 3 optional; deferred: 1
Round 2, review-change 58a40dcc..c28b266b: 0 blocking; taken: 1 should-fix, 1 optional; deferred: 0
Round 3, review-change c28b266b..1b6c8ce1: 1 blocking (round 2's fix ran a target's tracked hooks from a copy, where their own paths don't hold) — fixed: the export refuses there; taken: 1 optional; deferred: 0
Round 4, review-change 1b6c8ce1..9b91f631, on the owner's word ("One more review"): 0 blocking, 0 should-fix; taken: 0; deferred: 3

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/base.md — no change because it names the folders under `.jig/`, not single files, and `product/exports.json` is only a new path constant   (1 file)
- [x] docs/board.md — updated: the `publics` row is gone   (1 file)
- [x] docs/cites.md — no change because its file here is the coordinator skill, where one phrase on exports changed; the page says nothing of exports   (1 file)
- [x] docs/commands.md — updated: `export` writes targets, `--json`, the publisher's row   (2 files)
- [x] docs/export.md — updated: the one list, private targets, their hooks, the refusals   (3 files)
- [x] docs/family.md — no change because it names the config's three family keys and never `publics` or an export   (2 files)
- [x] docs/hooks.md — updated: the commit check of the list, the `publics` key, the pre-push refusal, session start   (4 files)
- [x] docs/interoperability.md — updated: a public carries no config   (1 file)
- [x] docs/jobs.md — no change because its file here is the subnode skill, where one phrase on the publisher changed; the page says nothing of exports   (1 file)
- [x] docs/privacy.md — no change because the search is the same: only where the publics' names are read from moved, and the page doesn't say   (1 file)
- [x] docs/release.md — no change because it doesn't describe the export step the release prints, which now names each entry   (1 file)
- [x] docs/survey.md — no change because its list is of what a repo keeps out of shape, and the leftover export.json is printed with its own hand step   (1 file)
- [x] docs/update.md — no change because it says update lists what your own files need by hand, which covers the leftover export.json   (1 file)
- [x] docs/workflows.md — updated: the publisher's row says targets   (3 files)

## Shared files changed
- plugin/templates/jig/jig.py: rebuilt from `src/jig/`.
- src/jig/base/paths.py: the list's path, the old one's, and the hook markers, moved from hooks/install.py so export can tell jig's hooks.
- src/jig/board/board.py: `publics` is a moved key, and the leftover export.json is found.
- src/jig/commands/main.py: `export --json` and the target words.
- src/jig/family/family.py: reads the export list where `publics` was read.
- src/jig/hooks/install.py, rules.py, run.py: the markers' import, the list's check at commit, the pre-push refusal.
- src/jig/privacy/search.py, src/jig/release/release.py, src/jig/workflows/roles.py: take the targets from the list.
- src/jig/survey/survey.py, src/jig/update/update.py: name the leftover export.json with its hand step.
- plugin/scripts/session-start.sh: the public-export branch removed.
- plugin/skills/{coordinator,hubnode,publisher,subnode}/SKILL.md, plugin/templates/jig/process/rules/rules-{export,repos,workflow}.md: the list and private targets.
- docs/{board,commands,export,glossary,hooks,interoperability,workflows}.md, CHANGELOG.md: the same.
- tests/smoke.sh: new § export_targets, and the changed cases listed above.

## Test by hand
In a throwaway private repo with an `exports.json` entry for a second private repo that `jig init` set up: `jig export <entry> <tag>` commits there past jig's hooks, and that repo's `.jig/` and `AGENTS.md` are unchanged. Add a `.git/hooks/pre-commit.local` there that exits 1, tag again and export: it is refused, with no new commit or tag. Set `core.hooksPath` there to a tracked folder with a hook in it: the export refuses and names the folder.

## Left
- README.md line 33 still names the `publics` key: the release's README pass.
- `.jig/product/systems.json` is the hubnode's: add `export_targets` to the export system's `tests` on trunk.
- The FEATURES row, for the hubnode to add in the trunk checkout.
- Three optional findings from round 4, in the deferred file.
