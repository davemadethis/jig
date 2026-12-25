---
id: 01MAK94J72464ZXFS9RVWDACD5
target: jig
kind: spec
change: new
destination: .jig/project/specs/coordinator-reads-heads.md
source: the owner / 2026-12-23
after: links-report.md
---
# coordinator-reads-heads: a coordinator finds its family from who names the same head, gives each member a subnode to represent it, and reads the links report

Source: the owner, 2026-12-23: "And so a coordinator knows whos in the family so each member gets it's own coordinator subnode to represent it." Told that second trim changes what a coordinator reads and that no spec has a coordinator start a subnode per member: "update the spec accordingly, if it's already done then write a new spec to fix it". The coordinator skill is already built, so this is the new spec.

Build after `links-report`

## Intent

The coordinator skill works after second trim. It finds a family's members without a member list or a family type, gives each member a subnode that represents it, chooses how to settle a change from what the family is, and starts from the links report's facts.

## Givens

- `[seen]` `plugin/skills/coordinator/SKILL.md` (149 lines) tells a coordinator to find its family with `jig repos` ("each repo with your family name") and `jig family` ("the `type`, the head, each member with its `kind` and `visibility`, and the unreached").
- `[seen]` Its section "How you work, by the family's type" has one way of working for each of `mono`, `poly` and `meso`.
- `[seen]` `family-declaration.md` removes the family name from the machine's registry, the member list, `type` and `kind`. `family-machinery-goes.md` removes `jig family`. `links-report.md` adds `jig links`.
- `[seen]` The coordinator is a skill; `jig.py` has no code for it.
- `[seen]` The owner's worry, the same day: "I still think it could have hidden blockers stopping work without coordinators involved."

## Decisions

- The owner, 2026-12-23: "a coordinator knows whos in the family so each member gets it's own coordinator subnode to represent it."
- The owner, 2026-12-23: "update the spec accordingly, if it's already done then write a new spec to fix it"
- `Interpreted:` A coordinator's family is the repos on the machine whose `head` names the same repo, and that repo, as `jig repos` prints them. The family's name is the head's `family`. A member that is not on the machine is unknown to the coordinator, and the skill says so in place of the "unreached" list. With the head itself not on the machine, the family's name and whether it is docs-only cannot be read: the coordinator says which repo is missing and settles nothing for that family.
- The owner, 2026-12-24: "a subnode per member that talks with the member's hubnode"
- `Interpreted:` A family's coordinator starts one subnode for each member on the machine, kept for that member across changes as the family's coordinator is kept for the family. A member's subnode reads that member's trunk, roadmap, board and links fresh, gives the member's position in a settlement, and is the one that talks with that member's hubnode. The member's hubnode still does everything in the member's repo; the subnode builds and commits nothing. Starting these sessions is the owner's to allow, as any session start is.
- `Interpreted:` A change that crosses families stays the coordinator repo's hubnode's, settled with each family's coordinator, as today. Within one family, how a change is settled follows from one fact, read fresh at each start, and no type:
  - The head is docs-only: the settlement is one staged `decisions` item in the head, as for a mono family today.
  - The head holds code: each member's part lands in that member as its own staged item, as for a poly family today.
- `Interpreted:` A public written by an export is no member, gets no subnode and runs no session; its private repo speaks for it.
- `Interpreted:` "Facts first" starts from what `jig links --all` prints, run in the head. `links-report.md` reaches every repo on the machine that names the same head, so one run covers the family. The coordinator computes none of it itself.
- `Interpreted:` The coordinator's standing duty, which the report cannot do: say which blocker is first, whether a wait is still real, and which wait should exist that nobody wrote.

## Done when

- [ ] A plain search of `plugin/skills/coordinator/SKILL.md` finds none of `jig family`, `mono`, `poly`, `meso`, and the skill reads no `type` or `kind` key.
- [ ] The skill's "Your family" section reads the family from `jig repos` and each member's `head`, and says what it does when the head, or a member, is not on the machine.
- [ ] The skill has a section on member subnodes: one per member on the machine, what each reads, that it talks with its member's hubnode, and that it builds nothing.
- [ ] Within a family the skill's way of settling is chosen by whether the head is docs-only, with the two cases above; a change crossing families is the hubnode's.
- [ ] The skill states the coordinator's standing duty in one place: which blocker is first, whether a wait is still real, and which wait is missing.
- [ ] "Facts first" names `jig links --all` as where the cross-repo facts come from.
- [ ] `rules-repos.md`, `rules-jobs.md` and `rules-workflow.md`, and the `hubnode`, `subnode`, `introduce` and `help` skills, name no family type where they speak of a coordinator.
- [ ] The skill is no more than 20 lines longer than it is today (149 lines), the member subnodes being new.

## Out of scope

- Any code in `jig.py`: the coordinator stays a skill.
- Introductions and where they are kept: unchanged.

## Touches

- `plugin/skills/coordinator/SKILL.md`
- `plugin/skills/hubnode/SKILL.md`, `plugin/skills/subnode/SKILL.md`, `plugin/skills/introduce/SKILL.md`, `plugin/skills/help/SKILL.md` (where they describe a coordinator's family)
- `plugin/templates/jig/process/rules/rules-repos.md`, `rules-jobs.md`, `rules-workflow.md`
- `marketing/FEATURES.md`

## Alternatives considered

- Give the coordinator its own list of each family's members: rejected because the owner settled that no member list is kept anywhere and a family is whoever names the head. Reason is [seen].
- Leave the skill until it fails: rejected because after second trim its first step runs a command that no longer exists. Reason is [seen].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
