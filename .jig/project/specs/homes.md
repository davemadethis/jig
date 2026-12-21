---
id: 01MA26XHVP3P1AAD9625VV6G2E
kind: spec
target: this
change: new
destination: .jig/project/specs/homes.md
source: the owner, jig hubnode session, 2026-11-30 (staged as cross-system-guides.md)
joined-from: 01MA2X537R222GK3WRDCNNW97Q, 01MA26XHW2GMDYRSQJF8XGAKKH, 01MA2X53JP2MVYNYANCYGJ3F30, 01MA2X599A7435QHEB494R2Q17, 01MA26XHVWM0R2Q15K1H1PGFBV
---
# homes: every kind of document jig gave no home gets one, and the systems map moves into the product

Source: the owner, jig hubnode session, 2026-11-30 (staged as cross-system-guides.md)

Source: the owner, 2026-11-30, in a repo on jig (jig-?feedback-2026-11-30-cross-page-docs): "I agree restating there could drift... let's just revert and take it out of core. File a /jig:feedback that there's no safe place to store meta-documentation that covers multiple docs and could drift".
Source: a repo on jig / 2026-11-30 (staged as feedback-2026-11-30-cross-page-docs.md)
Source: the owner, 2026-11-30, in jig's hubnode session, on whether it should fold into `systems-map`: "agreed on both, a new spec and a fold in." Then: "Settled, finalize all specs."
Source: the owner, 2026-12-09, in a repo on jig (jig-?feedback-2026-12-09-promises-home), on that repo's always-read page: "I think part of the issue for me is "core" doesn't mean much anymore", and "I dont think a lone doc called core is a very jig way of holding them".
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-promises-home.md)
- "I agree hard rules and principles are more foundational than decisions. They're ideally fixed lists that barely change whereas decisions get appended constantly. I think they need a first class home and maybe a better model that integrates them into the process of building code."
- "They make writing specs easier because they give rationale for agents to make their own decisions to keep the app internally consistent."
- "this makes me question my decision in the rules-code spec for repo's to have no rules of it's own. At the time I couldn't find examples of rules worth keeping, but we've found them: they're principles, hard rules, and dependencies, and there are examples from multiple repos."
- "principles are promises to users"; "hard rules, invariants, and dependencies are promises to code, app integrity, etc (and kinda to users, indirectly)".
- Rules "should be operational not prose".
- "Leave the shape and placement to jig's drafter" (as the report gives it).
Source: a repo on jig, 2026-12-14 (01MA26XHW2GMDYRSQJF8XGAKKH): "A note the hubnode writes for the owner has no home, so it lands at the repo's root". The owner, 2026-12-14, there: "on the fact that there was nowhere to put OWNER-SETUP.md (a file I asked for) so it is in root"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-no-home-for-owner-notes.md)
Source: a repo on jig, 2026-12-14: "A report written for the owner has no home". The owner, 2026-12-14, there: "/jig:feedback on the fact that you created docs/research/ to hold this file I asked for, you had nowhere to put a doc that had standing for a staged file but was for the owner (me)"
Source: a repo on jig / 2026-12-14 (staged as owner-report-has-no-home.md)
Source: the owner, 2026-12-15, in jig's hubnode session, on `feedback-2026-12-14-no-home-for-owner-notes.md`: "that feedback belongs with cross-system-guides and should reference already done specs for reports and owner docs, they should get rolled into one, look for other feedbacks on that same recurring issue to bundle in"
Source: the owner, 2026-12-17, in jig's hubnode session: "I think promises should get done with guides, asks, reports - every doc that didn't have the right, if any home, before now. And I want to work through the spec to see where they all go in detail before its built."

## Intent
Every kind of document jig gave no home gets one it names: a guide that spans systems, beside the pages; a note the owner leaves for themself, in `.jig/project/notes/`; a report and the data it rests on, in `.jig/project/documents/` until it is taken in, then in git alone, with a map of where each part went; and the repo's promises (users, principles, hard rules, invariants and dependencies) in one organized file in `.jig/product/`. The systems map moves from `.jig/process/` to `.jig/product/`, since it says what the product is. Notes and documents have no other home, nothing lands at a repo's root, on an always-read page, or in a folder a session made up, and every update checks each repo against these homes.

