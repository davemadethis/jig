---
id: 01MA26XHVP3P1AAD9625VV6G2E
kind: spec
target: this
change: new
destination: .jig/project/specs/cross-system-guides.md
source: the owner, jig hubnode session, 2026-11-30 (staged as cross-system-guides.md)
joined-from: 01MA2X537R222GK3WRDCNNW97Q, 01MA26XHW2GMDYRSQJF8XGAKKH, 01MA2X53JP2MVYNYANCYGJ3F30
---
# cross-system-guides: a walkthrough across systems, an ask that waits on the owner, and a report the owner rules from each have a home

Source: the owner, jig hubnode session, 2026-11-30 (staged as cross-system-guides.md)

Source: the owner, 2026-11-30, in a repo on jig (jig-?feedback-2026-11-30-cross-page-docs): "I agree restating there could drift... let's just revert and take it out of core. File a /jig:feedback that there's no safe place to store meta-documentation that covers multiple docs and could drift".
Source: a repo on jig / 2026-11-30 (staged as feedback-2026-11-30-cross-page-docs.md)
Source: the owner, 2026-11-30, in jig's hubnode session, on whether it should fold into `systems-map`: "agreed on both, a new spec and a fold in." Then: "Settled, finalize all specs."
Source: the owner, 2026-12-09, in a repo on jig (jig-?feedback-2026-12-09-promises-home), on that repo's always-read page: "I think part of the issue for me is "core" doesn't mean much anymore", and "I dont think a lone doc called core is a very jig way of holding them".
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-promises-home.md)
Source: a repo on jig, 2026-12-14 (01MA26XHW2GMDYRSQJF8XGAKKH): "A note the hubnode writes for the owner has no home, so it lands at the repo's root". The owner, 2026-12-14, there: "on the fact that there was nowhere to put OWNER-SETUP.md (a file I asked for) so it is in root"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-no-home-for-owner-notes.md)
Source: a repo on jig, 2026-12-14: "A report written for the owner has no home". The owner, 2026-12-14, there: "/jig:feedback on the fact that you created docs/research/ to hold this file I asked for, you had nowhere to put a doc that had standing for a staged file but was for the owner (me)"
Source: a repo on jig / 2026-12-14 (staged as owner-report-has-no-home.md)
Source: the owner, 2026-12-15, in jig's hubnode session, on `feedback-2026-12-14-no-home-for-owner-notes.md`: "that feedback belongs with cross-system-guides and should reference already done specs for reports and owner docs, they should get rolled into one, look for other feedbacks on that same recurring issue to bundle in"

## Intent
Three kinds of document jig gave no home each get one it names. A guide explains something across several systems, and is checked against the pages it draws on. An ask holds steps or choices a session leaves for the owner, and is deleted once done. A report is something the owner rules from, and later specs cite it. None of them lands at a repo's root, on the always-read page, or in a folder a session made up.

## Done when
From cross-system-guides:
- [ ] A guide is `docs/guides/<name>.md`, from `templates/guide.md`. Its header line `Draws on:` lists the page § sections it explains. `systems.json` lists guides apart from systems: a guide covers no code, and `rules-systems.md` says where they live (smoke).
- [ ] When a change's systems include a section a guide draws on, the handoff's fold-in gains a line for that guide ("still true?"), and the gate refuses it unanswered, as it does a page's line (smoke).
- [ ] The hook refuses a guide that states a figure, a constant's name or a quoted limit that one of its sources holds, naming the source. A guide's anchors are checked like any link (smoke).
- [ ] A guide may hold a diagram as source, SVG or Mermaid, in the repo, under the same `Draws on:` check.
- [ ] Guides are never always-loaded, and `jig reading-list` lists one only when a job touches a section it draws on.
- [ ] `marketing/FEATURES.md` has a row for guides, before the code. `docs/` describes them.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building.

