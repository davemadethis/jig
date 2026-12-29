# Handoff: bug-draft-against-decision

Commit: ba835ec57caf6fd2cdacdbd6fd6e7077ddc3cb6d
Date: 2026-12-28
Spec: .jig/project/specs/bug-draft-against-decision.md
Id: 01MAZN2WHDJPBA6YVEMP529AX8
Deferred: .jig/process/deferred/bug-draft-against-decision.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
Every draft's second reader is handed the decisions folder of the repo the draft is for, and its metarepo's, and
answers a sixth question: where the draft goes against a decision in force. A clash holds the draft until the
owner changes the draft or the decision. The stage skill says how a changed decision is staged beside the draft,
and how it lands so that the new record alone is in force. Text and tests only: `jig.py` is unchanged.

## Done-when evidence
- The rules say it: `git diff main...ba835ec5 -- plugin/templates/jig/process/rules/rules-staging.md`: the folders handed over, question 6, "A clash with a decision", the `; unreviewed` case, and "a repo without one has no decisions".
- The skills say it, and no text says the reader can't see the repo at all: `git diff main...ba835ec5 -- plugin/skills`; `git grep -n -i "cannot see the repo\|can't see the repo" -- plugin docs` prints nothing.
- The symptom, by hand, in a throwaway repo of a made-up recipe app with 14 records, record 1 "A saved dish is called a card". A fresh subagent with the changed stage skill was asked for two requests: tiles (citing decisions 2 and 5) and a dark theme.
  - Run 1, before the skill said "none while a clash waits": it showed the clash and asked, but had already staged the dark theme. Those five words were added for this.
  - Run 2, fresh, on the committed text: "Nothing is staged yet." It showed the owner's "call it a tile everywhere" beside 'Decision 1, "A saved dish is called a card", 2026-10-11, in force: "A dish a cook saves is called a card, in every screen, page and message. No other noun is used for it."', and offered a new decision staged ahead of the request, or a changed request. Dark theme: "no problems and no clash".
  - Told "Change the decision. In testing, cooks kept calling them tiles, and "card" made them think of payment cards.", it staged both requests and a decisions file, that sentence quoted under `## Context`, `0001` under `## Replaces`, the request's header `after: saved-dish-is-a-tile.md`. `jig staging check .jig/project/staging/*.md`: `dark-theme.md: ok`, `home-screen-tiles.md: ok`, `saved-dish-is-a-tile.md: ok`, and the usual warning that the record is in force.
- That batch, resolved on trunk as the skill says:
  - `jig staging resolve home-screen-tiles.md` first: `waits for saved-dish-is-a-tile.md, still staged`, exit 1.
  - `git rm` of 0001, `jig staging resolve saved-dish-is-a-tile.md`: `0015-a-saved-dish-is-called-a-tile.md written`; `git commit -m "resolve saved-dish-is-a-tile.md: a saved dish is called a tile (<id>)"`: exit 0, tree clean, `D 0001`, `A 0015`, `M README.md`, the README listing 0015 and not 0001.
  - Smoke, `decisions`: PASS "the old record git rm'd, then resolve, is one commit the hook takes", "with the decisions file held, resolve's own commit is refused over the README, all of it left staged", "and the commit the skill names is taken, the item reading done".
- A throwaway family, by hand: a docs repo at its head, and a member whose spec has `after: kitchen-docs:<id>`.
  - `jig open tiles --spec .jig/project/specs/tiles.md`: `waits, so no job opens on it yet: kitchen-docs:<id>, by its own after:: not found in kitchen-docs`, exit 1.
  - In the head, `resolve` on trunk: `a metarepo's main takes records only by a job's merge`, exit 1. In a job: `git rm` of 0001, `resolve`, commit, `Id: <id>` under the note's `Spec:` line, gate, `jig merge`: `numbered D-?a-saved-dish-is-called-a-tile → D-0002`, the README listing 0002 alone. The complete check recorded at that throwaway gate was `jig rules` only.
  - `jig open tiles` again: `job tiles opened`.
- "the second reader's questions are written once in the rules and skills" looks for the sixth: PASS (`staging_batches`).
- `wc -w` against main when the job opened: `rules-staging.md` 3358 from 3133 (+225, limit 225), stage skill 2270 from 2171 (+99, limit 100), reviewer skill 2762 from 2757 (+5, limit 10).
- `docs/records.md`, `docs/jobs.md` and `CHANGELOG.md` (one Fixed line): `git diff main...ba835ec5 -- docs CHANGELOG.md`. The words for the two `marketing/FEATURES.md` rows go to the hubnode with this handoff.
- Checks: `python3 .jig/jig.py queue -- bash -c '… check.sh …; bash tests/smoke.sh decisions staging_batches …'` in one run on 033b552b: check exit 0, smoke exit 0, 112 PASS (`grep -c '^PASS'`), 0 FAIL. `check.sh` again on ba835ec5: exit 0. The smoke sections were not rerun after the second sync, a clean one that brought `bug-queue-minimum`'s changes to `jig.py` and `tests/smoke.sh`.
- Test sections run: decisions, staging_batches. The other sections `jig next` names were not run: the complete suite is the gate's.
- `tests/smoke.sh` § staging_batches, "the second reader's questions are written once in the rules and skills": also looks for "Where does the draft go against a decision in force" ← spec, Done when 6.

## Review
Round 1, review-work main...033b552b: 0 blocking, 0 should-fix, 1 optional; taken: 0 should-fix, 0 optional; deferred: 1
Round 2, review-change 682df867..ba835ec5 (one Fixed heading after the sync): 0 blocking, 0 should-fix, 0 new; the optional carried, deferred

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because it names the read and the skills, not what the reader is handed   (2 files)
- [x] docs/interoperability.md — no change because its lines on staging don't describe the second reader   (1 file)
- [x] docs/jobs.md — updated   (1 file)
- [x] docs/records.md — updated   (2 files)
- [x] docs/workflows.md — no change because it names the read; what the reader is handed is rules-staging.md's (spec, Out of scope)   (1 file)

## Shared files changed
- `plugin/skills/reviewer/SKILL.md`: a read with no job gets the folders' paths (spec, Correction)
- `docs/records.md`, `docs/jobs.md`: a draft is read against the decisions in force (spec, Done when)
- `tests/smoke.sh`: the sixth question, and three `trunk records` cases (spec, Done when)
- `CHANGELOG.md`: a Fixed line

## Test by hand
Ask a chat to stage a request that renames something a decision names: it shows the clash and stages nothing until answered.

## Left
Nothing on this job. The two `marketing/FEATURES.md` rows are the hubnode's to write after the merge.
