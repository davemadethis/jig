---
id: 01MA26XHVSWWP5F8H8ZNDSSZYW
kind: spec
target: this
change: new
destination: .jig/project/specs/handoff-review-flow.md
source: the owner, jig hubnode session, 2026-11-30 (staged as handoff-review-flow.md)
joined-from: 01MA2X3VHG1PQ59CMCKDB8XYZC, 01MA2X3VWKH5BJE7CZ2937XW6R, 01MA2X3W7YH0Q2D8FEWA0BTE93, 01MA26XHW19TKHHXXQJ37FG62G, 01MA2X3WK7NH15D8YR6TE52MBR, 01MA2X3WYS9JXCR68ACDP2Z4FW, 01MA2X3XA77DHP4H15VB91T97C, 01MA2X3XN9M6MTHYAQD0KFN7GJ, 01MAHHGT0B4A7NCZ2EMXA9T3K8, 01MAHHGT0J6SNJDFV6Q286YJZ3, 01MB2VA5HXBSPSMKPEAJ6R1NFF
---
# handoff-review-flow: a handoff files its note alone, paperwork costs no strike or re-review, and a review's whole result steers the next step

Source: the owner, jig hubnode session, 2026-11-30 (staged as handoff-review-flow.md)

Source: the owner, 2026-11-30, in jig's hubnode session, reviewing every waiting item on reviews and handoffs: "Spec B: agreed", then "Settled, finalize all specs." On evidence findings: "yes, and I'd argue that fixing one doesn't merit another review or check".
Source: the owner, 2026-11-25, in a repo on jig (jig-?feedback-2026-11-25-handoff-churn), issues 1–3: "what a waste! it had been corrected when the second review started!"
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-handoff-churn.md)
Source: a repo on jig, 2026-11-25 (jig-?feedback-2026-11-25-doc-edit-regate), issues 1, 2 and 5: "The Fold-in asks for doc edits after the handoff has already fixed the note's commit"; "Handoff accepts what merge later refuses"; "The hubnode took the costliest path without weighing it or asking".
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-doc-edit-regate.md)
Source: a repo on jig, 2026-11-26 (jig-?feedback-2026-11-26-proportional-checks), issue 4: "Reviews and re-reviews after changes that can't hold a code bug".
Source: a repo on jig / 2026-11-26 (staged as feedback-2026-11-26-proportional-checks.md)
Source: the owner, 2026-11-25, in a repo on jig (jig-?feedback-2026-11-25-evidence-strikes-and-full-recheck), issue 1: "the pointless bug that almost ran because nothing was broken but evidence was lacking (thats not a bug)".
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-evidence-strikes-and-full-recheck.md)
Source: the owner, 2026-11-28, in jig's hubnode session (jig-?feedback-jig-2026-11-28-zero-blocking-reads-as-done): "You've offered to handoff and be done 2 or 3 times now and then somehow come back with failing sections and fixes, whats going on?"
Source: jig's hubnode session / 2026-11-28 (staged as feedback-jig-2026-11-28-zero-blocking-reads-as-done.md)
Source: the waiting spec `review-cost` (the owner, 2026-11-25 and 2026-11-28): "I dont need to review blocking, blocking get fixed as do should-fix, and you can take from zero up to as many optionals as there are should-fix. After a 3rd strike the bug starts. After that, review findings with me." Folded in here and removed from trunk.
Source: the owner, 2026-11-26, in jig's hubnode session (jig-?feedback-jig-2026-11-26-narrow-gate-failure-full-recheck), issue 2: "a test-only fix to a gate failure pays a fresh review and a new handoff".
Source: jig's hubnode session / 2026-11-26 (staged as feedback-jig-2026-11-26-narrow-gate-failure-full-recheck.md)
Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-review-churn-indistinguishable): "Strikes count churn exactly like real bugs, so a job can loop on prose its own fix rounds wrote".
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-review-churn-indistinguishable.md)
Source: the owner, 2026-12-05, in a repo on jig (jig-?feedback-2026-12-05-process-pressure-degrades-site-code): "no defect in website code is acceptable to pass a jig check; stop and say jig blocks good work".
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-process-pressure-degrades-site-code.md)
Source: a repo on jig, 2026-12-05 (jig-?feedback-2026-12-05-reviewed-no-at-rev): "`jig reviewed` records HEAD only, so a review of an earlier commit cannot be recorded".
Source: a repo on jig / 2026-12-05 (staged as feedback-2026-12-05-reviewed-no-at-rev.md)
Source: a repo on jig, 2026-12-14: "`jig handoff` refuses when only a text file changed since the review"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-handoff-refuses-text-edit.md)
Source: a repo on jig, 2026-12-15: "A failing test made to pass by changing its setup hides the break it found". The test-only route's part; `requirement-sources` carries the rest.
Source: a repo on jig, 2026-12-21: "`jig next` asked for a review-change after a commit that held only the note and the deferred file, while `jig gate` accepted it." (staged as feedback-2026-12-21-next-and-gate-disagree-on-deferred.md)
Source: a repo on jig, 2026-12-22, issue 2: "A deferred row's rewording, or one sentence a review asked for, costs a whole review-change"; the refusal names "a fix or a hand-resolved sync", neither of which happened (staged as feedback-2026-12-22-model-version-stop-and-deferred-row-review.md)
Source: a repo on jig, 2026-12-29: "A gated job is synced with `jig sync` after another job merges", then `jig next` says "changed since: mark it back; review-change, handoff, gate again". "The job has no commits of its own after its handoff" (staged as feedback-2026-12-29-sync-reads-as-change-after-gate.md)

