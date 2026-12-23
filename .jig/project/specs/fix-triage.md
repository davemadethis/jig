---
id: 01MAHGVD2QRR98FV8KT248FR0X
kind: spec
target: this
change: new
destination: .jig/project/specs/fix-triage.md
source: the owner, jig hubnode session, 2026-12-23
---
# fix-triage: an obvious jig flaw skips the investigator

Source: the owner, 2026-12-23, during a /jig:fix round: "write a spec for jig:fix to decide which feedback reports are simple/obvious and can just get added to an existing spec or go into a simple fix spec because they're a clear jig flaw (jig not working as intended) or if they are actually complicated enough to need an investigator. Ask that drafter to follow that guidance for this round, too."

## Intent
After grouping, `/jig:fix` sorts each group. An obvious jig flaw goes straight into an existing spec or into one simple fix spec for the round. Only a group that needs investigating gets an investigator.

## Done when
- [ ] **The sort, in the drafter's group step.** `/jig:drafter` and `/jig:fix` sort each group once, after grouping, into one of four:
  - **Obvious flaw.** jig doesn't do what its own rules, docs, skills or a command's help say it does. The drafter reproduces it here, or reads the cause in the code at trunk, tagged `[seen]`, and one fix plainly follows from what jig promises. Nothing jig promises changes.
  - **Needs an investigator.** Anything else: the cause isn't seen, more than one fix is plausible, the fix would change what a rule promises, or the report asks for behaviour jig never promised.
  - **Already fixed:** a commit on trunk removed the cause; the drafter names it.
  - **Too specific:** by General?, as today.
  When the drafter isn't sure a group is obvious, it needs an investigator.
- [ ] **Where an obvious flaw goes.** Into an existing spec no job has opened yet, when its Touches already cover the fix: that spec gets the report's `Source:` line and a Done when item. Otherwise into the round's one simple fix spec, `fix-<date>.md`, a Done when item per flaw, each with its report's `Source:` line. Then `jig item join` ends each report into the spec that took it, as an investigator's spec does now.
- [ ] **What the owner sees.** Each group's sort, with its one-line reason, as `/jig:fix` already shows each decision. The owner overrules from there: an obvious flaw the owner doubts goes to an investigator.
- [ ] **One home each.** `/jig:fix` states the four sorts and where each goes. `/jig:drafter`'s group step points to it. `jig flows`' Feedback row names the sort between grouping and investigating, and the derived drawing follows at merge.
- [ ] **Smoke.** `jig flows` prints the sort in the Feedback row (`flows` section).
- [ ] **Docs and records.** `docs/workflows.md` describes the sort. `CHANGELOG.md` Unreleased has a Changed line. `marketing/FEATURES.md` has the row, with its why.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `flows` section pass. The complete suite runs at the gate only.

## Out of scope
- A fix that the sort sends to a spec still builds as a job, with its review and gate, like any other.
- Investigating differently. The investigator's steps stay as they are.

## Touches
- `plugin/skills/fix/SKILL.md`, `plugin/skills/drafter/SKILL.md` (skills: the hubnode's and the drafter's procedures)
- `plugin/templates/jig/jig.py` (the Feedback row of `FLOWS`)
- `tests/smoke.sh` (`flows`)
- `assets/roles-and-flows-light.svg`, `assets/roles-and-flows-dark.svg` (derived at merge)
- `docs/workflows.md`, `CHANGELOG.md`, `marketing/FEATURES.md`

## Alternatives considered
- An investigator for every group, as today — rejected by the owner: a clear flaw costs a session and a spec of its own for a cause anyone reading the code can see. [seen: the owner's words above]
- A spec per obvious flaw — rejected: one simple fix spec per round is one job, one review and one gate. [assumed]
- The hubnode sorting alone — rejected: the drafter has already read every report and the code while grouping. [seen: `/jig:fix` Grouping]

## Decisions
- Interpreted: "a clear jig flaw (jig not working as intended)" is behaviour that contradicts jig's own rules, docs, skills or a command's help, with its cause seen.
- Interpreted: an existing spec takes a flaw only before a job opens on it. An open job takes new scope only by an amendment to its own spec (`/jig:drafter`, Consolidate), so the round's simple fix spec takes it instead.
- Interpreted: the round's fix spec takes a name no spec has yet: `fix-<date>.md`, or `fix-<date>-2.md` and up when a spec already has that name, as a second round on one day would find while the first round's job is open.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
