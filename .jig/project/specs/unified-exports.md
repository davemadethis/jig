---
id: 01MANGK3Y7XZ65SE80M2E4SKBZ
target: jig
kind: spec
change: new
destination: .jig/project/specs/unified-exports.md
source: the owner / 2026-12-22
after: interoperability-contract-doc.md
---
# unified-exports: one `.jig/product/exports.json` that is the export list, for public and private targets, selected by system or path, scanned for leaks and built standalone

Source:
- The owner, 2026-12-22: approved a single exports file at `<dir>/product/exports.json` for every flavor, with a `visibility` of `public` or `private`, selection by `systems` or `paths`, a standalone check, forbidden patterns, and private-target exports.
- The owner, 2026-12-23/24, in the Second Trim session: "the metarepo/pararepo relationship goes; and meso and poly go; keep visibility and one list of export targets".
- The owner, 2026-12-23/24, in the Second Trim session: "I dont think we need it, we have git" (no fallback read of the old file).
- The coordinator's decision panel, 2026-12-24 (a button selection, not typed words), `exports-layers-selector`: "Defer layers selector for now (Recommended)".
- The owner, 2026-12-24: "2. I did rule on those three, challenge them if you'd like, I'm open to your opinion". This confirms the owner ruled on the export list leaving config; it is not the wording of the ruling.
- `Interpreted:` That `members` goes with meso, and that `exports.json` replaces config `publics` as the one list, are the coordinator's briefs reading the first quote; the owner's typed words say "one list of export targets" and not where it lives.

Build after `family-declaration`
Build after `publics-from-one-repo`

Build after `interoperability-contract-doc`

Build after `jig-modules`

## Intent

A private repo exports through `.jig/process/export.json`, a default-deny classification by file glob (`rules-export.md`), keyed by the public it writes. Make that one file in the product folder that also covers a private target, lets the repo select by system as well as by glob, adds forbidden patterns, and is the one list of the repo's export targets. Public exports behave as they do now, with `root` from `publics-from-one-repo.md` carried through.

## Givens

- `[seen]` `.jig/process/export.json` keys each public by its registry name, with `public` and `private` globs (every tracked file in exactly one), an `allow` map of path globs to the kinds of finding they may hold, and `check`, "the command that builds and tests the public on its own" (`rules-export.md:27–48`, `:44`). `jig export` builds the tree from a tag, cuts `private` spans, scans every file's text and name, runs `check` in a bare copy outside both checkouts, and commits to the public's clone without pushing (`rules-export.md:54–72`); `jig export --check` compares the clone to the tag (`:74`).
- `[seen]` `family-declaration.md` (queued) removes `meso`, `poly` and `members`, keeps `visibility`, and keeps `publics` in config as "the one list of export targets" while leaving where the list lives to this spec (`family-declaration.md:46,64`).
- `[seen]` `publics-from-one-repo.md` (queued) gives a classification an optional `root` folder, written at the public's top level, with `root` folders never equal or nested (`publics-from-one-repo.md:31–33`).
- `[seen]` The scan asks "from the public's side": the public's family plain, every other repo as its token (`rules-export.md:65–67`).
- `[seen]` `jig update` converts nothing; a layout change is a hand step its check lists (the owner, 2026-12-10: migrations are done by hand), and the Second Trim reads no old location (A7).
- `[seen]` `.jig/product/` holds product truth and `systems.json` is there; `rules-export.md` is 94 lines.

## Decisions