Build after `check-records`

## Intent
A handoff commit files its note, and the job's deferred file, and nothing else. Findings about evidence or paperwork block the handoff but cost no strike, and fixing one needs no new review or check. A change to records or docs alone needs no review-change. A review's whole result, not only its blocking count, decides what `jig next` names, and a review is recorded at the commit it read. A defect in the product's code outranks any finding about prose, and is never deferred to finish a step of jig's.

## Done when

**The handoff commit.**
- [ ] The commit hook refuses a commit that adds or changes a job's handoff note while it also changes any file but that job's deferred file (`process/deferred/<job>.md`, per records-and-ledgers). It names each file: "commit the work first, then run `jig handoff`" (smoke).
- [ ] The hook refuses a note whose `Commit:` isn't the parent of the commit adding it (smoke).
- [ ] Before it stamps the note, `jig handoff` prints the pages the change's systems hold (from the systems map) and asks for each to be checked. The note's fold-in records the answers. The template's fold-in says the pages were checked in the reviewed commit, and that a page still stale means stop, commit and hand off again (smoke).
- [ ] `jig gate` checks "changed since the note's commit" before it builds the checkout, and refuses with the same message `jig merge` gives today. A change only in paths that spend no check (`check-records`) passes (smoke).

**Findings.**
- [ ] A review sorts each finding as code (blocking, should-fix or optional) or evidence and paperwork: a missing evidence line, the note's form, a spec's bookkeeping. `jig reviewed` takes `--should-fix N`, `--optional M` and `--evidence K` beside `--blocking N`, and prints all four (smoke).
- [ ] An evidence finding blocks the handoff but counts no strike, and `jig next` never names the investigator for a job whose strikes are evidence alone (smoke).
- [ ] `jig reviewed` takes `--scope Q`: scope questions, as `requirement-sources` defines them: findings on a spec line no owner's quote or decision says. They count no strike, and `jig next` names the owner while any waits, with each question as the reviewer wrote it (smoke).
- [ ] `jig reviewed` takes `--churn C`: blocking findings inside the lines the last fix commit added or changed (the reviewer reads them from `git diff <the last reviewed commit>..HEAD`). They block the handoff and count no strike, and `jig next` names the owner while any waits. A review whose blocking findings are all churn advances no strike (smoke: two reviews whose only blocking findings sit in the prior fix's added lines leave the strike count unchanged and name the owner).
- [ ] The reviewer skill ranks a defect in the product's code at least as high as any finding about prose, and the worker and hubnode skills say a product-code finding is never deferred to finish a process step without the owner's word. When a jig rule would make the product worse, the worker or the hubnode stops and names the rule to the owner, as a bug in jig (`rules-jobs.md`).
- [ ] An evidence finding is fixed by a new note whose `Replaces:` names the old one, or by the owner's word recorded as `jig reviewed --evidence-by-owner "<words>"`. Either way it needs no review-change and no check (smoke).
- [ ] With no blocking findings but should-fixes or optionals waiting, `jig next` names the one should-fix round, or under an investigator's spec the owner's decision on them, never the handoff (smoke).
- [ ] From a job's second investigator on, here and in the item above, every review's findings go to the owner before any fix; the first is the worker's own subagent, and its round needs no owner's word (`wave-plan`). `jig next` names the owner until the owner's answer is a line in the investigator's spec (`Strike <N>: <the owner's words>`), and `jig reviewed` refuses the next review of that part until then (smoke).
- [ ] In the one should-fix round, the hubnode takes no more optionals than should-fixes, as the hubnode skill says. Each review round's line in the note's `## Review` reads `taken: <N> should-fix, <M> optional; deferred: <K>`.

**What needs a review.**
- [ ] A commit after a reviewed one that changes only records needs no review-change: `jig handoff` takes it. Records means handoff notes, deferred files, specs, decision records and retros (smoke).
- [ ] A commit that changes only doc pages needs no review-change either: `jig handoff` takes it when the note lists each changed sentence with the code line it states (`<page> § <section>: <sentence> → <file>:<line>`), and the gate reads those lines against the code. A doc change with no such line is refused at handoff, naming the page. Rules files and skill instructions are not doc pages: they change what agents do, and keep the lighter review AGENTS.md names (smoke).
- [ ] A commit after a reviewed one that only re-stamps rows of `.jig/product/cites.json` still needs no review-change, as today, and still spends a check: the routes here keep it, and its smoke case passes.
- [ ] `jig reviewed --at <rev>` records a review of an earlier commit on the job's first-parent chain, refusing one off it, and counts it there. When HEAD is past `<rev>`, no marker is written for HEAD, and `jig next` names a review-change from `<rev>` (smoke: a review recorded `--at` HEAD~1 is counted, and the next step is a review-change of HEAD~1..HEAD).
- [ ] A review is recorded against the job's own changed hunks, by content, not only the commit. A later commit whose job hunks are unchanged keeps the review: a clean sync, a re-handoff, a note-only fix. An added line moved to another function counts as changed. A review-change reads only the hunks whose content changed. The rules for a clean sync and for deferred-file rows (`rules-handoff.md`, `rules-workflow.md`) become this one rule, with the retro's items on deferred rows below as its exceptions, and neither file ends longer than it began. The gate's reading of the note is kept the same way when the note and the hunks are unchanged (smoke).
- [ ] What keeping a review doesn't do, from `code-hunk-hash-validity` (smoke, each):
  - trunk adding lines above and below an unchanged hunk leaves the review standing; one changed line of the job's own asks for a new one;
  - keeping a review never says a check isn't owed: `check-records` decides that for the merged tree, and a case where trunk changes what an unchanged hunk calls runs the tests that change touches, and what no list shows is the trunk check's;
  - a conflict that stops a catch-up today is still the worker's to resolve, and is reviewed as a hand-resolved one is today. Append files still settle themselves;
  - a review recorded before this lands is judged as it is today.
- [ ] Page checks are kept the same way: a page answered in fold-in isn't asked again while the page and the code it covers are unchanged (smoke).
- [ ] A commit that changes code only in comments or formatting needs no review-change and spends no check at a gate or a merge, while a release still runs everything at its tip: jig proves it, since each changed file's parse tree with comments stripped is identical before and after (Python's `ast`; for a file jig can't parse, the route isn't offered) (smoke).
- [ ] A commit that changes only test files needs no review-change when each test file it changes, other than one it adds, has a line on the worker's list of changed tests in the note's Done-when evidence (`<file> § <case or section>: <what changed> ← <source>`, from `requirement-sources`), and the gate reads each line against its source, as it reads a doc page's lines against the code. A changed test file with no line is refused at handoff, naming the file (smoke: a test-only commit that adds a setup line to an existing section is refused with no line, and taken with one, which the gate prints).
- [ ] Every step skipped under these routes (docs, tests, comments and formatting) is recorded as waived, with its route. Skill and rule text is never waived: it always gets the lighter review `AGENTS.md` names. The release's review, below, reads that list (smoke).

