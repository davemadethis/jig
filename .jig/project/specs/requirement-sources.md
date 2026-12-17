---
id: 01MA26XHVX74TY0XW624X8Q164
kind: spec
target: this
change: new
destination: .jig/project/specs/requirement-sources.md
source: the owner, 2026-12-05, in a repo on jig (jig-?feedback-2026-12-05-assumptions-read-as-scope): "Local disk only is the answer. Trim in the scope."
---
# requirement-sources: every requirement carries where it came from, and only the owner's words and decisions bind

Source: the owner, 2026-12-05, in a repo on jig (jig-?feedback-2026-12-05-assumptions-read-as-scope): "Local disk only is the answer. Trim in the scope."
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-assumptions-read-as-scope.md)
Source: the owner, 2026-12-07, in a repo on jig (jig-?feedback-2026-12-07-unasked-requirements-spin-strikes): "This case another great example of how a spec's writing led to a bug that didn't matter to the user." And: "Dont rely on memory for what jig should do... report it to me and we'll either mark it as feedback to fix jig or you'll just have to adapt to it next time. I dont want your memories making up for jig's blindspots, that wont help jig improve."
Source: a repo on jig / 2026-12-07 (staged as feedback-2026-12-07-unasked-requirements-spin-strikes.md)
Source: the owner, 2026-12-05, in a repo on jig (jig-?feedback-2026-12-05-hub-prescribes-fixes): "Subnodes should be figuring out the solution, the hub's job is to define the problem and any requirements that bound the solution."
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-hub-prescribes-fixes.md)
Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-done-when-without-unit): "A spec's Done-when threshold had no frame or unit, so it could not be checked"
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-done-when-without-unit.md)
Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-givens-name-file-outside-touches): "A spec's Givens may name a file that its Touches does not list"
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-givens-name-file-outside-touches.md)
Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-findings-as-sites-invite-site-fixes): "Findings phrased as a site invite a fix at that site, so the fact stays in several places"
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-findings-as-sites-invite-site-fixes.md)
Source: a repo on jig, 2026-12-05: "Counts written into prose had no derivation, and reviewers' counts propagated unchecked"
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-numbers-in-prose-need-a-command.md)

## Intent
Every requirement in a spec says where it came from, so an `[assumed]` line, a relay, a review prompt's emphasis or a suggested fix never binds like the owner's word. A finding names the spec line and source it rests on; one resting on an assumption is a question for the owner. The worker owns each fix's design, and the drafter's self-check makes Done when testable and Touches complete.

## Done when
**The drafter** (`plugin/skills/drafter/SKILL.md`, the spec template):
- [ ] Each Done-when item names its source: the owner's words, a decision, or the `[assumed]` or `Interpreted:` tag of the line it rests on.
- [ ] Each Done-when item names the command that tests it, or the unit and frame of any number in it.
- [ ] A count written into a spec, a handoff note or a review finding names the command that gives it, and the reviewer skill says to rerun it rather than carry the number forward.
- [ ] Every file the spec says will change, anywhere in it, is in Touches, since `jig consolidate` reads only Touches.

**The reviewer** (`plugin/skills/reviewer/SKILL.md`):
- [ ] A finding names the spec line and source it rests on. One resting on an `[assumed]` or `Interpreted:` line, or on no line, is a scope question for the owner, not blocking, listed apart from the blocking findings in the review's report. A finding that calls something the owner's quotes the owner or a decision.
- [ ] A finding's fix line is "Suggested fix:". A finding that a claim lives in several places names the claim, its home and every site.

**The hubnode and the worker** (`plugin/skills/hubnode/SKILL.md`, `worker/SKILL.md`):
- [ ] The hubnode's fix message gives the finding, its failure scenario and the requirements, each requirement with its source, and labels any shape it gives "suggestion". A relay quotes the owner, and anything added is labelled. A review prompt's emphasis cites only spec lines and decisions.
- [ ] At the second blocking review the hubnode traces each finding to its spec line before the fix goes out, and sends scope questions to the owner.
- [ ] The worker owns each fix's design, takes an unlabelled shape as a suggestion, and says why its fix holds each requirement, naming the test that fails without it.
- [ ] A gap in jig goes to the owner as a feedback report, never into a session's memory, beside `rules-jobs.md`'s line that a bug in jig is reported to the owner.

**Every part.**
- [ ] `claude plugin validate ./plugin` and `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` pass while building.
- [ ] By hand, the owner's: a review of a spec with an `[assumed]` line and a finding resting on it comes out as a scope question, and the hubnode's fix message has a Requirements part with sources.

## Out of scope
- `jig reviewed`'s `--scope` count, its strike rule in `rules-workflow.md`, the reviewer skill's line recording it, and `jig next` naming the owner: `handoff-review-flow`.
- A users page and where it lives (the first report's `.jig/product/users.md`): `promises`, which gives a repo's users and principles their home.
- A command that checks which spec line a Done-when item rests on: no command can tell. The drafter's and reviewer's text hold it.
- The reporting repo's own `prose.sh`: jig ships none; that repo's tool for its own rule.

## Touches
- `plugin/skills/drafter/SKILL.md`, `reviewer/SKILL.md`, `hubnode/SKILL.md`, `worker/SKILL.md`
- `plugin/templates/jig/process/templates/spec.md`


## Alternatives considered
- `jig rules` flagging a Done-when item that rests on a tagged line: dropped, since no command can tell which line an item rests on. [seen: the fix plan's read]
- Weighing findings by a users page first: kept for `promises`, which the owner's promises report places it in. [seen]

## Decisions
- Interpreted: the six reports are one root, nothing carries where a requirement came from, so they are one spec; `jig reviewed`'s count of scope questions moved to `handoff-review-flow`, which owns `cmd_reviewed`.


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
