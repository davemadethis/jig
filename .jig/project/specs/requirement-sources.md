---
id: 01MA26XHVX74TY0XW624X8Q164
kind: spec
target: this
change: new
destination: .jig/project/specs/requirement-sources.md
source: the owner, 2026-12-05, in a repo on jig (jig-?feedback-2026-12-05-assumptions-read-as-scope): "Local disk only is the answer. Trim in the scope."
joined-from: 01MA26XHW3VY1H86XS3JGVWA16, 01MA26XHW4XA37YJN2JM59EH9D, 01MA26XHW49GJX6FCXEQ0J26YD, 01MA26XHW4C3TE8B1QE8MN37JG, 01MAHHGT0GYEVYSFGAB3YVK47H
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
Source: a repo on jig, 2026-12-15 (feedback-2026-12-15-drafter-lines-suspect): "A spec's lines are read as the owner's word, though most are the drafter's". The owner, 2026-12-15, there: "yes, should be asked and drafters lines are suspect especially when they cause blocking or should-fix"
Source: a repo on jig, 2026-12-15 (feedback-2026-12-15-review-spec-design-fit): "The reviewer checks the code against the spec, never the spec against the owner's purpose". The owner, 2026-12-15, there: "does the spec's own design hold up for the owner's purpose? this is essential"
Source: a repo on jig, 2026-12-15 (feedback-2026-12-15-relay-ambiguous-order): "A subnode relays an ambiguous owner instruction with its own guess". The owner, 2026-12-15, there, ranking it: "this one is pretty minor compared to the others"
Source: a repo on jig, 2026-12-15: "A failing test made to pass by changing its setup hides the break it found". The owner, on it: "offer ways to prevent this or catch it".
Source: a repo on jig / 2026-12-15 (staged as feedback-2026-12-15-test-setup-masks-failure.md)
Source: the owner, 2026-12-22, in a session in a folder that is not a jig repo: "never reference numbered or lettered items like rule 11 and R-07 in decision cards, describe what the thing is so that a reader without memory or access to the subject items would be able to understand just from the provided context." (staged as feedback-2026-12-22-decision-cards-plain-words.md)

Build after `worker-chain`

## Amendment, 2026-12-17: only the owner's word binds
The investigator's run on the three 2026-12-15 reports. The owner, 2026-12-17, on the run: "think about the solutions in first principles, not patches".

### Why
1. Why did reviews block workable code? A finding rested on a spec line the drafter wrote, and the review read it as binding as the `Source:` quote.
2. Why did it read as binding? The test for a scope question lists tags (`[assumed]`, `Interpreted:`, no line); a line that cites a quote but says more than it carries no tag.
3. Why can that happen at all? Nothing asks whether a line's cited source says what the line says, or whether the design serves the purpose the quotes state; each hand-off (draft, review, fix message, relay) passes on what the last one wrote.

### Givens
- [seen] The owner, 2026-12-15: drafter's lines are suspect "especially when they cause blocking or should-fix". Holding or approving a spec doesn't make its drafter's lines the owner's.
- [seen] `/jig:decide` (Is it open?): a spec's "Intent is the drafter's wording, not the owner's". `/jig:drafter` step 7 marks only gaps nothing read answers as `Interpreted:`.
- [seen] `/jig:reviewer` questions 1–10 check the diff against the spec. None asks whether the spec's design serves its `Source:` quotes.
- [seen] This spec's reviewer line makes a scope question of a finding on an `[assumed]` or `Interpreted:` line or on no line, and its hubnode line traces findings only "at the second blocking review".
- [seen] This spec's hubnode line says "A relay quotes the owner, and anything added is labelled". `/jig:decide` (Is it open?) keeps a question open when "the words disagree", and has no case for words that read two ways.
- [seen] `handoff-review-flow` counts scope questions (`jig reviewed --scope`), no strike, and `jig next` names the owner while one waits; it restates this spec's tag list as what a scope question is.
- [assumed] The reporters' cases, not reproduced here: a "no hard-coded" tool-name line in Done when that no quote said; an id-prefix line extending a quote about repo names, where line, code and finding all went away on the owner's answer; a relayed reading, flagged, that the receiver acted on. The fix rests on the skill text above, not on these.

