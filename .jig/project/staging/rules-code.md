---
id: 01MA29QP5AA0BYG2AA45CXKRDA
target: jig
kind: doc
change: new
destination: plugin/templates/jig/process/rules/rules-code.md
source: another repo's designer / 2026-12-08
after: build-scope-standards.md
---

# Code rules

## Code

How a repo divides into systems is `rules-systems.md`. This ruleset is how a system's code is written and how every rule about it is held. Tests are `rules-tests.md`; pages are `rules-docs.md`.

## How a rule is held

A rule here or in `rules-tests.md` is one line with five parts: its ID, its tier, the rule with its reason, what holds it, and when that runs.

- **Tier 1, never.** No exception, and nothing can silence it.
- **Tier 2, must unless marked.** It blocks, unless the line carries a marker naming the rule and a reason.
- **Tier 3, should.** Nothing blocks; the reviewer may raise it. A rule held only by prose is tier 3.

"When" names one or more of five points: commit (the hook), stop (the quick check), review, gate (the complete check), release. A tier 3 rule runs at review.

## Deviations and objections

- A marker names the rule and gives a reason. A tool's own marker counts when it does both.
- A marker that silences nothing fails the check. Each tool's own report of unused markers is switched on.
- The reviewer accepts or refuses each new marker. `jig release` shows the owner how many were added since the last release.
- An objection says the check is wrong, not the code. The job continues under a flag, its handoff shows the flag, and the check is fixed or retired in a job of its own.

## Tools

- **C1** [1] Each language in a repo names its formatter, linter and type check in the repo's config, or says "none" and why. Why: four of nine code repos had none on any language. Held by the hook when a commit adds a language, and listed by `jig survey`; at commit.
- **C2** [2] The named tools run in the quick check, and a warning is an error. Why: one repo ran its linter only at the gate and another never ran its formatter. Held by the quick check; at stop.
- **C3** [2] A step of the check that cannot run fails, and says how to get what it lacks. A step marked optional, with a reason, may be skipped, and a run that skipped it is recorded as not complete. Why: two repos skipped a step when a tool was missing and passed. Held by the hook, which reads the check script, and listed by `jig survey`; at commit.
- **C4** [1] A check that checks nothing is never a pass. A repo with nothing to check says so once, with its reason. Why: four repos ran the empty template, which exits 0. Held by jig wherever it reads a check's result; at stop, gate and release.
- **C5** [3] A failing step says what failed and how to fix it, and hides none of its output. Why: an agent can act only on what it is shown. Held by the reviewer; at review.

Defaults, used unless the repo's config names another:

| Language | Lint | Format | Types |
|---|---|---|---|
| Python | ruff | ruff | one type checker |
| JavaScript, TypeScript | oxlint or eslint | a formatter | `tsc` |
| Rust | clippy | `cargo fmt` | the compiler |
| C | warnings as errors | clang-format | the compiler |
| Shell | shellcheck | | |

## Writing code

- **C6** [2] Layout is the formatter's. No rule restates it. Why: a rule a tool holds needs no reader. Held by the formatter; at stop.
- **C7** [3] Names follow the language's custom and the repo's glossary. Why: consistency beats any one choice. Held by the reviewer; at review.
- **C8** [3] Comments explain why. A comment restating the code is a naming failure: rename instead. No comment cites a spec, a rule, a job or a review. Why: thirteen of sixteen repos already said so, and a citation rots when the record moves. Held by the reviewer; at review.
- **C9** [2] An expected failure is handled where it can be; a programmer's error fails loudly. No handler catches everything and goes on. Why: one server held 78 such handlers, each under a marker for a rule that was never switched on. Held by the linter; at stop.
- **C10** [2] No unused code, import or dependency. Why: agent-written code grows and is rarely cut. Held by the linter; at stop.
- **C11** [2] A job adds no dependency its spec does not name. Why: agents invent package names, and each dependency is a standing cost. Held by the hook: a changed manifest or lock file is one the job's spec names; at commit.
- **C12** [1] No secret is committed. Why: history cannot be recalled once pushed. Held by the hook; at commit.
- **C13** [3] No optimisation without a measurement. Why: unmeasured speed-ups cost clarity and often gain nothing. Held by the reviewer; at review.
- **C14** [2] No source file grows past the repo's budget. Why: nothing in sixteen repos caps size, and five have a source file over 1,600 lines. Held by the budget check; at stop.
- **C15** [3] A system's `depends` names every system its code imports or calls (`rules-systems.md`). Why: jig chooses which tests a change runs from that map, so a name left out skips a test and nothing says so. Held by the reviewer; at review.

Already held elsewhere, and not restated: a job changes only its own files (R3); a workaround is marked and recorded (R7).

## A repo has no rules of its own

Every rule is here, in `rules-tests.md`, or in a metarepo for what its family shares. A repo that wants a rule of its own has found one of these instead:

- **A promise the product makes.** It is an invariant on the system's page, with its why and the test that holds it (`rules-docs.md`).
- **A design that lets the wrong thing be written.** Fix the design, so the wrong thing cannot be written: hide the function, narrow the type, move the code behind one door.
- **The same job done in several places.** Give it one home.
- **Something already impossible elsewhere.** The check is redundant. Remove it.
- **A workaround.** Mark and record it (R7), with what ends it.
- **A fact with no reason on record.** Find the reason or drop the fact.
- **A choice that may be wrong.** It goes to the owner.
- **A fact jig needs from the repo.** It goes in the repo's config or its map, and the rule that reads it is here: its tools, its budgets, its hazards, what each system depends on.

## Budgets

A budget is a number recorded in the repo that only the owner raises. A job that would push past it fails its check. Every repo starts with three:

- **Check time:** seconds the complete check may take.
- **Loaded lines:** lines every session reads before it starts.
- **Largest file:** lines in the largest source file.

Each is first set to what the repo measures today, so nothing fails on day one and nothing grows unseen.

Before each release, and before its final check, every repo, jig's own included, runs a prune pass: it removes dead code, merges tests that prove the same thing, retires rules whose reason is gone, and brings every budget back under its number.

## Hazards and exposure

Before a repo's first release, the owner and the model assess its risk together and record two facts in its config.

- **Hazards:** what the product could harm once someone relies on it. Any of: private data, credentials, money, legal limits, a physical device, an open network port, deleting what cannot be restored.
- **Exposure:** who relies on it today. One of: the owner, invited people, the public.

`jig release` refuses a first release until both are recorded. From then on a hazard switches on its rules, and the assessment lists what the code already written owes them:

- **C16** [2] (any hazard) Outside input is parsed once, at the edge, into types that cannot hold a bad value. Why: a bad value stopped at the edge is one fault, and one that travels is many. Held by the type check; at stop.
- **C17** [2] (private data, credentials) A secret has one store and is never logged, returned or written elsewhere. Why: a secret that leaks once cannot be taken back. Held by a test; at gate.
- **C18** [2] (private data, money) A stored shape changes only through a migration. Why: a shape changed in place strands what is already stored. Held by a test; at gate.
- **C19** [2] (an open port, credentials) Every call that leaves the process has a time limit. Why: a call with no limit hangs the product when the other side does. Held by the linter; at stop.

Exposure rises only at a release, by the owner's word. `jig release` then lists what the repo's hazards owe before others rely on it, and refuses until each is met or the owner waives it by name: each hazard rule's check in place and passing, the complete check run on each platform the product ships to, and what no check can see run by hand.

## Platforms

What is particular to a language or a board is a skill, loaded when the work touches it, and not part of this ruleset.
