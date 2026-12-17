---
id: 01MA26XHVX74TY0XW624X8Q164
kind: spec
target: this
change: new
destination: .jig/project/specs/requirement-sources.md
source: the owner, 2026-12-05, in a repo on jig (jig-?feedback-2026-12-05-assumptions-read-as-scope): "Local disk only is the answer. Trim in the scope."
joined-from: 01MA2X4G5J87YGAV1V0P6NV7EM, 01MA2X4GGTKYHY0TKS89ZE7532, 01MA2X4GW6XKEWGNXZG3K8J7X2, 01MA2X4H7VB5D0KBYE7R01XD2X, 01MA2X4HJZR8WD285JXQVX1K9M, 01MA2X4HXWQ7P6WQ48BF431TQZ, 01MA2X4J8W1MBEPEX6SKP1DQ7V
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
Source: the owner, 2026-12-16, in jig's hubnode session, after privacy-tokens took five review rounds to route every repo name, written by hand in about fifty places, through one function: "how can we make sure jig doesn't allow us to build another piece of software like this"

## Intent
Every requirement in a spec says where it came from, so an `[assumed]` line, a relay, a review prompt's emphasis or a suggested fix never binds like the owner's word. A finding names the spec line and source it rests on; one resting on an assumption is a question for the owner. The worker owns each fix's design, and the drafter's self-check makes Done when testable and Touches complete. A job the code does, such as writing a value by a rule, has one writer, named on its owning system's page. A spec that adds or changes such a job lists every other place doing it by hand. A finding names its class, so its fix closes the class and not one site.

## Done when
**The drafter** (`plugin/skills/drafter/SKILL.md`, the spec template):
- [ ] Each Done-when item names its source: the owner's words, a decision, or the `[assumed]` or `Interpreted:` tag of the line it rests on.
- [ ] Each Done-when item names the command that tests it, or the unit and frame of any number in it.
- [ ] A count written into a spec, a handoff note or a review finding names the command that gives it, and the reviewer skill says to rerun it rather than carry the number forward.
- [ ] Every file the spec says will change, anywhere in it, is in Touches, since `jig consolidate` reads only Touches.
- [ ] Step 4's line "A spec that changes what a record is lists each command that reads or writes it, each with a Done when line", and the template's Touches comment that repeats it, widen to every job: a spec that adds or changes what a record is, a value with a rule for how it is written, a fact read, or a rule checked names the function that does it now, starting from the writer its owning system's page names, and lists every other place doing it by hand, found by a search the spec shows, each place with a Done when line. Source: the owner, 2026-12-16, "Keep change 1".

**The reviewer** (`plugin/skills/reviewer/SKILL.md`):
- [ ] A finding names the spec line and source it rests on. One resting on an `[assumed]` or `Interpreted:` line, or on no line, is a scope question for the owner, not blocking, listed apart from the blocking findings in the review's report. A finding that calls something the owner's quotes the owner or a decision.
- [ ] A finding's fix line is "Suggested fix:". Each blocking finding names its class, the rule it breaks in one line ("a claim stated outside its home", "a repo name written without `repo_ref`"). Before reporting, the reviewer searches the whole diff for that class, and the whole repo when the class is the property the diff exists to hold, and lists every site with the search shown. A claim's finding also names its home. Source: the owner, 2026-12-17, "keep change 5".
- [ ] Review-work reads the spec's list of places doing the job (the drafter's step 4) against the diff: a place the diff touches, or the spec's search should have found, that the list misses is a blocking finding against the spec. Source: the owner, 2026-12-16, "Keep change 1".

**The hubnode and the worker** (`plugin/skills/hubnode/SKILL.md`, `worker/SKILL.md`):
- [ ] The hubnode's fix message gives the finding, its class and search, its failure scenario and the requirements, each requirement with its source, and labels any shape it gives "suggestion". A relay quotes the owner, and anything added is labelled. A review prompt's emphasis cites only spec lines and decisions.
- [ ] At the second blocking review the hubnode traces each finding to its spec line before the fix goes out, and sends scope questions to the owner.
- [ ] The worker owns each fix's design, takes an unlabelled shape as a suggestion, and says why its fix holds each requirement, naming the test that fails without it.
- [ ] The worker fixes a finding's class, not its site: its evidence reruns the finding's search and shows it finding nothing. Source: the owner, 2026-12-17, "keep change 5".
- [ ] A gap in jig goes to the owner as a feedback report, never into a session's memory, beside `rules-jobs.md`'s line that a bug in jig is reported to the owner.