## Done when
Guides:
- [ ] A guide exists only when the owner wants one. A guide to one system is part of its page, and a guide to the whole repo is its README. A guide that spans systems is `docs/<name>.md`, beside the pages, from `templates/guide.md`, its header line `Draws on:` listing the page § sections it explains. The systems map lists it under `guides`, apart from `systems`: a guide covers no code (smoke).
- [ ] When a change's systems include a section a guide draws on, the handoff's fold-in gains a line for that guide ("still true?"), and the gate refuses it unanswered, as it does a page's line (smoke).
- [ ] The hook refuses a guide that states a figure, a constant's name or a quoted limit that one of its sources holds, naming the source. A guide's anchors are checked like any link (smoke).
- [ ] A guide may hold a diagram as source, SVG or Mermaid, in the repo, under the same `Draws on:` check.
- [ ] Guides are never always-loaded, and `jig reading-list` lists one only when a job touches a section it draws on.

Notes:
- [ ] A note is something a session leaves for the owner: setup steps, choices, what to check. It is `.jig/project/notes/<slug>.md`, tracked, and stays until the owner deletes it. `jig survey` lists a note anywhere else (`OWNER-SETUP.md` at a root, say) as a stray, with `.jig/project/notes/` as where it goes (smoke).
- [ ] `jig rig` lists each note under Waiting on you, with its `waits on`, and counts it; with the file deleted it is gone from rig (smoke).
- [ ] The hubnode skill says to write a note that outlasts a turn there and point to it in chat; `/jig:rig` names the folder.