### One layer up
- Sibling: the investigator asks "one layer up" of a bug; nothing asks it of a spec line under review. `/jig:decide` (Is it open?) is the one place that tests whether the owner's words settle something: the relay case is its missing bullet, not a new rule.
- Same shape at each hand-off: the drafter's line, the reviewer's finding, the hubnode's fix message and a relay each restate the step before. The test belongs at each, in one sentence: does an owner's quote or decision say this? This spec already holds every one of those sentences, so it is amended, not joined by a new spec.
- The class, not three instances: a scope question is defined by what the line is (said by no owner quote or decision), not by its tag.

### Correction
A line binds only as far as an owner's quote or decision says it. The drafter's source for a line names what says it, not what it serves. The reviewer asks first whether the design serves the purpose the quotes state, and makes every finding on a line no quote or decision says a scope question, with "amend or drop the line" beside "keep it and change the code". The hubnode sends those to the owner at every review, never to the worker. An owner's instruction that reads two ways is asked back in the session where it was said before it is relayed.

## Amendment, 2026-12-17: a changed test needs a source
The investigator's run on the 2026-12-15 test-setup report, on the same word of the owner's.

### Why
For the 2026-12-15 report, a failing test made to pass by changing its setup:
1. Why did a break reach review reported as "fixed"? The worker made a failing smoke case pass by adding a line to its section's setup.
2. Why was changing the test taken as a fix? Nothing says a test's setup and expected values are requirements an earlier spec bound, so changing one needs a source.
3. Why did nothing catch it but a reviewer's reread? No list names the existing tests a branch changed, and the one catch planned for test changes counts passes.

### Givens
- [seen] The reported change is jig's own: 4b5a2a09 added `&& fam metafam meta pa   # an id stays plain inside its family` to an existing section's setup in `tests/smoke.sh`, as a `+` line with no `-` line. fb183aa5 removed it in round 1's fixes.
- [seen] The report: with the line, the section ran 26 pass, 0 fail. Without it, 25 pass, 1 fail ("a held idea the metarepo forwards keeps its meta- id in the pararepo").
- [seen] `plugin/skills/worker/SKILL.md`, Evidence: "Show the output", and nothing on changing an existing test. `plugin/skills/reviewer/SKILL.md`: no question on changed existing tests.
- [seen] The handoff note template's Done-when evidence comment (`NOTE` in `jig.py`) asks for each spec item's command and the sections run. Nothing lists changed tests.
- [seen] `handoff-review-flow`'s test-only route skips the review-change for a test-only commit, and refuses only one that lowers a section's PASS count or removes an assertion. The reported change raised the count and removed nothing, so that route would have taken it with no review.
- [seen] `rules-tests.md` (staged), T4: "A job that changes a test or a check its spec does not name is shown to the reviewer as such." `standards-rulesets` lands a rule with no holder at tier 3, held by the reviewer. No spec writes that reviewer's text.
- [seen] `check-records`' `--rerun` records failed parts passing after a fix that touches only their tests. That records a run. Whether the change was right is review's question, which this answers.

