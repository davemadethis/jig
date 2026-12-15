# bug-owner-docs: what a session leaves for the owner has a home: asks that wait on the owner, and reports a ruling is made from

Source: a repo on jig, 2026-12-14 (jig-?feedback-2026-12-14-no-home-for-owner-notes): "A note the hubnode writes for the owner has no home, so it lands at the repo's root". The owner, 2026-12-14, there: "on the fact that there was nowhere to put OWNER-SETUP.md (a file I asked for) so it is in root"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-no-home-for-owner-notes.md)
Source: a repo on jig, 2026-12-14: "A report written for the owner has no home". The owner, 2026-12-14, there: "/jig:feedback on the fact that you created docs/research/ to hold this file I asked for, you had nowhere to put a doc that had standing for a staged file but was for the owner (me)"
Source: a repo on jig / 2026-12-14 (staged as owner-report-has-no-home.md)
Scope: 1.0.0/reported-fixes

## Why
1. Why did one file land at a repo's root and another in a made-up `docs/research/`? Each was written for the owner, and `rules-docs.md` (Homes) names no home whose reader is the owner.
2. Why does no home fit? `docs/` is what the code is; a spec is a task in flight; staging and the inbox are inbound, to the hubnode; ideas are one open question each; a decision record decides.
3. Why is that a gap? jig models what comes into the hubnode (staging, the inbox, node messages) but nothing that goes out to the owner except chat, which a long session buries or compaction cuts.

## Givens
- [seen] `plugin/templates/jig/process/rules/rules-docs.md` (Homes): no entry whose reader is the owner. `rules-inbox.md`: the inbox "is one-way, to the hubnode".
- [seen] The two reports' files are two kinds. One is a to-do list for the owner (steps only they can take, choices waiting with recommendations), deleted once done. The other is a research report a job produced, which the owner ruled from and a later spec cites as its reference: it outlives its job.
- [seen] Both reports' repos ran 0.21.0's rules (`b4b470a4e01a`; the other names layout 18), and trunk's Homes is the same.
- [assumed] Other hubnodes meet the same need: one owner, many repos, asks that wait days.

## One layer up
- The inbox is the pattern for the first kind: a folder of one-file messages, never committed, read and done with. A mirror of it, from the hubnode to the owner, follows the same rules.
- Decision records are the pattern for the second: kept, cited by later work, under `.jig/product/`. A report that a ruling rests on is product context, not product code.
- Sibling: `cross-system-guides` and `promises` each give a document kind with no home its home; this is the third such gap, one reader rather than one subject.

## Correction
A correction, two homes:
- **Asks**: `.jig/project/owner/`, one file per ask (`<YYYY-MM-DD>-<slug>.md`), header `to: owner`, `from`, `sent`, `waits on`; never committed, like the inbox; deleted once done. The hubnode writes one whenever it hands the owner steps or choices that outlast a turn, and points to it in chat. `jig rig` lists each under Waiting on you, counted, until it is deleted.
- **Reports**: `.jig/product/reports/<slug>.md`, committed, for a document a ruling is made from (research, a comparison). A spec whose output is one names it in Touches; later specs cite it. Survey neither calls it a stray nor reads it as a page.

## Intent
A session's asks for the owner, and a report the owner rules from, each have a home jig names, so neither lands at the root or in a folder a session made up.

## Done when
- [ ] `rules-docs.md` (Homes) names both homes, each with its reader and lifetime; `jig survey` accepts a file in either, and still lists `OWNER-SETUP.md` at a root as a stray (smoke).
- [ ] A file in `.jig/project/owner/` is never committed: the hook refuses it as it refuses a tracked inbox message (smoke).
- [ ] `jig rig` lists each file in `.jig/project/owner/` under Waiting on you, with its `waits on`, and counts it; with the file deleted it is gone from rig (smoke).
- [ ] The hubnode skill says to write an ask that outlasts a turn there and point to it in chat; `/jig:rig` names the folder.
- [ ] The drafter skill says a spec whose output is a report for the owner names `.jig/product/reports/<slug>.md` in Touches.
- [ ] `marketing/FEATURES.md` has a row for each home, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh homes rig inbox` pass while building.

## Out of scope
- A plugin install in the reporting repo that copies untracked files: that repo's install step, not jig's; the asks folder is untracked like the inbox, and an install that copies the checkout carries both.
- Moving an existing report (a `docs/research/` file) to the new home: the reporting repo's own hand step, which `jig survey` points at by listing it as a stray.

## Touches
- `plugin/templates/jig/process/rules/rules-docs.md` (Homes), `rules-inbox.md` (a line on the mirror)
- `plugin/templates/jig/jig.py` (the hook's untracked folders, `survey`'s homes, `rig`'s Waiting on you)
- `plugin/skills/hubnode/SKILL.md`, `rig/SKILL.md`, `drafter/SKILL.md`
- `docs/` (the pages for homes and rig), `marketing/FEATURES.md`
- `tests/smoke.sh` (`homes`, `rig`, `inbox`)

## Alternatives considered
- One home for both — rejected because one is deleted when done and never committed, and the other is kept and cited; one lifetime can't serve both — this reason is [seen].
- Put asks in the inbox with `to: owner` — rejected because the inbox is read and emptied by `jig inbox` into `read/`, which would hide an ask before the owner acts — this reason is [seen].
- Put reports under `docs/` — rejected because `docs/` describes the code, and a research report describes none — this reason is [seen].

## Decisions
- Interpreted: the folder names `.jig/project/owner/` and `.jig/product/reports/` are the investigator's; the owner names them.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
