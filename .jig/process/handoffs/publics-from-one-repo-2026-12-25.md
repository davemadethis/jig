# Handoff: publics-from-one-repo

Commit: 371ba28eecf79ac7a25389c820bace5e38d2c0b9
Date: 2026-12-25
Spec: .jig/project/specs/publics-from-one-repo.md
Id: 01MAK94HG5M1W0Y5SD62249C00
Deferred: .jig/process/deferred/publics-from-one-repo.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
A public's classification in `.jig/process/export.json` may name `root`, a folder of the private repo that becomes the public's top level. Files outside it are private for that public with no line; inside it default-deny holds. A release that leaves a public's tree as its last export wrote it gives that public no commit and no tag, and `jig export --check` passes for it.

- `Interpreted:` a `root` holding no tracked file is refused at commit and at export. The spec doesn't name it. The reviewer reproduced a renamed folder passing the hook and the next export committing the deletion of every file in the public. `rules-export.md` states it beside the other root refusals.
- The globs, `allow`'s too, name each file by its path in the private repo, and so does a find. A `public` glob that also matches files outside `root` is not refused: the root narrows it (the hubnode's ruling).
- `cmd_release` is in the spec's Touches and needed no change: it names each public's export, and the export says when a public is unchanged.

## Done-when evidence
Run on 371ba28e through the queue: `.jig/process/scripts/check.sh` exited 0; `bash tests/smoke.sh export` exited 0, 52 PASS, no FAIL. The cases, each a PASS line:

- Each public gets its own folder: "with root, each public gets its folder's files at its top level and nothing of the other's".
- An unclassified new file: "a new file under one public's root is refused until that public classifies it, and the other needs no line".
- Same or nested roots: "two publics whose root folders are the same, or one inside the other, are refused at commit, naming both".
- An unchanged public: "a release that changed one public's files writes that one alone, says the other is unchanged, and --check passes for both".
- Each public's `check`: "one public's failing check refuses its export alone"; the first public's `check` passes only in its own tree.
- No `root`: every older `export` case passes with no line of it changed.
- `rules-export.md` states `root` (The classification) and the unchanged-public rule (The export).
- Test sections run: `export`. The full suite was not run; it is the checker's.
- Changed tests: none. The job only adds cases at the end of the `export` section.

## Review
Round 1, review-work 84a53633...e390537f: 0 blocking. taken: 1 should-fix (a `root` holding no tracked file), 1 optional (the changelog line under Changed); deferred: 2
Round 2, review-change e390537f..43aa8196, read as the whole diff: 0 blocking. taken: 1 should-fix (the `**Breaking:**` mark), 1 optional (the `publish.sh` clause in the rules); deferred: 0
Round 3, review-change 43aa8196..371ba28e, read as the whole diff: 0 blocking. taken: 0; deferred: 2

Round 3 was needed because the first smoke run stopped in this job's own new helper, and fixing it changed the reviewed commit.
Round 1's scope question, whether two roots may nest, was settled by the hubnode: the spec's line and the code stay.

## Fold-in
- [x] docs/commands.md — updated   (2 files)
- [x] docs/data.md — no change because it describes nothing about an export or a public that this job changed   (1 file)
- [x] docs/hooks.md — updated   (1 file)
- [x] docs/jobs.md — no change because it describes nothing about an export or a public that this job changed   (1 file)
- [x] docs/metarepos.md — no change because it describes nothing about an export or a public that this job changed   (1 file)
- [x] docs/records.md — no change because it describes nothing about an export or a public that this job changed   (1 file)
- [x] docs/workflows.md — updated   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: the export functions only.
- `plugin/templates/jig/process/rules/rules-export.md`: `root` and the unchanged-public rule.
- `plugin/skills/publisher/SKILL.md`: what the publisher does and reports when a public is unchanged.
- `tests/smoke.sh`: nine cases at the end of `sec_export`.
- `CHANGELOG.md`: one line under Added and one under Changed, both in Unreleased.
- `docs/commands.md`, `docs/workflows.md`, `docs/hooks.md`, `docs/glossary.md` (common): the same two facts where each describes the export.

## Test by hand
Nothing needed: the smoke cases run the whole cycle in throwaway repos.

## Left
Nothing.