### One layer up
- Siblings: an expected value edited to match new output, and a check loosened to pass (a check script, a linter's settings). Same shape: the claim changes, not the code. T4 names both, "a test or a check".
- The routes that make a test-only fix cheap: `handoff-review-flow`'s test-only route skips review, and `check-records`' `--rerun` skips the full rerun. The first would let the reported change through unreviewed. The second only records a run.
- An existing pattern: `handoff-review-flow`'s doc-page route takes a change with no review when the note lists each changed sentence with the code line it states, and the gate reads those lines. A changed test can be listed with its source the same way.

### Correction
An existing test is a requirement in force. Changing its setup, steps or expected values changes that requirement, so it takes a source like any other: a spec line that changes the behaviour, or the spec or page line the old test misread. The worker lists each change with its source. The reviewer checks the list against the diff. `handoff-review-flow`'s test-only route reads the same list in place of a PASS count. This is a correction: it changes what a changed test is taken to mean, not one smoke section.

## Intent
Every requirement in a spec says where it came from, so an `[assumed]` line, a relay, a review prompt's emphasis or a suggested fix never binds like the owner's word. A finding names the spec line and source it rests on; one resting on an assumption is a question for the owner. The worker owns each fix's design, and the drafter's self-check makes Done when testable and Touches complete. A job the code does, such as writing a value by a rule, has one writer, named on its owning system's page. A spec that adds or changes such a job lists every other place doing it by hand. A finding names its class, so its fix closes the class and not one site. A line binds only as far as an owner's quote or decision says it: the review asks first whether the spec's design serves the purpose its quotes state, a finding on any other line goes to the owner with amending the line as an option, and an owner's instruction that reads two ways is asked back before it is relayed. An existing test or check is a requirement in force: its setup, steps or expected values change only on a source, listed with it, and a failing one is evidence about the code or the spec.

## Done when
**The drafter** (`plugin/skills/drafter/SKILL.md`, the spec template):
- [ ] Each Done-when item names its source: the owner's words, a decision, or the `[assumed]` or `Interpreted:` tag of the line it rests on.
- [ ] The source names what says the line, not what it serves: a Done-when or Intent line that goes beyond the quote it cites, or rules something out no quote does ("no X", "never Y"), rests on an `Interpreted:` line under Decisions. Source: the owner, 2026-12-15, "drafters lines are suspect".
- [ ] Each Done-when item names the command that tests it, or the unit and frame of any number in it.
- [ ] A count written into a spec, a handoff note or a review finding names the command that gives it, and the reviewer skill says to rerun it rather than carry the number forward.
- [ ] Every file the spec says will change, anywhere in it, is in Touches, since `jig consolidate` reads only Touches.
- [ ] Step 4's line "A spec that changes what a record is lists each command that reads or writes it, each with a Done when line", and the template's Touches comment that repeats it, widen to every job: a spec that adds or changes what a record is, a value with a rule for how it is written, a fact read, or a rule checked names the function that does it now, starting from the writer its owning system's page names, and lists every other place doing it by hand, found by a search the spec shows, each place with a Done when line. Source: the owner, 2026-12-16, "Keep change 1".

**The reviewer** (`plugin/skills/reviewer/SKILL.md`):
- [ ] Asked first, before the code: does the spec's design serve the purpose its `Source:` quotes and the owner's Decisions state? A line that works against that purpose, or goes beyond the quote it cites, is reported as a scope question naming the line. Source: the owner, 2026-12-15, "does the spec's own design hold up for the owner's purpose? this is essential".
- [ ] A finding names the spec line and source it rests on. One resting on a line no owner's quote or decision says (an `[assumed]` or `Interpreted:` line, an Intent or Done-when line beyond its quote, or no line), that would otherwise be blocking or should-fix, is a scope question for the owner, not blocking, listed apart from the blocking findings in the review's report, with "amend or drop the line" offered beside "keep the line and change the code". A finding that calls something the owner's quotes the owner or a decision. Source: the owner, 2026-12-15, "drafters lines are suspect especially when they cause blocking or should-fix".
- [ ] A finding's fix line is "Suggested fix:". Each blocking finding names its class, the rule it breaks in one line ("a claim stated outside its home", "a repo name written without `repo_ref`"). Before reporting, the reviewer searches the whole diff for that class, and the whole repo when the class is the property the diff exists to hold, and lists every site with the search shown. A claim's finding also names its home. Source: the owner, 2026-12-17, "keep change 5".
- [ ] Review-work reads the spec's list of places doing the job (the drafter's step 4) against the diff: a place the diff touches, or the spec's search should have found, that the list misses is a blocking finding against the spec. Source: the owner, 2026-12-16, "Keep change 1".
- [ ] Every line of an existing test or check the diff changes, removes, or adds inside an existing case or its setup is on the worker's list of changed tests, with a source that wants that change. One missing, or whose source doesn't want it, is blocking, of the class "an existing test changed without a source". The search for the class is the diff of every test and check file, not the one case. Where a listed change could hide a failure, the narrowest check is that case run with the change undone, against the new code. This is how `rules-tests.md` T4 is held at tier 3. Source: the 2026-12-15 report's correction 3.

