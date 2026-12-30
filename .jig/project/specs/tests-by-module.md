---
id: 01MA26XHVY18VE22S2SJJ8FQCN
kind: spec
target: this
change: new
destination: .jig/project/specs/tests-by-module.md
source: the owner, jig hubnode session, 2026-11-30 (staged as tests-by-module.md)
joined-from: 01MA2X4AHB6YRPXA5B118D814D
---
# tests-by-module: jig's tests split by system, run on stock setups

Source: the owner, jig hubnode session, 2026-11-30 (staged as tests-by-module.md)

Source: the owner, 2026-11-30, in jig's hubnode session: "would it also help to break smoke.sh up into more parts? I doubt its necessary to run the whole thing for every test, there are probably relevant parts that might break", and "Smoke could maybe match also." On setups: "stock setups could be updated after jobs or perhaps once per release based on what the jobs changed since last release. Jobs could still create their own missing parts of a fixture when the stock didn't have what it needed, built once instead of each round." Split from the staged `systems-and-modules` spec: job 4 of 5.
Source: the owner, 2026-11-28, in jig's hubnode session (jig-?feedback-jig-2026-11-28-touched-sections-miss-path-wide-change): "A change that rewrites paths across the repo gets "touched sections" evidence that leaves most of the suite unrun"
Source: jig's hubnode session / 2026-11-28 (staged as feedback-jig-2026-11-28-touched-sections-miss-path-wide-change.md)
Source: a repo on jig, 2026-11-26 (jig-?feedback-2026-11-26-proportional-checks), issue 3: "Builders don't run the tests that guard the whole schema and its tables"
Source: a repo on jig / 2026-11-26 (staged as feedback-2026-11-26-proportional-checks.md)
Source: the owner, 2026-12-16, in jig's hubnode session, after privacy-tokens took five review rounds to route every repo name, written by hand in about fifty places, through one function: "how can we make sure jig doesn't allow us to build another piece of software like this". On hostile tests: "Keep change 4".
Source: the owner, 2026-12-24 (staged as tests-by-module-after-second-trim.md, `01MAMFJC8HT1HZ223C24N1KYWK`), on `jig-modules` and this spec: "could we already update it for what we've done so far?" Then: "Sounds like we can stage those, get the hubnode to settle them, so that thread can settle".

Build after `jig-modules`
Build after `check-records`

## Intent
jig's tests are one file per system. A change runs its systems' tests, and each test starts from a stock setup copied in, not rebuilt every time.

## Done when
- [ ] `tests/smoke.sh` is split into one test file per system with a folder in `src/jig/` (27), and one for firmware, whose cases test its skills and templates. A section that covers several systems goes whole to the one it mainly tests. Each file is listed under its system's tests in jig's `systems.json`. They still run through `jig queue`, `--list` names them, and a system's test file runs alone. Each case moves to its system's file and onto a stock setup, and no case changes what it asserts.
- [ ] No one list names the sections of more than one test file: each file lists its own, one a line, and `--list` reads them all.
- [ ] The list `jig next` and `jig gate` name for a job's diff (`check-records` builds it) names test files here, no longer sections of one file (smoke).
- [ ] Every test file here runs the whole built `jig.py`, so a change to any system can break any of them. `systems.json` says so once, with `"tests_run_all": true` at its top, and in such a repo every part reaches every system in `check-records`' hash. What this repo gains is the shorter list at a gate and a faster suite, not reuse across a code change (smoke: with the key, a change in a system a part doesn't depend on forces that part to run).
- [ ] The worker skill already says to run the tests `jig next` names for the change. That sentence still holds, and this job adds none.
- [ ] Common setups are stock setups, kept under `.git/jig/setups/`:
  - an initialized repo;
  - a docs-only head and two members that name it (`family-declaration`);
  - a repo with an open job;
  - two unrelated repos, one citing a file in the other (`cites-list`).

  A test copies a stock setup in. A setup with worktrees is rebuilt, or its paths rewritten, since worktrees store absolute paths.