Documents:
- [ ] A document is a report the owner rules from, which specs take in: `.jig/project/documents/<slug>.md`, or the folder `.jig/project/documents/<slug>/` holding `<slug>.md` and the data it rests on. A document is committed when it lands, so its full text is always somewhere in git; `jig survey` lists one not yet committed. Survey neither calls a document a stray nor reads it as a page, and lists a report or its data anywhere else as a stray, with `.jig/project/documents/` as where it goes (smoke).
- [ ] A document may be taken in at any time. It is deleted, data and all, in the commit that adds its entry to `.jig/project/documents/documents.json`: its slug, the last commit holding it, and each part with what took it (an item's id), `open`, or `let go` with the owner's words. The hook refuses an entry whose commit doesn't hold the file or whose id resolves to no item, and a commit that deletes a document without adding its entry (smoke). After that, the map is the light copy and git holds the rest.
- [ ] `rules-docs.md` (Homes) says a repo keeps its own data when it needs to keep it, and a development artifact is reasonable to keep: beside its document, then in git once the document is taken in. Data a tool in another repo produced (a gauge's run, say) may be committed in that repo only until it is copied to the repo it belongs to, and is then deleted there.
- [ ] The drafter skill says a spec whose output is a report for the owner names `.jig/project/documents/<slug>.md` in Touches.
- [ ] jig's two staged formats reports (`formats-1.0.0-greenfield.md`, `formats-from-scratch.md`, held in quality-of-life) are already taken in: the job writes their `documents.json` entries from the 2026-12-17 row status (each row's spec or rule id, rows 6 and FM6 `open`), and they leave staging, their full text in git at their last commit.

Promises:
- [ ] `.jig/product/promises.md`, from `templates/promises.md`, has five sections: Users (who the product is for and not for), Principles (each with what it rules out), Hard rules, Invariants and Dependencies. Each entry is one line: an id (`U1`, `P1`, `H1`, `I1`, `K1`), the promise with `Why:`, what holds it, and when. Users are held by the owner's word (smoke: `jig init` writes the file from the template).
- [ ] Invariants are grouped under a `### <system>` heading per system the systems map names. A page's `## Invariants` section holds only pointers to its system's entries (`promises.md` I3), and the hook refuses an invariant stated on a page (smoke).
- [ ] A hard rule's or an invariant's holder is a named test, a named step of the repo's check script, or the hook; a principle's is review against what it rules out. `jig survey` lists each entry held only by prose, and each whose named test or check step isn't in the repo, with a holder read of its own for a promises line, which a page's pointer section no longer needs (smoke: a hard rule naming a missing test is listed).
- [ ] Dependencies is the list of approved dependencies that builds start from. A build adds none that isn't on it without the owner's word, which adds its line. Its holder is a step in the repo's own check that reads its lockfile, named in the section, so jig parses no lockfile.
- [ ] In a metarepo, `promises.md` holds the family's principles, and each pararepo's lists only its own. The `principles` genre leaves init's product-ecosystem set.
- [ ] The drafter's spec template has a `Rests on:` line for the promises a spec rests on; the reviewer skill ties each blocking finding to a promise or a spec line; a change to a promise is the owner's, on its card, before the change.

The systems map:
- [ ] The systems map is `.jig/product/systems.json`. Every command reads it there. `jig update`'s dry run lists one still at `.jig/process/systems.json` with its hand step (`git mv`, in one trunk commit), and the release notes give the steps (smoke).

Every update:
- [ ] `jig survey`, and so `jig update`'s dry run, lists each file that breaks these homes: a guide, note, report or data file somewhere else; a principle, hard rule, invariant or dependency list outside `promises.md`. `/jig:update` proposes moving each, the move recommended, and asks for an exception only with the repo's reason, as one decision card. It moves nothing itself (smoke: a page with an invariant is listed).

All:
- [ ] `rules-docs.md` (Homes) names each home, with its reader and lifetime. `marketing/FEATURES.md` has a row for each, before the code. `docs/` describes them.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections (`homes`, `rig`, `init`, `survey`, `docs`) pass while building.

From the reports (each item stated above; none adds a line):
- feedback-2026-11-30-cross-page-docs, issue 1: the guide's fold-in line and the gate's refusal, the refused figure, the broken anchor (Guides, items 2 and 3). Its issue 2 (what the always-read page may hold) goes to Promises.
- feedback-2026-12-14-no-home-for-owner-notes, § 5: the home, survey's stray listing, the hubnode's pointer and rig's listing (Notes).
- owner-report-has-no-home, What's missing: a home whose reader is the owner, which specs cite; a spec naming it in Touches; survey neither calling it a stray nor reading it as a page (Reports). Its last suggestion, update saying where an existing one moves, is Every update.
- feedback-2026-12-09-promises-home: the five kinds and their examples, kept whole as the reporting repo's report (Decisions).

## Out of scope
- Writing any repo's guides, notes, reports or promises: each repo's own work.
- Generating diagrams from code.
- A lockfile reader in jig for any package manager: each repo's check, named as the holder.
- Code validation as a holder (a check that reads code against an invariant): the owner, 2026-12-17, "the latter we dont have yet". Nothing here builds it.
- The R-scale on AGENTS.md's Risk line: the owner, 2026-12-05, "Strike 2, dont fold it".
- Scope questions, the strike trace and sources on Done-when items: `requirement-sources`.
- `rules-code.md`'s "A repo has no rules of its own" pointing here: `standards-rulesets`, which lands that file after this spec.
- A plugin install in a repo that copies untracked files: that repo's install step.
- A command that steps the owner through a note one step at a time: the staged request `walkthrough.md`, which builds a command, not a home.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: the systems map's path and reader (`guides`), the fold-in, the hook's page checks, `reading-list`, `survey`'s homes and holder read, `rig`'s Waiting on you, `init`, `update`'s dry run
- `plugin/templates/jig/process/rules/rules-docs.md` (Homes, Invariants), `rules-systems.md`, `rules-metarepo.md` (genres)
- `plugin/templates/jig/process/templates/guide.md` (new), `promises.md` (new), `page.md` (Invariants as pointers), `spec.md` (`Rests on:`)
- `plugin/skills/hubnode/SKILL.md`, `rig/SKILL.md`, `drafter/SKILL.md`, `reviewer/SKILL.md`, `update/SKILL.md`, `init/SKILL.md`, `redocument/SKILL.md`: procedures an agent runs, so skills by the test in `rules-docs.md` (Homes)
- `.jig/project/notes/`, `.jig/project/documents/` (new), with `documents.json` holding jig's two formats reports' entries
- `tests/` (the modules' test files; `tests/smoke.sh` `homes`, `rig`, `init`, `survey`, `docs`)
- `docs/` (the pages for homes, guides, promises and rig), `marketing/FEATURES.md`, `dist/` notes (the hand steps)

## Alternatives considered
- `docs/guides/<name>.md` for every guide: set aside by the owner, 2026-12-17, "docs/guides/ might be overadapting to one case, a repo's readme is also kind of a guide". [seen]
- Reports in `.jig/product/reports/`, and notes per machine in `~/.config/jig/notes/<repo>/`: set aside by the owner, 2026-12-17, for a split by lifetime, "notes that tend to persist and .jig/documents that exist until they're injested", then "maybe notes and documents go in project". [seen]
- Staging folded into documents: rejected by the owner, 2026-12-17, "I'd say no, it stays in process." [seen]
- Retained data kept beside its system's page: set aside by the owner, 2026-12-17, "the reports and data only exist in full in git". [seen]
- Notes in an untracked folder in the repo (`.jig/project/owner/`): set aside by the owner, 2026-12-17, "something I wanna leave for myself but that doesn't belong in the repo". [seen]
- A walkthrough on the always-read page: rejected by the owner in that repo. It restates other pages' claims, and drifts. [seen: the report]
- One home for notes and reports: rejected because one is deleted when done and the other is kept and cited. [seen]
- Notes in the inbox with `to: owner`: rejected because `jig inbox` moves read messages to `read/`, which would hide a note before the owner acts. [seen]
- Reports under `docs/`: rejected because `docs/` describes the code, and a report describes none. [seen]
- A page called core, or an AGENTS.md section, for promises: rejected by the owner, "I dont think a lone doc called core is a very jig way of holding them". [seen]
- Decision records for promises or for dependency approvals: rejected by the owner, "fixed lists that barely change whereas decisions get appended constantly", and 2026-12-17, "decision records are strictly about what gets built along the way". [seen]
- Invariants staying on each page: set aside by the owner, 2026-12-17, by scattered "I mean across documents rather than in one place and organized, which is what I'd prefer". [seen]
- A `promises` system with a page per kind: more files for five short lists. [assumed]

## Decisions
- The owner, 2026-12-17, on each kind:
  - Guides: "we dont inherently need guides for these, its just when i want a guide, we need to know where it goes, and the first one I wanted was one that spanned systems so it had no one home". Then: "guide: docs/<name>.md beside the pages, listed in the systems map as a guide with Draws on:".
  - Notes: "ask, I'd call this a note, something I wanna leave for myself but that doesn't belong in the repo". Then: "notes: per machine, ~/.config/jig/notes/<repo>/, listed by rig".
  - Reports: "reports and test data definitely need a home, I like .jig/product/reports for that". Then: "data: beside the report it supports, .jig/product/reports/<slug>/".
  - Data: "Test data from something like a gauge in another repo should not be held by that repo, repos should hold their own data when it's necessary to retain. Development artifacts like that are reasonable to keep. If they must be in another project I dont mind if they get committed there but the data should be deleted once it's been copied away."
  - Promises: "promises definitely belongs in product". Invariants: "I think by scattered I mean across documents rather than in one place and organized, which is what I'd prefer. They're useful for future design decisions, should be enforced by rules or testing or code validation of some kind (the latter we dont have yet)." Then: "invariants: a list in promises.md, grouped by system, pages point to their entries".
  - Dependencies: "Dependencies do not belong on decision records, decision records are strictly about what gets built along the way, dependencies can be a simple list builds start from or something. That's what I'd do."
  - Principles: "principles: a metarepo's promises.md holds the family's, and pararepos list only their own".
  - The systems map: "I think that belongs in product not process". Then: "systems map: move it to .jig/product/ in this spec".
  - Every update: "we can test it for compliance to the current standard every update. As long as we build in the proceess of quesitoning everything and being biased towards transitioning to the new style except where there was justification to merit a decision card."
  - Placement: "one spec named homes, in quality-of-life"; the formats reports: "formats docs: hold them now, and land them as reports when the home is built".
  - Then, superseding the notes and reports homes above: "how about a split, then: .jig/notes that tend to persist and .jig/documents that exist until they're injested like reports, and the json file lives in documents. No other homes for that range of files should exist. The promise and all that still go to .jig/product". On notes being tracked: "Yep they have a home now". Then: "In fact, wait... maybe notes and documents go in project", and on `.jig/project/notes/` and `.jig/project/documents/`: "Thats perfect. I think we've found a way for it to keep a lighter copy. Docs should have a commit when they first land so they exist at least somewhere in git. But we could ingest them at any time. So data the reports and data only exist in full in git."
  - The map: "That record is enough. Maybe it could be a json file with entries of records that were in the folder but were deleted (still in git) so all that remains is the map essentially, and the reference for checking".
  - The promises report: "promises survey: keep it in [repo] as its first report, and the homes spec points to it". It is staged in the reporting repo for its `.jig/project/documents/promises-survey.md`: the five kinds with examples across twelve repos, from which this spec takes its sections.
- The owner, 2026-12-18, on the word lists that send a stray to its home, NOTE_WORDS (setup, notes, note, checklist, owner, asks) and REPORT_WORDS (report, reports, research, findings, analysis, audit, results): "Keep both lists".
- These answers settle the promises shape the earlier spec left open: one file, `promises.md`, now with Invariants as a fifth section.
- Builds on, merged: `doc-homes` (2026-11-05), the Homes list and survey's stray check; `project-product-boundary` (2026-11-11), product context under `.jig/product/`; `bug-process-in-pages` (2026-11-17), the test that places a kind by its reader; the inbox (2026-11-17), whose Waiting on you listing notes join; `systems-map` (2026-12-01), the systems a guide spans; `staged-attachments` (2026-12-14). [seen: the handoff notes on trunk]
- `bug-owner-docs`, specced and never built, was rolled into cross-system-guides; its asks folder becomes `.jig/project/notes/`.
- Interpreted: "it stays in process" means staging stays where it is, `.jig/project/staging/`, apart from documents.
- Interpreted: the formats reports' own Placement line above ("land them as reports") is met by their map entries, since the owner's "That record is enough" makes the row status their record.
- Interpreted: a metarepo's `principles` genre pages move into its `promises.md` at update, under Every update.
- Interpreted: a dependency's line carries no date or approval of its own: "a simple list". The owner's word to add one is given as any ruling is, and the line is the record.
- Interpreted: in a metarepo an invariant in `promises.md` keeps the holder rules-metarepo gave it, a decision record in force (`Held by: record NNNN`), and survey reads it as held while that record is in force; the spec's Touches names rules-metarepo for the genres only, so nothing removes that holder.
- Interpreted: what a guide may not restate from its source is a code span that is wholly a number with an optional unit (`5 s`, `30`), a constant's name in capitals with an underscore, and any figure of two digits or more outside a date; a command, a path or a date is the guide's to name, and review catches a constant written another way.
- Interpreted: a promise is one line, `- <id> <the fact>. Why: <why>. Held by: <test `x`, step `x`, the hook, review, or the owner's word>. Since: <date>.`, the spec's one line (id, why, what holds it, when) written as fields the survey reads; a dependency's line is the id, the dependency and `Why:` alone, its holder the section's check step, as the line above says.
- Answered: invariant ids are per repo (`I1`…), not per system, so a pointer from a page stays valid when the entry is regrouped. The owner, 2026-12-18, asking "still mapped to systems or not at all?": the entries stay grouped under their system's heading; only the numbering is per repo.
- No wait on `reported-fixes`: homes builds its own holder read for a promises line. The owner, 2026-12-17: "homes: drop the wait and build its own holder read for promises lines".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