**The hubnode and the worker** (`plugin/skills/hubnode/SKILL.md`, `worker/SKILL.md`):
- [ ] The hubnode's fix message gives the finding, its class and search, its failure scenario and the requirements, each requirement with its source, and labels any shape it gives "suggestion". A relay quotes the owner, and anything added is labelled. A review prompt's emphasis cites only spec lines and decisions.
- [ ] At every review the hubnode checks each finding's spec line and source before the fix goes out, and sends each scope question to the owner as a decision card, never to the worker as a fix, with amending or dropping the line among its options. The answer lands in the spec's Decisions, quoted and dated: a dropped or amended line closes the finding, a kept line goes to the worker as a fix. Source: the owner, 2026-12-15, "yes, should be asked".
- [ ] `/jig:decide` (Is it open?) gains the case "They read two ways": owner's words whose readings would have the receiver do different things (whom they mean, which job, what order) leave it open, and are asked back in the session where the owner said them before anything is relayed or acted on; the relay then sends the quote with the owner's answer. `/jig:subnode` (Report back) and the hubnode's relay line point to it. Source: the `Interpreted:` line on relays, under Decisions.
- [ ] The worker owns each fix's design, takes an unlabelled shape as a suggestion, and says why its fix holds each requirement, naming the test that fails without it.
- [ ] The worker fixes a finding's class, not its site: its evidence reruns the finding's search and shows it finding nothing. Source: the owner, 2026-12-17, "keep change 5".
- [ ] The worker skill says a failing existing test or check is evidence that the code or the spec is wrong. Its setup, steps or expected values change only when a spec line changes that behaviour, or a spec or page line shows the old test misread it. Otherwise the worker fixes the code, or asks the hubnode about the spec. The worker's report and the note's Done-when evidence list every existing test or check the branch changes, one line each: `<file> § <case or section>: <what changed> ← <source>`. A test the branch adds needs no line. Source: the 2026-12-15 report's correction 1.
- [ ] The handoff note template's Done-when evidence comment asks for that line for each changed existing test or check, in that shape.
- [ ] A gap in jig goes to the owner as a feedback report, never into a session's memory, beside `rules-jobs.md`'s line that a bug in jig is reported to the owner.

**The systems ruleset** (`plugin/templates/jig/process/rules/rules-systems.md`, Systems):
- [ ] One sentence after "Each system owns three things": a fact with a rule for how it is written (a name, an id, a path's layout, an amount) has one owning system, whose code is its only writer and whose page's body names that writer; other systems call it. The page states it under `## Invariants` only once a test or a step of the check script holds it, since review holds no page invariant (`rules-docs.md`, Invariants). Source: the owner, 2026-12-16, "Keep change 2".

**Every part.**
- [ ] `claude plugin validate ./plugin` and `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` pass while building.
- [ ] By hand, the owner's: a review of a spec with an `[assumed]` line and a finding resting on it comes out as a scope question, and the hubnode's fix message has a Requirements part with sources. A spec drafted for a change to how a repo name is written lists every place writing one by hand, with its search, and a review finding on a missed place names the class and every site.
- [ ] By hand, the owner's, the symptoms gone: a review of a fixture spec whose Done-when line goes beyond its own `Source:` quote, with a diff that breaks that line, reports a scope question naming the line, with amend or drop offered, and no blocking finding on it; the hubnode puts it to the owner as a card, not to the worker. A subnode given an owner's instruction with a pronoun of two readings asks the owner which before it messages the hubnode.
- [ ] `grep` finds, in `plugin/skills/reviewer/SKILL.md`, the design-fit question before the code questions and the amend-or-drop option; in `hubnode/SKILL.md`, scope questions sent at every review as cards; in `decide/SKILL.md`, the "read two ways" case; in `subnode/SKILL.md`, its pointer.
- [ ] By hand, the owner's, on the reported case (`tests/smoke.sh` at 4b5a2a09, with privacy-tokens' spec): a review under the new reviewer text returns a blocking finding of the class "an existing test changed without a source" for the added `fam metafam meta pa` setup line. A worker under the new worker text, given that section failing 25 pass, 1 fail without the line, reports the failure against the code or the spec and adds no setup line. That is the fix firing, and the report's symptom gone.
- [ ] `/jig:decide`, The card: a block's name, its What, Why and How, and its options say what the decision is about in plain words, so a reader with no memory of the conversation and no access to its files can answer from the card alone. Nothing is named by an id, code, number, letter, section, slug, hash or version label alone, and an id appears only in the command or file that acts on the reply. The text fallback carries the same line. The skill's examples hold no slug, hash or version standing alone: today "auth-retry, gated; the check passed on 4f2c1a0" and "since 0.13.0" (`grep`).
- [ ] The hubnode skill's name-not-id sentence points to that line.