From bug-owner-docs:
- [ ] `rules-docs.md` (Homes) names both homes, each with its reader and lifetime; `jig survey` accepts a file in either, and still lists `OWNER-SETUP.md` at a root as a stray (smoke).
- [ ] A file in `.jig/project/owner/` is never committed: the hook refuses it as it refuses a tracked inbox message (smoke).
- [ ] `jig rig` lists each file in `.jig/project/owner/` under Waiting on you, with its `waits on`, and counts it; with the file deleted it is gone from rig (smoke).
- [ ] The hubnode skill says to write an ask that outlasts a turn there and point to it in chat; `/jig:rig` names the folder.
- [ ] The drafter skill says a spec whose output is a report for the owner names `.jig/product/reports/<slug>.md` in Touches.
- [ ] `marketing/FEATURES.md` has a row for each home, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh homes rig inbox` pass while building.

From the reports (each item stated above; none adds a line):
- feedback-2026-11-30-cross-page-docs, issue 1: the fold-in line for a guide and the gate's refusal, the refused figure, the broken anchor: cross-system-guides' items 2 and 3. Its issue 2 (what the always-read page may hold) is dropped by the Decisions line below.
- feedback-2026-12-14-no-home-for-owner-notes, § 5: Homes names the home and survey accepts it (bug-owner-docs' item 1); the hubnode writes there and points to it in chat (item 4); rig lists it until deleted (item 3); a test that survey accepts it, it is never committed and it shows in rig (items 1 to 3, smoke).
- owner-report-has-no-home, What's missing (it has no done-when): a home whose reader is the owner, which later specs may cite (bug-owner-docs' item 1); a spec whose output is one names it in Touches (item 5); survey neither calls it a stray nor reads it as a page (item 1). Its last suggestion, `jig update` saying where an existing one moves, is out of scope below.

## Out of scope
- Writing any repo's guides: each repo's own work does that.
- Generating diagrams from code.
- What an always-read page may hold: a repo's principles and hard rules get their home in `promises`.
- A plugin install in the reporting repo that copies untracked files: that repo's install step, not jig's; the asks folder is untracked like the inbox, and an install that copies the checkout carries both.
- Moving an existing report (a `docs/research/` file) to the new home: the reporting repo's own hand step, which `jig survey` points at by listing it as a stray.
- A command that steps the owner through an ask one step at a time: the staged request `walkthrough.md`, which builds a command, not a home.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: the systems map's reader, the fold-in, the hook's page checks and its untracked folders, `reading-list`, `survey`'s homes, `rig`'s Waiting on you
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-docs.md` (Homes), `rules-inbox.md` (a line on the mirror)
- `plugin/templates/jig/process/templates/guide.md` (new)
- `plugin/skills/hubnode/SKILL.md`, `rig/SKILL.md`, `drafter/SKILL.md`: procedures an agent runs, so a skill by the test in `rules-docs.md` (Homes)
- `tests/` (the modules' test files; `tests/smoke.sh` `homes`, `rig`, `inbox`)
- `docs/` (the pages for homes, guides and rig), `marketing/FEATURES.md`

## Alternatives considered
- A walkthrough on the always-read page: rejected by the owner in that repo. It restates other pages' claims, and drifts. [seen: the report]
- A list of links with no explanation: rejected, because what the owner found useful was the written walk and the diagram. [seen: the report]
- One home for asks and reports — rejected because one is deleted when done and never committed, and the other is kept and cited; one lifetime can't serve both — this reason is [seen].
- Put asks in the inbox with `to: owner` — rejected because the inbox is read and emptied by `jig inbox` into `read/`, which would hide an ask before the owner acts — this reason is [seen].
- Put reports under `docs/` — rejected because `docs/` describes the code, and a research report describes none — this reason is [seen].
- Reports as guides under `docs/guides/` — rejected because a guide is checked against the pages it draws on and a report draws on none; its standing comes from the ruling made from it — this reason is [seen: owner-report-has-no-home].

## Decisions
- Builds on, merged: `doc-homes` (2026-11-05, `.jig/process/handoffs/doc-homes-2026-11-05-2.md`), the Homes list and survey's stray check, which each home here joins; `project-product-boundary` (2026-11-11, `project-product-boundary-2026-11-11.md`), product context under `.jig/product/` and the work under `.jig/project/`, so reports go under the first and asks under the second; `bug-process-in-pages` (2026-11-17, `bug-process-in-pages-2026-11-17.md`), the test under Homes that places a kind by its reader; `rigger` part 1 (2026-11-17, `rigger-2026-11-17.md`), the inbox whose untracked one-file messages the asks folder mirrors; `systems-map` (2026-12-01, `systems-map-2026-12-01.md`), the systems a guide spans. [seen: the handoff notes on trunk] This replaces cross-system-guides' line "Builds after `systems-map`", which has merged.
- Interpreted: "already done specs for reports and owner docs" means `bug-owner-docs`, which is specced and held in 1.0.0/reported-fixes but not built: no handoff note names it, `jobs.json` has no job for it. It is rolled in here, with both owner-doc reports it already joined, not cited as built. The merged specs above are what is built.
- Interpreted, open for the owner: where this spec is held. (a) **1.0.0/reported-fixes**, recommended, because `bug-owner-docs` was held there on the owner's word, and moving it back to No phase would defer a fix the owner placed; (b) No phase, where cross-system-guides waits, reading "belongs with cross-system-guides" as the place too. Built as (a) until the owner answers.
- Interpreted: "rolled into one" makes one spec and one job, keeping three homes, because each has its own reader and lifetime (Alternatives above).
- Interpreted: the home is `docs/guides/`, as the report proposes. `docs/flows/` would also fit.
- Interpreted: the folder names `.jig/project/owner/` and `.jig/product/reports/` are the investigator's; the owner names them.
- Interpreted: the line saying what the always-read page may hold (principles, hard rules, stack, layout) is dropped. The owner's words on 2026-12-09, above, reject a lone core page as the home for principles and hard rules, which `promises` gives a home of their own; guides, `Draws on:` and the fold-in stand.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
