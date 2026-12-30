---
id: 01MA26XHVYCDRDSEF0X2CDVJ30
kind: spec
target: this
change: new
destination: .jig/project/specs/standards-rulesets.md
source: the owner, 2026-11-30, in jig's hubnode session (jig-?rules-code-and-tests): "Since docs has it's own page, code and tests should too. Right now we have no standard for code and tests. We can leave those blank for now, but I'll make it a point to define those also." Then: "stage a document to create rules-code and rules-tests".
---
# standards-rulesets: jig's rulesets for code, tests and formats, each rule at the tier its holder makes true

Source: the owner, 2026-11-30, in jig's hubnode session (jig-?rules-code-and-tests): "Since docs has it's own page, code and tests should too. Right now we have no standard for code and tests. We can leave those blank for now, but I'll make it a point to define those also." Then: "stage a document to create rules-code and rules-tests".
Source: jig's hubnode session / 2026-11-30 (staged as rules-code-and-tests.md)
Source: a design session, 2026-12-08 (jig-?rules-code, jig-?rules-tests), the rulesets the owner asked for. The owner, 2026-12-05, on their shape: "Yes to 1-7" (three tiers, five parts to a rule on one line, a rule held only by prose at tier 3, an unused marker failing its check); comments: "Pick "why"."; the default tools: "approved"; rules held by jig and by a metarepo: "jig and metarepo yes"; the prune pass: "I agree to prune before each release, it should be before the final check/test in case it broke something."; hazards: "I like hazards and exposure. I dont think it has to be done at day one. I'd say before the first release, the owner needs to do a risk assessment and fill those out with the model."
Source: a chat session, 2026-12-09 (jig-?rules-formats, jig-?formats-from-scratch), asked for by the owner: "the second table, as a built-in standard for future repos made with jig"
Source: the owner, 2026-12-08, on the roadmap change staged with them (jig-?build-scope-standards): "yep stage those, too. Put them at the end of the scope to build 1.0.0"
Source: the owner, 2026-12-16, in jig's hubnode session, after privacy-tokens took five review rounds to route every repo name, written by hand in about fifty places, through one function: "how can we make sure jig doesn't allow us to build another piece of software like this"

Build after `hubnode-guardrails`

## Intent
jig ships `rules-code.md`, `rules-tests.md` and `rules-formats.md` beside `rules-docs.md`, so every repo has one standard for its code, its tests and its file formats. Each rule's tier is what is true the day it lands: a rule whose holder jig doesn't have yet is tier 3, held by the reviewer, as the rulesets themselves say of a rule held only by prose.

## Done when
- [ ] `plugin/templates/jig/process/rules/rules-code.md`, `rules-tests.md` and `rules-formats.md` land from the staged docs, each rule one line of five parts (id, tier, the rule with `Why:`, holder, when), and reach a repo through `jig init` and `jig update`'s refresh.
- [ ] A rule keeps tier 1 or 2 only where its holder exists when this job merges: C3 and C4 (`empty-check`; C4's staged "a repo with nothing to check says so once, with its reason" lands as "a repo with nothing to check has no `check.sh`", `empty-check`'s answer to the owner's question of 2026-12-30), T6 (`jig next`'s test list, `check-records`), T15 (`check-records`), FM4 and FM5 (`one-header-reader`'s check), C12 (the hook's secret check, if the gate finds one in `jig.py`; else tier 3), and a tool-held rule (C2, C6, C9, C10, T14) in a repo whose check runs the tool. Every other rule is tier 3 at review, and the handoff note lists each rule whose tier changed from the staged text, with the holder it waits for.
- [ ] Beyond their tiers and the items below, they land as written but for three places: what a tier means is a pointer to the one ruleset that states it (`skills-point-only`); FM4 and FM5 name only the headers jig checks (specs, staged files, inbox messages); and `rules-code.md`'s paragraph that begins "Exposure rises only at a release" points to `rules-release.md` (Hazards and exposure).
- [ ] The worker and reviewer skills each have one line that says to read these rulesets: code and tests for a code change, formats when a change adds a file or a format.
- [ ] `rules-code.md`'s "A repo has no rules of its own" sends a repo's promises (principles, hard rules, invariants, dependencies) to the home `promises` gives them, and keeps its other lines.
- [ ] `rules-code.md` has this rule, unnumbered, in the five-part shape: a value with a rule for how it is written is a type whose only ways out apply the rule, and turning it into text any other way fails at once (a name type whose string form raises; its exits are the rule's writer and a plain form that takes a written reason). Why: a value passed as a bare string can be written by hand anywhere, and each such place is found one review at a time. Holder: the type checker, tier 2, in a repo whose check runs one; review, tier 3, elsewhere. When: a change that adds such a value or a writer of it. Source: the owner, 2026-12-16, "Keep change 3".
- [ ] `rules-tests.md` has this rule, unnumbered, in the five-part shape: a test of a rule starts from the case the rule forbids, and checks everything its run wrote for a canary rather than the one output it expects: unique values for what the rule guards, the forbidden setting by default, and a scan of what was written at the end of each test file. Why: a test that checks the path it knows passes while a writer it didn't think of leaks. Holder: the repo's test harness, tier 2, where it scans; review, tier 3, elsewhere. When: a test of a rule about what a value may say, and where. Source: the owner, 2026-12-16, "Keep change 4".
- [ ] `marketing/FEATURES.md` has a row for each ruleset, before it lands.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `init` and `update` cases pass while building.

## Out of scope
- Building the holders this job doesn't have: the budget check and its three budgets, the prune pass's check, a marker system with an unused-marker check, C1's survey listing, T1's sample of broken tests, the format check for FM1, FM2 and FM8, and FM6's commands. Each is a cut candidate on the 1.0.0 roadmap, for the owner: each adds code to a release meant to shed it.
- Checking another repo's `depends` against its imports (C15): `jig-modules` holds jig's own map; other repos' maps are held by review.
- Migrating any repo's files to `rules-formats.md`: it is for repos made after this release (the stager's reading, below).

