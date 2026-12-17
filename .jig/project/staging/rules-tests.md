---
id: 01MA29QP5BEEGZ9A4RYDTSBPVB
target: jig
kind: doc
change: new
destination: plugin/templates/jig/process/rules/rules-tests.md
source: another repo's designer / 2026-12-08
after: build-scope-standards.md, rules-code.md
---

# Test rules

## Tests

Failures mean faults, passes mean what matters was tested. This ruleset is what that asks of a system's tests. Which tests belong to which system, and which a change runs, is `rules-systems.md`. How a rule is held, and how one is set aside, is `rules-code.md`.

## A test can be trusted

- **T1** [2] A test is seen to fail before it is trusted: on the code before the change, or on a planted fault. Why: two checks across the repos could never fail. Held by the reviewer, from the handoff's evidence, at review; and by a sample of tests broken on purpose at release (what share is not yet set).
- **T2** [1] A test that blocks does not depend on the clock, the order of the run, the load on the machine or the network. Why: six repos had tests that flipped under load; one repo's tests hold 148 waits. Held by the linter where it can, and by a count of tests that both pass and fail at one commit; at stop and at gate.
- **T3** [1] A test that flips is a fault of the test. It is recorded, fixed in a job of its own, and never rerun until it passes. Why: a rerun hides the fault and teaches the next agent to rerun. Held by the check record; at gate.
- **T4** [1] The one whose work is checked does not weaken the check. A job that changes a test or a check its spec does not name is shown to the reviewer as such. Why: agents asked not to cheat still patch the test. Held by jig, from the diff and the spec; at review.
- **T5** [2] A skip is a marker: it names its condition and its reason, and the reviewer accepts each new one. Why: a skip is a pass nobody looked at. Held as any marker is (`rules-code.md`); at review.

## A test covers what matters

- **T6** [1] Every system has tests, and a change runs the tests of the systems it touches and of those that depend on them. Why: a test that does not run guards nothing. Held by the hook and `jig next`; at commit and at stop.
- **T7** [1] What no check can see is named on the system's page with how it is tested instead: on the device, on the other platform, by the owner's hand. Why: four hardware faults passed every gate in one repo. Held by `jig release` when exposure rises, and listed by `jig survey`; at release.
- **T8** [3] A fix for a fault adds the test that would have caught it. Why: 49 of 500 jobs were named as fixes, and a fault with no test returns. Held by the reviewer; at review.
- **T9** [3] A test checks what the code does through its public face, and checks the result, not which calls were made. Why: tests tied to the inside break on every refactor and catch no fault. Held by the reviewer; at review.
- **T10** [3] A stand-in replaces only what is outside the system: a network, a clock, a device. Nothing is faked to make a driver look tested. Why: a faked bus proves the fake. Held by the reviewer; at review.

What a product must always do is an invariant on its system's page, with its why and the test that holds it (`rules-docs.md`). A repo that wants a rule of its own has found something else (`rules-code.md`, A repo has no rules of its own).

## A test costs what it is worth

- **T11** [2] The quick check finishes inside the stop hook's time limit, and the complete check inside the repo's budget. Why: complete checks ran from 87 to 1,959 seconds across the repos. Held by the budget check; at stop and at gate.
- **T12** [2] A test never reads or writes the owner's real data, and never calls a service that costs money or sends anything. Why: one stray run can destroy what cannot be rebuilt. Held by a guard in the test set-up that refuses the real data folder and the network; at stop.
- **T13** [3] Two tests that fail for the same fault are one test too many. Why: agents' extra lines are mostly tests, and each one is run and read forever. Held by the reviewer, at review, and by the prune pass, at release.
- **T14** [2] Test code is formatted, linted and typed as code is. Why: about half the lines in the largest repo are tests. Held by the same tools; at stop.

## The record

- **T15** [1] Every run is recorded: what ran, at which commit, pass or fail, and what did not run. Why: a result nobody can find is not evidence. Held by `jig checked`; at stop and at gate.
- **T16** [3] A test makes its own state. It reads nothing an earlier test registered, committed or left behind, so it passes or fails on its own. Why: a test built on an earlier one's leftovers passes whatever the code does, and a change to the earlier one breaks it. Held by the reviewer; at review.
  Source: the owner, 2026-12-15, in jig's hubnode session, on that session's proposed wording: "add this".