**The release's catch for skipped steps.**
- [ ] Before a release, one review reads only the changes that skipped a step under the routes above: docs, tests, comments and formatting. Skill and rule text is never on that list, since it always gets its lighter review. `jig release` lists them from the waived records since the last release, and refuses until that review is recorded (`jig reviewed --release`). It reads the waived list, not the release's whole diff (smoke).

**The merge refusal.**
- [ ] `jig merge`'s "changed since" refusal names the cheapest route first, with its cost from `jig status`, and never offers a route a rule then blocks. The hubnode skill says: put the routes to the owner with their costs, and never start a sync or a complete check on its own judgment.

**Every part.**
- [ ] The rulesets (`rules-workflow.md` strikes, `rules-handoff.md`), the hubnode, worker and reviewer skills, `docs/workflows.md`, `docs/reviews.md` and `docs/commands.md` describe the above, and nothing describes evidence findings as strikes.
- [ ] `marketing/FEATURES.md` has rows for evidence findings and the release's review of waived changes, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The complete suite runs where `check-records` puts it.

**From the 0.20.0 retro** (the owner, 2026-12-05: "take the triage's recommendations"):
- [ ] A deferred file's change since a review passes only when it appends rows at the table's end: a row inserted mid-table counts as a change, as a deleted one does (smoke).
- [ ] `jig gate` refuses a job whose branch changed after the commit its newest note names, by the test `jig merge` already applies (`changed_since` on the note's `Commit:`), naming what changed. A change only in paths that spend no check (`check-records`) doesn't count, except a deferred file's change that the item above counts. A throwaway repo, with a deferred row reworded after a clean review, gets one answer from `jig next`, `jig handoff`, `jig gate` and `jig merge` (smoke).
- [ ] When what changed since the review is only a deferred row reworded or removed, `jig handoff`'s refusal and `jig next`'s review-change line say so. They name the deferred file and the diff to review (`git diff <commit>..HEAD -- .jig/process/deferred/`), in place of "a fix or a hand-resolved sync". A change to code still gets today's message (smoke).

**From the 2026-12-29 report** (a handoff commit that also changes a page is gated, then can't merge; the sync isn't the cause):
- [ ] A job is reviewed at A, and its handoff commit B also changes a docs page: refused at commit by the hook above. Made with the hooks off, `jig next`, `jig gate`, `jig mark gated` and `jig merge` all accept B, before and after a clean sync, with no review-change and no sentence lines asked for, and `jig gate` records the page as waived by the docs route, so the release's review reads it. With code changed in B as well, all four refuse it, naming the file. No job is marked gated while its next step is a review-change (smoke). `rules-handoff.md` (Handoff, step 1), `docs/reviews.md` and the worker skill (Handoff, step 2) no longer say to commit the note "with the work", and Fold-in no longer has answering a line edit the page: a stale page means stop, commit and hand off again. Source: the report's Done when; the owner, 2026-12-30, below

## Out of scope
- Which checks run, and when: `check-records`.
- The deferred file and the note's `Replaces:` and `Deferred:` lines themselves: records-and-ledgers builds them, and this spec uses them.
- Weighing a finding by how often its code runs: dropped by the owner in `review-cost` ("I dont trust the model to know how often something will run").
- A `jig handoff` refusal for deferred rows that name code files (`--owner-ok`), as the process-pressure report asks: the owner, 2026-11-23, "I'd prefer to use existing processes and ledgers than create a new one" and "no new requirements or processes". The retro already puts every deferred row to the owner before a release.
- The process-pressure report's line that a code contract comment may restate a fact held elsewhere: that is the reporting repo's own one-statement rule; jig's rules don't forbid it.
- What a scope question is, and the reviewer's and hubnode's text that names it: `requirement-sources`. The reviewer skill's line that records one with `--scope` is this spec's.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: `cmd_handoff`, `cmd_reviewed`, `cmd_gate`, `cmd_mark`, `cmd_merge`, `cmd_release`, `jig next`, strikes, the commit hook's note checks
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-handoff.md`
- the note's template, `NOTE` in `src/jig/reviews/handoff.py` (the fold-in's wording)
- `plugin/templates/jig/process/rules/rules-release.md`, `docs/release.md`, `plugin/skills/release` (the release's review)
- `plugin/skills/hubnode`, `worker`, `reviewer` (their `SKILL.md`)
- `tests/` (the systems' test files)
- `docs/workflows.md`, `docs/reviews.md`, `docs/commands.md`, `marketing/FEATURES.md`

## Alternatives considered
- A full review of the release's whole diff as the catch for skipped steps: rejected, since one job alone changed 46 files. The waived list is small and targeted. [seen]
- Raise the strike limit: rejected, because it delays the investigator for real repeated defects too. [seen: the strike's purpose]
- Stop ranking missing evidence as blocking: rejected, because done-when without evidence is a real gap and should stop the handoff, just not count toward the investigator. [seen: the reviewer's question 1]
- Skip a review for skill and rule text changes outright: rejected, because they change what agents do; they always get the lighter review `AGENTS.md` names. [seen: the owner's question on which changes "could use a catch"]
- Key reviews by commit, as today: rejected, because any new commit (a clean sync, a note fix) then reads as unreviewed and triggers a review of unchanged code. [seen: systems-map's handoff, blocked on a review of six docs lines]
- Keep a review by the merged tree's hash: rejected, since any trunk change alters the tree, so every catch-up would ask for a review. [seen: `code-hunk-hash-validity`]
- Skip the check too when the review stands: rejected, since an unchanged hunk can call code another job changed. [seen: `code-hunk-hash-validity`]
- A `paperwork_paths` config key: rejected for the fixed list of paths `check-records` already uses. [assumed]

## Decisions
- Interpreted: the release's review of waived changes came here from `check-records` on 2026-12-30, unchanged, since that spec is now built in an earlier wave and this one writes the list the review reads.
- The owner, 2026-12-24, on the cites file: "a re-stamp alone needs no new review".
- The owner, 2026-12-17, on the review-churn report's root (strikes measure "the review found something", not "the job is converging"): "Yes, option (b)". A blocking finding counts toward a strike only when it is outside the lines the job's last fix round wrote. A finding inside them is churn: it still blocks, costs no strike, and `jig next` names the owner while any waits. `worker-chain`'s cap on fix rounds stays beside it.
- The owner, 2026-12-01, on over-checking: "I want to make sure we catch every case of over-checking and over-testing"; on applying test records to other stages, which skipped steps need a catch, and more clean-sync-like cases: "yes, write them all." This spec takes reviews, gates and page checks kept by content, the comments-only proof, the test-only PASS-count catch, the waived list and the release's one review of it; `check-records` takes the result cache.
- The owner, 2026-12-01, when a 6-line docs addition blocked systems-map's handoff on a review: "Skip the review for a docs change. Just make the change." Asked whether the planned light docs review was more work than listing each sentence with its code in the note: "yes, amend handoff-review-flow". The docs review session and its `--docs` flag are dropped.
- The owner, 2026-11-30, fork 3: evidence findings block the handoff but cost no strike, "and I'd argue that fixing one doesn't merit another review or check."
- Before a note exists, an evidence finding is a Done when item the builder's report doesn't answer or doesn't show (`bug-done-when-before-review`); an item the diff doesn't meet is a code finding.
- The owner, on how a handoff names deferred findings: the note's `Deferred:` line links the job's deferred file. The note keeps each round's counts in `## Review`, and the findings' text lives only in the deferred file ("Settled").
- From `review-cost` (the owner, 2026-11-25): "overcorrecting. one round of should-fix with the hubnode stays. what we need to cut back on are subsequent rounds without intervention … and the hubnodes freedom to take tons of optionals … my idea is no more optionals than there are should-fix."
- The owner, 2026-12-25, on a worker starting its own investigator: "let them start one, then try it's fixes, but ask it to start the second in a new session, leading to a stall that I have to check". `wave-plan` builds it; the owner's yes the same day covered this spec's matching line.
- Builds after records-and-ledgers, whose handoff template and deferred file it uses.
- Interpreted: the narrow-gate report's issue 2 (a test-only fix to a gate failure) is answered by the test-only route here and by `check-records`, where a gate reruns what failed and what the fix touches: a new note is still written, at no review's cost.
- Answered: the test-only route's catch is the list of changed tests with their sources, in place of recording each section's PASS count. A test fixed to pass by an added setup line raises the count and removes nothing, so the count catch takes it unreviewed [seen: `feedback-2026-12-15-test-setup-masks-failure.md`, 25 → 26 pass]. A removed assertion or case is a changed file, so it needs its line too. This replaces the catch the owner approved on 2026-12-01 ("yes, write them all"). The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- The owner, 2026-12-29, since this spec and `code-hunk-hash-validity` both built a review kept by content, and that one's hash misses a line moved to another function: "build the review rule in the handoff and review job, and shrink the later spec".
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": skill and rule text is never waived, where the note's template is, and a case the new hook makes impossible (code committed beside a partial note) is gone.
- The owner, 2026-12-30, on "A docs page changed in the handoff commit, after the review: accept it or refuse it?": "Accept it".
- Interpreted: the hook still refuses that commit, so the owner's answer decides only one made without it. Such a page needs no sentence lines, and is recorded as waived.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
