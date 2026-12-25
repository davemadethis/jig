# Handoff: interoperability-contract-doc

Commit: 984eb1473ca8874a258aa9936db7fd2b84cc708f
Date: 2026-12-25
Spec: .jig/project/specs/interoperability-contract-doc.md
Id: 01MANGK2F5JHADTZT4X45FYZYR
Deferred: .jig/process/deferred/interoperability-contract-doc.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`docs/interoperability.md`: the contract every jig flavor meets, items 1 to 8 of the spec and the one
optional paragraph on the `usher` skill and `usher.json`. A Differences in jig section lists each point
where `plugin/templates/jig/jig.py` falls short of the contract or goes past it. One `CHANGELOG.md` line.

## Done-when evidence
- The page exists, with items 1 to 8, no version line, no hash convention, and no `cites`, `links`,
  wait or `moved-from:` content: read against the spec by the first review, which found all eight. The
  installed jig's page check (`page_problems`) returns `[]` on it.
- The optional `usher` paragraph: under Command surface, worded as Decisions has it.
- The map: R5 keeps `.jig/process/systems.json` on trunk, so the hubnode adds this entry under `systems`
  right after the merge:

```json
"interoperability": {
  "code": [
    "plugin/templates/jig/jig.py",
    "plugin/templates/jig/process/rules/rules-repos.md",
    "plugin/templates/jig/process/rules/rules-staging.md"
  ],
  "depends": ["metarepos", "records"],
  "page": "docs/interoperability.md",
  "tests": ["repos", "staging", "data", "export"]
}
```

  `python3 .jig/jig.py survey` at e3613c78, with that entry in the worktree and since put back: exit 0,
  203 lines, none naming `docs/interoperability.md`, so no stray and no warning. Its one line on the
  job is `branches not merged into trunk -> jobs to adopt`. The later commit, 984eb147, rewords three
  sentences; the page check returns `[]` there too, and survey was not run again.
- `marketing/FEATURES.md`: the row is in, added by the hubnode before the page lands.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at 984eb147: `check exit 0`, no other
  output. `python3 .jig/jig.py queue -- bash tests/smoke.sh page_contract boundary headings` at
  984eb147: `smoke exit 0`, its last line `PASS  isolation: no section wrote jig's user files outside
  its own folder`.
- Sections run: `page_contract`, `boundary` and `headings`. The spec names a `docs` smoke section,
  which doesn't exist; these three hold the rules on pages. The full suite was not run.

## Review
- Round 1, review-work main..8e1897f6: 1 blocking (the page had a repo without a database leave out
  `data.schema`, so no member of a family whose docs-only head has none could commit), fixed. Taken: 1
  should-fix (the whole Differences in jig section, swept against the code), 1 optional (the designer
  keys). The other should-fix, the map entry missing from trunk, is the hubnode's at the merge.
  Deferred: 1.
- Round 2, review-change 8e1897f6..e3613c78: 0 blocking. Taken: 1 should-fix (a head that runs another
  flavor), 1 optional ("decision card"). Deferred: 1.
- Round 3, review-change e3613c78..984eb147: 0 blocking. Deferred: 1.

## Fold-in
- [x] no code changed — nothing to fold in

## Shared files changed
- `CHANGELOG.md`: one line under Unreleased, Added.
- `docs/interoperability.md`: new, this job's own page.

## Test by hand
Read `docs/interoperability.md`, Differences in jig above all: each line there says what jig does today.

## Left
- The map entry above, on trunk, right after the merge.
- The spec's Decisions, item 3, has `data.schema` "present only in a repo that has a database". The page
  follows D1 and the hook instead: a family's head names the schema even with no database of its own.