- [ ] Each stock setup's repos carry unique canary names (`canary-<random>`). A family is the repos naming the same head, and that head, whose config's `family` key is its name (`family-declaration`): outside the head-and-members setup, a stock setup's repos name no head and are no head. A test that needs a family copies in the head-and-members setup, and the handoff note lists each test that had to (`rules-tests.md`'s rule on testing the forbidden case, from standards-rulesets).
- [ ] At the end of each test file's run, the harness scans every repo the file made, its commits, branch names and staged files, for a canary repo's plain name written in a repo outside its family (one that is not the canary's head, does not name the same head, and is not named as head by the canary), and fails the file naming the repo, the path and the line (smoke: a test that commits a plain canary name into an outside repo fails its file; one that writes its token passes).
- [ ] A stock setup is rebuilt once per release, or after a job that changed the modules that build it.
- [ ] The complete suite's time is reported before and after, from `jig checked`'s seconds. It drops.
- [ ] A test never hard-codes a value `jig.py` defines (the layout stamp, a version, a counter's next number): it reads the value from the code. A check in `check.sh` refuses a test line that compares against a literal equal to one of `jig.py`'s named constants, naming the constant. Every test file passes it (smoke).
- [ ] `marketing/FEATURES.md` has a row for stock setups, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The gate runs the tests the change touches, and the complete suite runs once per batch.

## Out of scope
- Another repo's tests: `standards-rulesets`, a spec in this repo's specs folder, sets their standard in `rules-tests.md`.
- Rewriting the tests: a separate job after this one, the staged `tests-rewrite.md`.
- The skills' rewrite: job 5, `skills-point-only`, right after this one.

## Touches
- `tests/` (split by system; stock setups)
- `plugin/templates/jig/jig.py` (the systems map's `tests_run_all` key and the parts' hash), through its modules
- `plugin/templates/jig/process/rules/rules-systems.md`, `docs/systems.md`
- `.jig/process/scripts/check.sh` (the constants lint)
- jig's `systems.json` (each system's tests)
- `AGENTS.md` (Commands: smoke)
- `marketing/FEATURES.md`

## Alternatives considered
- Build the setups once per run: improved on by the owner, to stock setups refreshed per release or after a job. [seen]

## Decisions
- The owner, 2026-12-16: "Keep change 4", tests that start from the forbidden case and scan for a canary; jig's harness and stock setups hold it here.
- The owner, 2026-12-01, on over-checking, "yes, write them all": this job takes the constants lint. Seen 2026-12-01: seven smoke cases hard-coded the layout stamp (16 or 17) and broke when records-and-ledgers raised it, surfacing only after three batch-gated merges.
- The owner, 2026-11-30, on the order: after `jig-modules`, whose modules the tests follow.
- The owner, 2026-12-24: "tests-by-module was supposed to split tests up by module not rewrite them, I thin it would be safer to split and organize them first, then rewrite them in a separate job". This job splits and moves; it rewrites no case.
- Interpreted: a fourth stock setup, two unrelated repos where one cites a file in the other, since cites, waits and the links report all need two repos and would each rebuild one.
- Interpreted: the staged `rules-code-and-tests.md` was one of three the owner dropped on 2026-12-24 ("drop all three"), as answered by `standards-rulesets`, which sets the standard for another repo's tests.
- Interpreted: the proportional-checks report's issue 3 (tests that guard a whole schema) is answered by the list that follows `depends`: a system every other one depends on puts every test file on the list. A repo's own schema tests are that repo's map, under `rules-tests.md`.
- The owner, 2026-12-30, leaving this in the build wave while the check work goes ahead of it: "I think we can leave this in the build wave". `check-records` is built first, and takes the item on which tests a change runs.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": a test file per system, since a system now holds several modules; no skill sentence; the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
