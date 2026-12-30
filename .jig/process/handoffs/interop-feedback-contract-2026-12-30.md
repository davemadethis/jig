# Handoff: interop-feedback-contract

Commit: fd000c48519dad3a234f576ed45633ff73e1506c
Date: 2026-12-30
Spec: .jig/project/specs/interop-feedback-contract.md
Id: 01MANGK3E2QP1S1JEZE2RHKE8N
Deferred: .jig/process/deferred/interop-feedback-contract.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
One contract for reporting a bug in a flavor's own tool: a Feedback section in `docs/interoperability.md`.
`/jig:feedback` follows it in a repo on another flavor and takes `--target <reponame>`. A target with no
staging folder no longer stops a report: it waits in `feedback/`. `read_staged` refuses a report with no
`<flavor>_version` key. `/jig:fix` takes only the reports whose `target:` is jig.

## Done-when evidence
- Feedback section: `docs/interoperability.md` § Feedback, and its bullet in Differences in jig.
- `/jig:feedback`: `plugin/skills/feedback/SKILL.md`, read by both reviews; no command was run on it.
- `jig staging check`: "PASS  feedback: staging check passes a report with from:, target: and any flavor's version key, and names the one that is missing".
- Fallback listed: "PASS  feedback: the fallback folder beside repos.json is listed" and "PASS  feedback: a report for a repo that isn't registered is listed there too, naming its target".
- `marketing/FEATURES.md`: open. The file is gitignored; the row's text went to the hubnode with the handoff message.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` on fd000c48: rc 0, no output.
- Sections run: `staging feedback waiting entries` on 1a3399bd, rc 0, 198 PASS, 0 FAIL; `staging feedback help` on 49da99a2, rc 0, 135 PASS, 0 FAIL (`grep -c '^PASS'` on each run's output). fd000c48 changes one sentence of a skill and one spec line after that, and no smoke was rerun for it. The other sections and the complete suite were not run.
- `tests/smoke.sh` § waiting: the fixture report gains `jig_version: abc123` ← spec, Done when 3 and Decisions, Where the smoke cases are
- `tests/smoke.sh` § entries: the fixture report gains `jig_version: abc123` ← the same

## Review
- Round 1, review-work main...1a3399bd: 0 blocking, 4 should-fix, 2 optional; taken: 3 should-fix, 2 optional; the fourth, the `marketing/FEATURES.md` row, is the hubnode's to write.
- Round 2, review-change 1a3399bd..fd000c48: 0 blocking, 1 should-fix (the same row), 1 optional; deferred: 1.

## Fold-in
- [x] docs/commands.md — updated: the `/jig:feedback` line and its row   (1 file)
- [x] docs/interoperability.md — updated: Feedback, and Differences in jig   (1 file)
- [x] docs/items.md — no change because the item kinds and the keys its table lists are as they were; a report's own keys, `from` and the version, are in `rules-staging.md`   (1 file)
- [x] docs/staging.md — no change because the page doesn't describe tool reports or their header   (4 files)

## Shared files changed
- `docs/interoperability.md`, `docs/commands.md`, `plugin/skills/feedback/SKILL.md`, `rules-staging.md`: the contract and jig's side of it.
- `src/jig/items/attachments.py` and the built `plugin/templates/jig/jig.py`: the version-key check.
- `plugin/skills/stage/SKILL.md`: the keys a report carries. `plugin/skills/fix/SKILL.md`: which reports it takes.
- `tests/smoke.sh`, `CHANGELOG.md`: two new cases, two fixtures, one line under Unreleased.

## Test by hand
In a repo on another flavor, type `/jig:feedback`: the report should name that flavor's repo as its target, and `git status` there should not change.

## Left
The `marketing/FEATURES.md` row, on main.
