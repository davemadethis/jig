# Handoff: designer-evidence-and-direction

Commit: fdec776d33661947fb0ef722c8d4e2e5f709c1a9
Date: 2026-11-28
Spec: .jig/specs/designer-evidence-and-direction.md
Source: Cowork session (the design session for Maige-Familiar, the owner with Claude) / 2026-11-25 / Dave (staged as designer-evidence-and-direction.md)
Review: tier 2, effort 3
Ran: claude-opus-5-5 at medium
Review-change: tier 2, effort 3
Review-change ran: claude-opus-5-5 at medium

## Built
- `plugin/skills/designer/SKILL.md`: a new section, "Evidence, direction and disagreement", before "The folder". It carries the spec's text as written, all 13 points. Its opening says a designer reaches a repo "only by staging files and by its inbox", following the spec's amended text (d15dc42).
- Starting list: "when sources disagree, the code on the repo's trunk wins first" is replaced by a pointer to the new section.
- Habits: "Bring a contradiction to the owner with both texts, and don't settle it yourself." is replaced by "Bring a disagreement to the owner with both sides and the side you would take; pause only what depends on it." (points 6 to 8).
- The record: "where the authoritative text lives" now reads "where each text it rests on lives" (the spec's last Interpreted line; open with the owner, see Left).

## Done-when evidence
- Section with the thirteen points: `grep -c '^[0-9]*\. \*\*' plugin/skills/designer/SKILL.md` → `13`. On a roadmap that disagrees with what the owner said last week, points 1, 6, 7 and 8 tell the reader to bring both sides to the owner with dates and a view, and to pause only that part.
- Starting list: `grep -n "trunk wins" plugin/skills/designer/SKILL.md` → no output; the line now names the new section.
- Habits: the "Bring a contradiction…" line is gone; its replacement agrees with points 6 to 8.
- rules-inbox.md Designers, docs/glossary.md Designer, docs/metarepos.md "Design sessions": read; each says a designer reaches its repo by staging and the inbox and never edits it, which matches the section. Left unchanged.
- `grep -rnE 'Maige|maige|Daisy|daisy|"E-' plugin` → no output, exit 1.
- `claude plugin validate ./plugin` → `✔ Validation passed`; `python3 .jig/jig.py queue -- .jig/scripts/check.sh` → exit 0 (at fdec776).
- `bash tests/smoke.sh`: not run in this session. The full suite is the check role's, at the gate. No smoke grep matches a removed line (`grep -n "trunk wins\|Bring a contradiction\|authoritative text" tests/smoke.sh` → no output), so no section was touched.

## Review
1. review-work at d972547: 1 blocking, 0 should-fix, 2 optional. Taken: 0 should-fix, 0 optional; deferred: 2.
   - Blocking: the section's opening said a designer "reaches a repo only by staging files", which contradicted the skill's own inbox path, the glossary, docs/metarepos.md and rules-inbox.md. The owner, 2026-11-28: "Yes, amend it". The spec's text was changed to "only by staging files and by its inbox" (d15dc42), and SKILL.md now matches it (fdec776). Point 12 is unchanged.
   - Optional (1), deferred: point 11 (keep both texts) sits beside the record's "current"/"does not copy" wording. Row in deferred.md.
   - Optional (2), deferred: the reworded record line waits on the owner's ruling (Q2). Row in deferred.md.
2. review-change at fdec776: 0 findings. Taken: 0 should-fix, 0 optional; deferred: 0.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because it says only that `/jig:designer <repo>` makes the chat a designer and `jig designer <repo>` sets up its folder, neither of which changed   (1 file)
- [x] docs/metarepos.md — no change because its Design sessions paragraph (a designer reaches the repo only by staging files and its inbox, and a metarepo has none) agrees with the new section   (1 file)

## Shared files changed
- `plugin/skills/designer/SKILL.md`: the spec's home for the section. One new section, plus three one-line replacements (the Starting bullet, the Habits bullet and the record sentence). No other section was edited, so the roles-help-holds job's mentions of the role skills are untouched.
- No other shared file was changed: rules-inbox.md, docs/glossary.md, docs/metarepos.md and tests/smoke.sh needed nothing.

## Test by hand
- Start a design session with `/jig:designer <repo>`. Tell it something that a roadmap item in the repo contradicts. It should show both sides with where each is written and its date, say which is newer, say which side it would take and why, and pause only the part that depends on it.

## Left
- Two readings are still open with the owner, both from the spec's Interpreted lines:
  - Q1: whether a sent inbox reply ("the sent reply is the approval") settles a thing the same way as a request to stage it. My reading is yes, and I added no text; the hubnode says no change until the owner rules otherwise.
  - Q2: the record line now says "where each text it rests on lives" instead of "where the authoritative text lives", since under point 1 no text is authoritative for a designer. It is kept until the owner rules, and reverting it is one line.
- Nothing else on this job.