## Touches
- `plugin/templates/jig/process/rules/rules-code.md`, `rules-tests.md`, `rules-formats.md` (new)
- `plugin/templates/jig/jig.py` (the rules list `jig init` and `jig update` copy, if it names them)
- `plugin/skills/worker/SKILL.md`, `reviewer/SKILL.md` (one line each)
- `tests/` (the `init` and `update` cases), `marketing/FEATURES.md`

## Alternatives considered
- Land the rulesets as staged, naming holders still to build: rejected, since "a rule held only by prose is tier 3" (the rulesets' own rule) would make them say more than is true. [seen: the stager's note in `build-scope-standards.md`]
- Build every holder in 1.0.0: rejected for now, as the owner, 2026-12-05: "It should also be a massively shrunken version of jig, since it's bloated right now." [seen]
- Keep `rules-formats.md` apart: one job, since all three are new rulesets of one shape in one folder. [assumed]

## Decisions
- The owner, 2026-12-26: "land all three rulesets as written, each rule at the tier jig can hold today". This covers the rule text not ruled on one by one: every numbered rule, the three budgets, who runs the prune pass, the hazard list and its four rules, the eight things a wanted repo rule turns out to be, C15, and the wording of FM1 to FM3 and FM6 to FM9.
- Interpreted: the owner's "what do you mean by budgets? prune pass on jig or each repo?" was never answered; the budgets land as tier 3 text, with no check.
- Interpreted: C17 and C18 stay rules at tier 3 here; the owner, 2026-12-05, on C17's subject: "that's definitely something to define in docs and a test to verify it's always true, not a rule", which `promises` gives a home. The owner may cut them to that home.
- Interpreted: "future repos made with jig" (`rules-formats.md`) means repos created after this release, so no repo is migrated; existing repos read it as tier 3 guidance.
- The owner, 2026-12-17, on the two rules above: "add the rules for 3 and 4 by content, unnumbered, and tell the hubnode the text is missing".
- Seen 2026-12-17: the rulesets text this spec lands from is three staged docs this spec's scope holds: the code rules, C1–C19 (01MA29QP5AA0BYG2AA45CXKRDA); the test rules, T1–T16 (01MA29QP5BEEGZ9A4RYDTSBPVB); and the format rules, FM1–FM9 (01MA29QP5A5BKBV4JNH0DF2Y2H). Until that day they were untracked in the trunk checkout alone, which no worktree could read.
- Interpreted: FM6 (a field a gate verifies is written by a command) and FM8 (vendor files' hashes in JSON) are tier 3 with no command built, since each command grows `jig.py`.
- The owner, 2026-12-29, on three places where the rulesets repeat a rule or name a check jig doesn't have: "land the three rulesets with the three small exceptions".
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": `jig release` already holds the hazard refusals, so the rulesets point to them; and the two skills, so a session reads the rulesets.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