**The systems ruleset** (`plugin/templates/jig/process/rules/rules-systems.md`, Systems):
- [ ] One sentence after "Each system owns three things": a fact with a rule for how it is written (a name, an id, a path's layout, an amount) has one owning system, whose code is its only writer and whose page's body names that writer; other systems call it. The page states it under `## Invariants` only once a test or a step of the check script holds it, since review holds no page invariant (`rules-docs.md`, Invariants). Source: the owner, 2026-12-16, "Keep change 2".

**Every part.**
- [ ] `claude plugin validate ./plugin` and `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` pass while building.
- [ ] By hand, the owner's: a review of a spec with an `[assumed]` line and a finding resting on it comes out as a scope question, and the hubnode's fix message has a Requirements part with sources. A spec drafted for a change to how a repo name is written lists every place writing one by hand, with its search, and a review finding on a missed place names the class and every site.

## Out of scope
- `jig reviewed`'s `--scope` count, its strike rule in `rules-workflow.md`, the reviewer skill's line recording it, and `jig next` naming the owner: `handoff-review-flow`.
- A users page and where it lives (the first report's `.jig/product/users.md`): `promises`, which gives a repo's users and principles their home.
- A command that checks which spec line a Done-when item rests on: no command can tell. The drafter's and reviewer's text hold it.
- The reporting repo's own `prose.sh`: jig ships none; that repo's tool for its own rule.
- A value with a writing rule as a type, and tests that start from the forbidden case and scan for a canary: `standards-rulesets` (the rules), `one-way` (jig's repo-name type), `tests-by-module` (jig's canary harness).
- A check that finds a fact's second writer: each repo's own check step, named as the page's holder; jig's is `jig-modules`'.
- An `owns` field in `systems.json` for facts: rejected, below.

## Touches
- `plugin/skills/drafter/SKILL.md`, `reviewer/SKILL.md`, `hubnode/SKILL.md`, `worker/SKILL.md`
- `plugin/templates/jig/process/templates/spec.md`
- `plugin/templates/jig/process/rules/rules-systems.md` (Systems): a ruleset, by the test in `rules-docs.md` (Homes), since it states how every repo's systems are built.


## Alternatives considered
- `jig rules` flagging a Done-when item that rests on a tagged line: dropped, since no command can tell which line an item rests on. [seen: the fix plan's read]
- Weighing findings by a users page first: kept for `promises`, which the owner's promises report places it in. [seen]
- An `owns` field in `systems.json` naming each system's facts: rejected, since that file maps paths jig checks and fact names would be free text nothing checks. [seen: `rules-systems.md`, The map]
- The reviewer as the holder of a page's one-writer invariant: rejected, since `rules-docs.md` (Invariants) says "Review is no holder" and `jig survey` lists an invariant whose holder names review. The page states it in its body, which the drafter reads at step 5 and the reviewer's question 3 (a sibling path doing the same job) already makes a finding. [seen]
- A new spec for these three changes: rejected, since this one already touches every file they change but `rules-systems.md` and holds the reviewer's every-site line they widen. [seen]

## Decisions
- Interpreted: the six reports are one root, nothing carries where a requirement came from, so they are one spec; `jig reviewed`'s count of scope questions moved to `handoff-review-flow`, which owns `cmd_reviewed`.
- The owner, 2026-12-16, on the spec-time search: "Keep change 1". On one owner per fact, as revised to a body sentence with an Invariant only once a check holds it: "Keep change 2".
- The owner, 2026-12-17: "keep change 5, and put 1, 2 and 5 in requirement-sources".
- `handoff-review-flow` is unchanged by change 5: strikes count blocking reviews, not findings, so naming a class changes no count. [seen: the reviewer skill, Then]


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