- `Interpreted:` **The file.** `.jig/product/exports.json` is `{"exports": {"<name>": {…}}}`, one entry per export target; its entries are the repo's one export list, and the config's `publics` list is removed when this lands (the commit hook refuses it, naming `exports.json`). A private repo that has an entry exports; the push refusal to a remote anyone can read stays, keyed on the file having an entry. Each entry has:
  - `target`: the receiving repo's name in the machine's list.
  - `visibility`: `"public"` or `"private"`; it must equal the target's own `visibility` in its config, and a target with no config is `public`. A mismatch refuses the export, so nothing private is written into a public clone.
  - `root` (optional): a folder of this repo, as `publics-from-one-repo.md` defines. When set, `systems` and `paths` must lie under it; the hook refuses an entry whose selection reaches outside it, naming the glob. **Every tracked file outside `root` is implicitly private for that entry, with no exclusion listed**, so a repo of several products lists no other product's files; inside `root` default-deny holds, and a tracked file there that is neither selected nor excluded is still refused.
  - `systems`: system names, whose `code` and `page` globs are added to `paths`. `paths`: globs. `private`: globs kept out. The default-deny rule is unchanged: the commit hook refuses a tracked file that is neither selected nor excluded.
  - `allow`: as today. `standalone_check`: the command that builds and tests the export on its own (what `check` was). `forbid_patterns`: regular expressions that refuse the export when a selected file's text matches.
  - No `layers` selector: a layer's membership changes without any export being edited, which would make a new system public by default. It can be added once layers have shipped and the owner asks for it.
- `Interpreted:` **Public entries are as today**, with the scan, the bare-copy check, the single commit and `jig export --check` unchanged, and `root` as `publics-from-one-repo.md` says.
- `Interpreted:` **Private targets.** An entry with `visibility: "private"` names a registered private repo. With no meso relationship left, nothing in the family rules refuses it: the visibility match above is the guard. The scan asks from the target's side, so a repo in the target's family may be named plainly and any other repo only as its token. The private repo's own push rules do not change.
- **What a private export leaves alone.** The owner, 2026-12-29, on the hubnode's recommendation: "Take all your picks". An export into a private repo never writes, replaces or removes anything under the target's `.jig/`, nor its `AGENTS.md`: both are the target's own. It replaces every other tracked file, so a private target is a repo that exists to receive the export.
- `Interpreted:` **Forbidden patterns never echo.** A refusal reports the file, the line and the pattern's index, never the matched text.
- `Interpreted:` **`jig export --check --json`** prints `{"exports": [{"name", "visibility", "target", "ok", "findings": [{"file", "line", "rule"}]}]}`, where `rule` names the kind of finding and never contains its text. The exit code is 0 only when every entry is `ok`.
- `Interpreted:` **When the standalone check runs.** `jig export` runs it every time, in a bare copy. `jig gate` runs it only for an export whose selected inputs changed since its last recorded pass, through `jig queue` and the one bounded-run helper; never in the quick `check.sh`. Where `system-check.md` has landed, its input hash is the record's key.
- `Interpreted:` **No old file is read.** `.jig/process/export.json` is not read, converted or mapped. `jig update`'s check lists one still there as a leftover, with the hand step: write `exports.json` (a `public` list becomes `paths`, `check` becomes `standalone_check`, the key becomes `target`, add `visibility`) and delete the old file in one trunk commit. A repo holding both is refused, naming both.
- `Interpreted:` **Where the rules go.** `rules-export.md` states the schema, `root` and the private-target rule and ends no longer than it began (it loses the meso text); `rules-repos.md` shrinks with `family-declaration.md`. The export code follows the file-length ladder in `code-and-test-holders.md`.

## As built

