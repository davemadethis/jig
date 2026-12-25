# Handoff: requirement-sources

Commit: 53fdf2306926754ae994409a97857ebbccadcda6
Date: 2026-12-25
Spec: .jig/project/specs/requirement-sources.md
Id: 01MA26XHVX74TY0XW624X8Q164
Replaces: .jig/process/handoffs/requirement-sources-2026-12-25.md
Deferred: .jig/process/deferred/requirement-sources.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
A spec line binds only as far as the owner's words or a decision say it, and each skill holds its part of that: the drafter gives each Done when item a source and a test and lists every place doing a job by hand; the reviewer asks first whether the design serves the quoted purpose, sends a finding on any other line to the owner as a scope question, and names each blocking finding's class with every site; the worker owns the fix, closes the class and lists each changed existing test with its source; the hubnode puts scope questions to the owner; an instruction that reads two ways is asked back; a decision card reads in plain words. The systems ruleset gives a fact with a writing rule one owning system.

## Done-when evidence
Every item but the checks is skill, template or ruleset text, held by reading it; each line names where it stands.
- Drafter, source and test of each item, counts: `grep -n "its source\|its test\|names the command that gives it" plugin/skills/drafter/SKILL.md`; the template's Done when comment.
- Drafter, Touches holds every file; the search for every place doing a job: `plugin/skills/drafter/SKILL.md`, step 4; the template's Touches comment.
- Reviewer, design first: `grep -n "First, before the code" plugin/skills/reviewer/SKILL.md`, line 56, before question 1.
- Reviewer, scope questions, class, `Suggested fix:`, counts: the same file, What counts (What binds; The class). The places list: question 3. Changed tests: question 12.
- Hubnode, fix message and relays: `plugin/skills/hubnode/SKILL.md`, Assigning a step. Scope questions at every review, and a gap in jig: Rulings.
- Two readings: `grep -n "They read two ways" plugin/skills/decide/SKILL.md plugin/skills/subnode/SKILL.md plugin/skills/hubnode/SKILL.md` finds the case and both pointers.
- Worker, fix design, class, changed tests: `plugin/skills/worker/SKILL.md`, Evidence, Review and Fix. The note template: `NOTE` in `jig.py`.
- Systems ruleset: `plugin/templates/jig/process/rules/rules-systems.md`, Systems.
- Card in plain words: `grep -nE "auth-retry|4f2c1a0|0\.1[34]\.0" plugin/skills/decide/SKILL.md` prints nothing. The hubnode's name-not-id sentence points to The card.
- `claude plugin validate ./plugin`: `Validation passed`. `check.sh` through `jig queue`: exit 0 on 53fdf230, which runs the validation too.
- Smoke sections run: decide, roadmap, grant, help, slash_names, rules, homes, labels, touches, kinds, structure and cheaper_rounds on 53fdf230: 489 PASS, 0 FAIL (`grep -c PASS`, `grep -c FAIL` on the run's output).
- Existing tests or checks changed: none.

## Review
Round 1, review-work main...db74933f: 0 blocking, 4 should-fix, 3 optional; taken: 3 should-fix, 2 optional; deferred: 1; passed on: 1 (the wave block's slug label in `plugin/skills/rig/SKILL.md`, which wave-plan takes, on the hubnode's word).
Round 2, review-change db74933f..2dc03bcb: 0 blocking, 1 should-fix, 1 optional; taken: 1 should-fix, in the second sync's commit; deferred: 1.
Round 3, review-change of the hand-resolved sync 6e5acc0d (`plugin/skills/reviewer/SKILL.md`, two new question 11s, both kept): 0 blocking, no findings.
Round 4, review-change of the hand-resolved sync 53fdf230 (`plugin/skills/drafter/SKILL.md`, step 4: trunk's paragraph with this job's first sentence) and round 2's should-fix: 0 blocking, 2 optional; taken: 1 (this note's stale counts); deferred: 1. It found no added text naming what trunk's merge removed.
The owner's 2026-11-18 quote in the spec's `Interpreted:` line on "no line" was checked by the hubnode against the owner's original message: it matches, less the opening "Okay".

## Fold-in
- [x] docs/commands.md — no change because it lists commands, flags and each skill's description line, and none changed   (7 files)
- [x] docs/data.md — no change because it covers the data rules, which didn't change   (1 file)
- [x] docs/hooks.md — no change because no hook or refusal changed   (1 file)
- [x] docs/jobs.md — no change because its account of review, blocking findings and strikes still holds; the new text is what a finding is, held by the reviewer skill   (4 files)
- [x] docs/metarepos.md — no change because nothing about a metarepo changed   (1 file)
- [x] docs/records.md — no change because it says a blocking finding names the promise it breaks, which still holds   (3 files)
- [x] docs/workflows.md — no change because no step, role or strike changed   (8 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: the note template's comment only. `spec.md` template and `rules-systems.md`: the spec's own items.
- `plugin/templates/jig/process/rules/rules-workflow.md`: one sentence that contradicted the scope question; added to the shares by the hubnode.
- The six `SKILL.md` files: the spec's items. `CHANGELOG.md`: three lines under Changed.
- `tests/smoke.sh`: shared, not changed.

## Test by hand
The spec's three "By hand, the owner's" lines, none run here:
- Review a spec with an `[assumed]` line and a finding resting on it: it comes out as a scope question, and the hubnode's fix message has a Requirements part with sources. Draft a spec for a change to how a repo name is written: it lists every place writing one by hand, with its search, and a finding on a missed place names the class and every site.
- Review a fixture spec whose Done when line goes beyond its own quote, with a diff that breaks that line: a scope question naming the line, with amend or drop offered, no blocking finding, put to the owner by the hubnode. Give a subnode an instruction with a pronoun of two readings: it asks which before it messages the hubnode.
- On the reported case (`tests/smoke.sh` at 4b5a2a09, with privacy-tokens' spec): the review blocks the added setup line as "an existing test changed without a source", and a worker given the failing section reports the failure and adds no setup line.

## Left
Nothing on this job. The three rows in the deferred file wait for the release's retro.