## Out of scope
- `jig reviewed`'s `--scope` count, its strike rule in `rules-workflow.md`, the reviewer skill's line recording it, and `jig next` naming the owner: `handoff-review-flow`.
- A users page and where it lives (the first report's `.jig/product/users.md`): `promises`, which gives a repo's users and principles their home.
- A command that checks which spec line a Done-when item rests on: no command can tell. The drafter's and reviewer's text hold it.
- The reporting repo's own `prose.sh`: jig ships none; that repo's tool for its own rule.
- A value with a writing rule as a type, and tests that start from the forbidden case and scan for a canary: `standards-rulesets` (the rules), `one-way` (jig's repo-name type), `tests-by-module` (jig's canary harness).
- A check that finds a fact's second writer: each repo's own check step, named as the page's holder; jig's is `jig-modules`'.
- An `owns` field in `systems.json` for facts: rejected, below.
- The test-only route that skips a review-change for a test change: `handoff-review-flow`, which reads the worker's list of changed tests from this spec.
- `jig` listing changed tests from the diff: it can't tell a line added inside an existing case from a new case, and the reported change was such a line. The list is the worker's, checked against the diff by the reviewer.
- Tests a branch adds: they make no earlier claim to hide.

## Touches
- `plugin/skills/drafter/SKILL.md`, `reviewer/SKILL.md`, `hubnode/SKILL.md`, `worker/SKILL.md`, `subnode/SKILL.md`, `decide/SKILL.md`
- `plugin/templates/jig/process/templates/spec.md`
- `plugin/templates/jig/jig.py`: only the handoff note template's Done-when evidence comment (`NOTE`)
- `plugin/templates/jig/process/rules/rules-systems.md` (Systems): a ruleset, by the test in `rules-docs.md` (Homes), since it states how every repo's systems are built.
- `plugin/templates/jig/process/rules/rules-workflow.md` (Contracts): the sentence on a finding the spec never names, which would otherwise contradict the skills.


## Alternatives considered
- `jig rules` flagging a Done-when item that rests on a tagged line: dropped, since no command can tell which line an item rests on. [seen: the fix plan's read]
- Weighing findings by a users page first: kept for `promises`, which the owner's promises report places it in. [seen]
- An `owns` field in `systems.json` naming each system's facts: rejected, since that file maps paths jig checks and fact names would be free text nothing checks. [seen: `rules-systems.md`, The map]
- The reviewer as the holder of a page's one-writer invariant: rejected, since `rules-docs.md` (Invariants) says "Review is no holder" and `jig survey` lists an invariant whose holder names review. The page states it in its body, which the drafter reads at step 5 and the reviewer's question 3 (a sibling path doing the same job) already makes a finding. [seen]
- A new spec for these three changes: rejected, since this one already touches every file they change but `rules-systems.md` and holds the reviewer's every-site line they widen. [seen]
- Marking every spec line with its source (the 2026-12-15 reports): rejected, since Done-when items already name theirs here and Intent is one or two sentences; the reviewer tests the lines findings rest on. [seen: this spec's drafter lines, the template]
- The owner approving each line at drafting instead of at the finding: rejected, since the owner's words put the suspicion where lines "cause blocking or should-fix". [seen: the 2026-12-15 quote]
- Ranking a finding on a drafter's line lower (should-fix) instead of a scope question: rejected, since the code would still change to meet a line the owner never asked for; the question is whether the line stands. [assumed: the reporter's id-prefix case, not reproduced]
- Relaying with the guess flagged, as this spec's "anything added is labelled" allows: rejected for words that read two ways, since the receiver acts on the reading before the flag is answered. [assumed: the reporter's case, not reproduced]
- A new rule for relays: rejected, since `/jig:decide` (Is it open?) is where every role tests whether the owner's words settle a question; two readings is one more case there. [seen]
- For changed tests: the hook refuses any change to an existing test — rejected because tests change rightly when a spec changes behaviour — this reason is [seen] (the report's alternatives; the narrow-gate report in `handoff-review-flow`).
- For changed tests: `jig handoff` lists each changed existing test case from the diff (the report's option 2) — rejected because a diff can't tell a line added inside an existing case from a new case, and the reported change was exactly that — this reason is [seen] (4b5a2a09's diff).
- For changed tests: `handoff-review-flow`'s PASS-count catch as the holder — rejected because the reported change raised the count from 25 to 26 and removed nothing — this reason is [seen] (the report's givens).
- For changed tests: the reviewer reruns every changed existing test without its change (the report's option 3 as written) — rejected as a standing step because a reviewer reruns no check the builder showed and runs only the narrowest a finding needs — this reason is [seen] (the reviewer skill). It is the check for a doubted line.
- For changed tests: a new spec, or waiting for `rules-tests.md` T4 — rejected because this spec already touches the worker and reviewer skills, and T4 lands with no reviewer text — this reason is [seen] (`standards-rulesets`, Intent).

## Decisions
- Interpreted: the six reports are one root, nothing carries where a requirement came from, so they are one spec; `jig reviewed`'s count of scope questions moved to `handoff-review-flow`, which owns `cmd_reviewed`.
- The owner, 2026-12-16, on the spec-time search: "Keep change 1". On one owner per fact, as revised to a body sentence with an Invariant only once a check holds it: "Keep change 2".
- The owner, 2026-12-17: "keep change 5, and put 1, 2 and 5 in requirement-sources".
- `handoff-review-flow` is unchanged by change 5: strikes count blocking reviews, not findings, so naming a class changes no count. [seen: the reviewer skill, Then]
- Answered: scope questions go to the owner at every review, not only "at the second blocking review" as this spec's hubnode line said: that line was the drafter's, no quote set the count, and a scope question raised at the first review would otherwise go to the worker as a fix, the 2026-12-15 symptom. The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- Answered: a should-fix finding on a line no quote says is a scope question too, as the owner's "blocking or should-fix" says; an optional one stays a note. The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- Interpreted: an owner's instruction that reads two ways is asked back before it is relayed, the 2026-12-15 relay report's own correction; the owner's words there only rank it "pretty minor" and say nothing of the fix.
- Interpreted: a test's setup and expected values are requirements an earlier spec bound, so the 2026-12-15 report joins this spec. One rule here, the source list, which `handoff-review-flow`'s test-only route reads, not a second rule there.
- Interpreted: the report's corrections 1 and 3 are taken, as it recommends, and 2 is the worker's list in their place. The owner asked for "ways to prevent this or catch it" and picked none.
- Interpreted: "check" stands beside "test" (a check script, a linter's settings), as `rules-tests.md` T4 says "a test or a check". The report named tests only.
- Interpreted: since `worker-chain`, a worker reads its own reviewer's findings, so the worker checks each finding's spec line and source before it fixes anything, and sends each scope question to the hubnode at every review. The hubnode checks the line again and puts it to the owner. The worker writes the owner's answer in the spec's Decisions, since the spec is on the job's branch. The recorded blocking count stays as the reviewer gave it, so a worker can't clear its own review.
- Interpreted: the hubnode's fix message is what it sends where the host has no subagents, or with a ruling. Its text is written for anything the hubnode sends a subnode, in one place.
- Interpreted: "as a decision card" is asked once under `/jig:decide`, with the card's plain words and options; the card is drawn only when the owner calls `/jig:decide`, which that skill rules and the `decide` smoke section holds.
- Interpreted: a finding resting on a promise, a ruleset's rule or a reviewer question that says blocking binds as a decision does. Without that, the reviewer's own blocking questions (a deferral in prose, a page line about process, a changed test) would all become scope questions.
- Interpreted: `jig consolidate` is gone, so the drafter's Touches line gives the reason that stands today, that `jig open` reads only Touches.
- Interpreted: a page's `## Invariants` now holds pointers to `promises.md`, so the systems ruleset says the fact becomes an invariant only once a test or a check step holds it, pointing to `rules-docs.md` (Promises).
- Interpreted: `rules-tests.md` is still staged, so the reviewer's changed-test question stands on its own and doesn't cite T4. The class example naming `repo_ref` is written generically, as `plugin/` names no repo's own code.
- Interpreted: "or no line" means a finding that asks for behavior no line asks for. A defect in what the diff itself does (a crash, lost data, a regression) is an ordinary finding, fixed with no question. The hubnode ruled it from the owner's words: 2026-12-15, "drafters lines are suspect especially when they cause blocking or should-fix", which is about lines that exist; and 2026-11-18, "dont just try to stick to the rules or whatever. Does the rule need to change or does the system need to adapt to the rule? Solve the problem, be pragmatic, keep it simple."
- Interpreted: the builder's list of changed tests reaches the reviewer in the report its brief carries, since the handoff note is written after the review.


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