- `Interpreted:` **Gate cases and the bounded run.** There is no `gate` smoke section, so the gate's cases are in `export`. No shared bounded-run helper exists, so a standalone check has no time limit, as in `jig export` before this.
- `Interpreted:` **Where the gate runs it.** `reviews` can't call `export`, which depends on it, so `jig gate` runs the check from `commands`, in the gate's checkout, after the gate's own checks pass. No system gains a `depends`.
- `Interpreted:` **The rules' length.** `rules-export.md` was 101 lines when this began, its meso text already gone, so it ends at 101 or fewer.
- `Interpreted:` **A leftover `publics`.** `jig init` stops writing the key. One that lists a repo stops every push, release and export until the hand step is done. An empty one is refused only by a commit that changes the config.
- `Interpreted:` **A public's config.** The interoperability contract lets a public carry none, so the export writes none and the next export removes the one there, with the folders that empties. The session-start line that read it goes too: the public's `AGENTS.md` says it.
- `Interpreted:` **Entries.** Each target has one entry, and none may name this repo. A glob is outside `root` when a tracked file it matches is. A private target must be on its trunk branch. The hook compares `visibility` only when the target is on this machine; the export always does.
- **A private target's hooks on the export's commit.** The owner, 2026-12-30, asked "Let an export into a private repo skip jig's own commit checks there?": "Skip only jig's". For the export's commit into a private target, only the hooks jig installed are skipped, since they would refuse the deletion of its changelog, or code its map doesn't claim. Each other hook runs, a jig hook's `<hook>.local` included, and a refusal from one stops the export and leaves the target as it was, with no commit and no tag. Push-time hooks stay on, and a public's hooks run as before.
- `Interpreted:` **A private target's own hooks kept among its files** (`core.hooksPath` on a folder of the checkout, as husky sets it) can't run on the export's commit, since the export takes away the files they need. None is skipped: the export refuses, naming the folder, until the hooks move to `.git/hooks` or the setting goes.
- `Interpreted:` **A file the target ignores** is never replaced: the export refuses, naming it. So it does for one above or below a path it writes.
- `Interpreted:` **Forbidden patterns** match the text as it goes out, after private spans are cut. They refuse alone, before the scan and the standalone check, since either could print the line, in `jig gate` too. The place in the list counts from 0.
- `Interpreted:` **`--check --json`** also runs the scan and the patterns, takes this repo's newest release tag when none is named, gives line 0 for a whole file, and only reads: it leaves the publisher's checkout.
- `Interpreted:` **Older tags.** A release tag from before `exports.json` can't be exported or checked again.

## Done when

- [ ] The hook validates `.jig/product/exports.json`: an unknown key, a bad `visibility`, a `systems` name not in the map, an invalid pattern, a selection outside `root`, a `visibility` that differs from the target's, and a `publics` key left in config are each refused, naming the key (smoke).
- [ ] With `root` set, a tracked file outside `root` is private for that entry with no line listing it, and a tracked file inside `root` that is neither selected nor excluded is refused (smoke).
- [ ] A public entry exports exactly as before, including the scan, the bare-copy check and `--check` (the `export` smoke cases pass with the new file).
- [ ] A `systems` selection exports the same files as the globs it compiles to, and `root` re-roots as `publics-from-one-repo.md` says (smoke).
- [ ] A private-target entry exports to a registered private repo with the scan run from the target's side; the same entry aimed at a public repo is refused; a target with no config counts as public (smoke).
- [ ] An export into a private target that holds a board, a spec, a config and its own `AGENTS.md` leaves each byte for byte as it was, and replaces or removes the other tracked files as a public export does (smoke).
- [ ] In a private target `jig init` set up, the export commits past jig's own hooks. A `pre-commit.local` there, and a hook in a target with no jig hooks, each run, and a refusal from one leaves the target with no new commit, no tag and no change (smoke).
- [ ] A selected file matching a forbidden pattern refuses the export and no output names the matched text (smoke, with a canary string).
- [ ] `jig export --check --json` has the shape above and exits 0 only when all are `ok` (smoke).
- [ ] `jig gate` runs a changed export's standalone check through the queue and skips an unchanged one (smoke).
- [ ] A leftover `.jig/process/export.json` is listed by `jig update`'s check and `jig survey` with the hand step and is not read; a repo holding both files is refused (smoke).
- [ ] `rules-export.md` ends no longer than it began; `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `export`, `repos`, `survey`, `update` and `gate` smoke sections pass while building.

## Out of scope

- Pushing, publishing or tagging an export: the owner's, as now.
- Selecting by layer (see Decisions) and several private repos feeding one public.
- Another flavor's export tooling: each follows the contract in `interop-growth-contract.md`.
- Release attachments and heavy artifacts.

## Touches

- `jig`'s export commands and hook (its own module, per the ladder in `code-and-test-holders.md`), the registry reader, `update`'s check, `cmd_gate`, `cmd_survey`
- `plugin/templates/jig/process/rules/rules-export.md`
- `plugin/skills/publisher/SKILL.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`export`, `repos`, `survey`, `update`, `gate`)

## Alternatives considered

- `Interpreted:` **Keep the list in config as `publics` and the file as the classification.** Rejected. The owner, 2026-12-23/24: "keep visibility and one list of export targets".
- `Interpreted:` **Read the old file for one release.** Rejected: git holds the history; `update`'s check lists what is left.
- `Interpreted:` **Select by layer now.** Rejected: default-deny safety (see Decisions).

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
