---
id: 01MAMFV4SC7P1CSD4NFVW0SC1H
target: jig
kind: spec
change: new
destination: .jig/project/specs/tests-rewrite.md
source: the owner / 2026-12-24
after: tests-by-module, review-to-cut
---

# tests-rewrite: once the cuts have landed, jig's tests are rewritten, module by module

Source: the owner, 2026-12-23: "I'd say we should find a solid pausing point after all the other rework that is planned and then do exactly this: rewrite *all* the tests". The owner, 2026-12-24: "tests-by-module was supposed to split tests up by module not rewrite them, I thin it would be safer to split and organize them first, then rewrite them in a separate job, but they *could* be combined such that they're rewritten after the module split. what do you think?" The trim session (the session that wrote these specs) advised a separate job. Asked whether to stage that separate job, to build after the cuts from `review-to-cut` land: "Yes, stage it"

Build after `tests-by-module`
Build after `review-to-cut`

## Intent

jig's tests are rewritten, one module's file at a time, after the code they test has stopped moving. The split into files per module is already done by then (`tests-by-module`), and so are the cuts the owner approved from `review-to-cut`. Each module's tests then say what that module must do. The handoff note reports the suite's size and time before and after; no target is set.

## Givens

- `[seen]` `tests/smoke.sh` was 13,596 lines on 2026-12-23, against 23,976 in `jig.py`.
- `[seen]` About 109 smoke cases in 17 sections match the exact wording of survey's output, so a change of wording there breaks tests that were not about wording.
- `[seen]` `tests-by-module` splits the suite into one file per module and moves each case onto a stock setup, changing what no case asserts. It also adds a check that no test compares against a literal copy of a value `jig.py` defines.
- `[seen]` Seven smoke cases hard-coded a layout number and broke when another job raised it, surfacing only after three merges (`tests-by-module.md`, Decisions).
- `[assumed]` "exactly this" in the owner's first quote is read as pointing at the words after its colon. It was the third answer in a numbered reply to the trim session; what the third point said is not on record, so nothing here rests on it. If it set a method for the rewrite, that is the owner's to add when this is resolved.
- `[assumed]` The specs that cut code from jig each remove or shrink smoke sections as they go, so the suite this job meets is smaller than today's.

## Decisions

The owner, each quoted:

- "rewrite *all* the tests" (2026-12-23)
- At "a solid pausing point after all the other rework that is planned" (2026-12-23)
- Split first, rewrite separately: "it would be safer to split and organize them first, then rewrite them in a separate job" (2026-12-24)

Filled in by the trim session:

- `Interpreted:` It builds after the specs staged from `review-to-cut` have merged, so no test is rewritten for code about to go. Those specs do not exist until that job ends, so this file stays staged until then: the hubnode resolves it once `review-to-cut`'s report is in, and adds a `Build after` line for each cut spec the owner approved.
- `Interpreted:` "after all the other rework that is planned" is met through those waits: `review-to-cut` is last in the build scope and itself waits on the modules, the test split and the specs that rework the parts it traces.
- `Interpreted:` One module's test file is rewritten per commit, so a failure names its module. The module's code is not changed in that commit. If a rewritten test fails against unchanged code, the test is wrong or the code has a bug: the worker says which. A bug becomes its own staged spec, never a fix slipped into this job, and its test is kept and marked as expected to fail, naming that spec, so the suite passes and the mark comes off when the fix lands.
- `Interpreted:` Before a module's file is rewritten, the worker lists what the old file proved, a line per behaviour. After, every line on that list is either proved by a new test or marked dropped with a reason. The owner reads the dropped lines at handoff. This list is how the rewrite is shown to have lost nothing by accident.
- `Interpreted:` A rewritten test asserts on what the code did: an exit code, a file's content, a refusal and what it names. It matches output wording only where the wording is the thing promised, such as a refusal that must name a key.
- `Interpreted:` No target for the suite's size is set here. The handoff note gives lines and seconds before and after, per module.
- `Interpreted:` "all" covers the shared harness and the stock setups as well as each module's file. If the work proves too large for one job, the owner says how to split it when this is resolved.

## Done when

- [ ] The handoff note lists each spec staged from `review-to-cut`'s report as merged or dropped before this job's first commit.
- [ ] Every module's test file has been rewritten, each in its own commit that changes no file of `jig.py`'s source, and the shared harness in a commit of its own.
- [ ] For each module, the handoff note has the list of what the old file proved, with each line marked proved by a named new test or dropped with its reason.
- [ ] For each module, the note lists every test that compares against output text, with why that wording is promised; the reviewer reads the list against the test files.
- [ ] The complete suite passes, with each test marked as expected to fail named in the note beside its bug spec; and the note gives the suite's lines and seconds before and after, in total and per module.
- [ ] The checks `tests-by-module` added still pass: the canary scan and the constants lint.
- [ ] Every bug a rewritten test exposed is a staged spec of its own, named in the note.

## Out of scope

- Splitting the tests by module, stock setups, the canary scan and the constants lint: `tests-by-module`.
- Changing any behaviour of jig. A test that shows a bug is reported, and the fix is another job's.
- `Interpreted:` tests of other repos, and new kinds of testing (property tests, fuzzing, coverage targets).

## Touches

- `tests/` (every module's test file, the shared harness, the stock setups' builders)
- jig's `systems.json` only if a test file is renamed

## Alternatives considered

- One job that splits and then rewrites: the owner floated it ("they *could* be combined such that they're rewritten after the module split") and called the separate job "safer"; asked whether to stage a separate spec, he said "Yes, stage it". Reason is [seen].
- Rewrite straight after the split, before the cuts from `review-to-cut`: rejected because tests would be rewritten for code that is about to be cut, and the owner's word for when is "after all the other rework that is planned". Reason is [seen].
- Rewrite all modules in one commit: rejected because a failure could then be any module's. Reason is [assumed].

## Roles
<!-- filled by jig staging resolve -->
