# Handoff: usher-skill

Commit: d8609097279566b5565f0007768ed0619cbda40d
Date: 2026-12-25
Spec: .jig/project/specs/usher-skill.md
Id: 01MANGK5ZK9J78Y4Q5D6437Z49
Deferred: .jig/process/deferred/usher-skill.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`/jig:usher`, an owner-only skill that sets up a repo's optional modules from the owner's own
template repo, one module at a time. It reads the template and the secrets command from
`usher.json`, beside the repos list. No line of `jig.py` changed.

## Done-when evidence
- The skill exists, user-only, with no angle brackets in its description: smoke `staging`, both cases PASS.
- `jig.py` untouched: `git diff main...HEAD --stat` names neither copy.
- `usher.json`'s place, first run, later runs and unknown keys; a yes per command and nothing piped
  into a shell; no secret value, `.env` ignored first, names only without a secrets command; the
  40-line pointer: in the skill's text. Not run against a real `template.md`.
- PostgreSQL only, after asking: in the skill's text. In a throwaway repo, `jig survey` with
  `data.schema` committed reports the missing step, and with the step uncommented it doesn't.
  Survey reads the committed config, so with `data` uncommitted it reports nothing either way;
  the skill says so.
- The user-only list and the vendor test: smoke `staging` and `help` PASS. A planted vendor name and
  a planted secrets command are both found.
- `docs/commands.md` (line and row), `/jig:help` and `CHANGELOG.md` have their entries; the
  `marketing/FEATURES.md` row is on trunk, added by the hubnode.
- Sections run on d8609097 through `jig queue`: `check.sh` rc=0, smoke `staging` rc=0, smoke `help` rc=0.
- Not run: the full suite, and the other sections `jig next` names for the commands system.

## Review
Round 1, review-work 84a53633..23df2b40: 0 blocking. taken: 3 should-fix, 2 optional; deferred: 0.
Its scope question, a data module that isn't PostgreSQL, went to the owner, who answered
"turn the check on for PostgreSQL only, after asking"; the amended spec says so and it is built.
Round 2, review-change 23df2b40..d8609097: 0 blocking. taken: 0 should-fix, 0 optional; deferred: 3.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: the skill has its line and its inventory row   (2 files)

## Shared files changed
- `plugin/skills/help/SKILL.md`: names the new skill, as the help check requires.
- `tests/smoke.sh`: both user-only lists gain `usher`; the vendor test is new.
- `CHANGELOG.md`: one line under Unreleased.
- `docs/commands.md`: the skill's line and inventory row.

## Test by hand
Type `/jig:usher` in a new jig repo with a small template repo: it asks once for the template, lists
the modules, and shows each command before running it. Type it again: it goes straight to the modules.

## Left
Nothing beyond the deferred rows.
