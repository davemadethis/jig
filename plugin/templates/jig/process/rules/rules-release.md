# Versioning and release rules

## Versioning

jig repos use `MILESTONE.FEATURE.PATCH`. A version says how much the product changed: what it is, or what it offers the people who use it. "The product" is what the repo makes: the software in a regular repo or a pararepo, and the product definition in a metarepo.

- **X — Milestone (`+1.0.0`).** The product's identity, architecture or core experience changes shape. *Code:* a rewrite of the core engine, a new platform, an overhaul of the interface. *Metarepo:* a product added, merged or retired; a principle reversed; a core model replaced.
- **Y — Feature (`+0.1.0`).** A new capability, or a change in what the product offers or how it is used. *Code:* a new feature set, a redesigned workflow, a new integration. *Metarepo:* a decision accepted or superseded that changes what a product offers; a new product, feature or concept page; a glossary term for a new thing. Rule of thumb: it earns a highlight in the release notes.
- **Z — Polish (`+0.0.1`).** Nothing the product offers changes. *Code:* fixes, small tweaks, copy, dependency bumps, performance, refactors. *Metarepo:* wording, citations, file moves and renames with no change in meaning, a claim moved down to its pararepo with no change in meaning, a name's status, ideas, research marked proposed.

**What others must do doesn't count.** A change a reader has to act on still gets a `**Breaking:**` line saying what to change, but it doesn't raise the level. A repo holding a tag of it reads the change through its cites list (`rules-docs.md`, Cites), whatever the level.

**Choosing the level.** A release takes the highest level of any change in it. The hubnode proposes the level with a one-line reason, and the owner's word releases it.

A repo published to a package registry, whose users expect SemVer, needs a rule of its own; jig has none yet.

### Before 1.0.0

*Only for a repo whose latest release is `0.y.z`. A repo at `1.0.0` or later skips this section.*

Y and Z work as above, and X stays 0. Releasing `1.0.0` is the owner's call that the core is complete and the product is ready for general use. Before that, a change that would be a Milestone is a Y.

## Release

`jig release` runs the repo's own protocol. It waits on a retro first when one is owed (Retro, below). On trunk, with a clean tree and nothing staged but what the roadmap holds, it
runs `.jig/process/scripts/check.sh` where the repo has one, then
`.jig/process/scripts/release.sh <version>`: the build and the version bump, which only the repo knows how to do. It commits the tracked files the script changed,
checks that each glob in `release.artifacts` matched a file, turns `## Unreleased` in
`CHANGELOG.md` into `## vX.Y.Z - YYYY-MM-DD` with an empty one above it, and tags
`vX.Y.Z`. A failure puts the tracked files back and tags nothing. The version is the last tag
bumped by `--patch` (the default), `--feature` or `--milestone` (Versioning); the first is `--version X.Y.Z`, or `--feature` (0.1.0). Before 1.0.0, `--milestone` refuses: `--version 1.0.0` is the owner's call.

In a plain repo, until `release.sh` has steps and `config.json` names its artifacts, the release
refuses and points to `/jig:release`, which asks what the repo builds and ships. A metarepo and
a pararepo release with defaults: steps and artifacts are optional (any that are given still run
and must match), and jig's own checks run before the tag. A metarepo's is that every commit
on trunk since the last release `jig release` made, or, before the first, since the remote's copy
of trunk, came by a merge (`rules-docs.md`, A docs-only repo).

In a repo with a `check.sh` the release refuses until a complete check that ran everything has passed
on the files of trunk's tip (`rules-workflow.md`, Two levels of check): one that carried a test over or
skipped a step isn't one. Trunk's own check is that run when it passed the first time.

In every repo the release refuses while a row of `.jig/product/cites.json` is changed, missing,
behind or not reached, naming each (`rules-docs.md`, Cites).

### Hazards and exposure

A first release, or any once either key is recorded, refuses until the owner and the model have assessed the repo's risk and recorded it in
`.jig/process/config.json`. Nothing asks before then.

- `hazards`: what the product could harm once someone relies on it, a list from private data, credentials, money, legal limits, a physical device, an open network port, deleting what cannot be restored; `[]` once assessed as none.
- `exposure`: who relies on it: the owner, invited people, or the public.

A release whose exposure is above the last release's (the owner's alone, before any) also refuses
until each hazard's gate passes:

- **Private data, credentials, and any release to the public:** the privacy search (`rules-workflow.md`, What a push may hold) finds nothing in trunk's whole history or the release's notes. It looks for the owner's details, session ids and other repos' names, not for keys or passwords, so credentials also take a sign-off. The refusal gives each find's place and kind, never its text; a search that fails, has no `identity.json` or `repos.json` to go by, or runs in a shallow clone refuses too.
- **A repo with a database** (it sets `data` and isn't docs-only), with any hazard or for the public: D24 (`rules-data.md`).
- **Every hazard but private data:** the day the owner signed it off as handled, on or after the last release, in `hazard_signoffs`: `{"money": "2026-01-31"}`.

`--force`, on the owner's word, gets past these hazard gates, never the missing assessment or a cites
row, and the release commit names each hazard skipped. It doesn't cover the search of what the
release's push would send (above): `jig privacy --allow` does.

Before the build, the release searches what its push would send (`rules-workflow.md`, What a push
may hold), and its notes file: `release.notes` in `.jig/process/config.json`, a path with
`{version}` in it, `dist/notes-{version}.md` where none is set. A find refuses the release, and
nothing is tagged. Letting a release through doesn't cover the push that follows it.

After the tag, the release runs `.jig/process/scripts/publish.sh <version> <artifact>…`: what the repo
sends out (a push, a hosted release, a store upload), with the files this run built as paths
from the repo root. While the script still holds its `# TODO: publish steps.` line, the
publish isn't decided yet: jig skips it and prints the push command. A repo that publishes
nothing deletes the line. A publish that fails leaves the tag, which may already be pushed:
jig prints the command to run it again and exits 1. In a private repo that exports, the release
tags and stops before `publish.sh`, for the publisher's export (`rules-export.md`).

## Retro

A release has a retro, `.jig/process/retros/vX.Y.Z.md`, when there is something for it to settle:
a file in `.jig/process/deferred/`, or on a milestone a workaround record. `/jig:retro` writes it from
`.jig/process/templates/retro.md` before `jig release`: a record, never edited after. It names
each deferred file it read in `.jig/process/deferred/` (one per job, written by `jig handoff`,
`rules-handoff.md`), and each finding's outcome on the owner's word, let go with the owner's
reason or staged, named by its item id; in the same commit it deletes the deferred files it settled. It
asks by job about each should-fix finding still in the code, and any optional by which something
private could get out, or work or data be lost. All the rest go in one question that names each:
the owner says which to stage, and one reason may let the others go.

`jig release` refuses while `.jig/process/deferred/` holds a file and no retro exists for the
version, or the retro doesn't name it, naming `/jig:retro`. A milestone (`--milestone`, or
`--version X.0.0`) with a workaround record in `.jig/process/workarounds/` also needs the retro's
`## Workarounds` section: a line for every record, with the owner's word on each, keep (with why)
or stage a fix. With nothing deferred and, on a milestone, no workaround record, the release needs
no retro; one written anyway is held to the same checks. Nothing has to be resolved.
