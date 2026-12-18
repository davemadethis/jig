# Handoff: cards-every-turn

Commit: 0796b9055a9ce2b03cf4f9f897a032922dd50580
Date: 2026-12-18
Spec: .jig/project/specs/cards-every-turn.md
Id: 01MA26XHVKQK2CNF34QY0XMZFX
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
`/jig:decision-cards` is now `/jig:decide` (`plugin/skills/decide/`), drawn only when the owner calls it. Each block reads What, Why and How, then its options (recommended first), then Elaborate, Hold and Other (a text box answering `on <item>: <text>`). Items are grouped and ordered by what could start first; Held closes the card. The text form matches.
Is it open? tries the sources first, weighs newer rulings, writes options first, rules a one-answer reading as `Interpreted:` (worked example), and takes the cheapest route the rules allow unasked. New section Once asked: a question is asked once and held open.
Hubnode: full list once per session, then only what changed; a card ends the turn with no question box; Rulings rule one-answer readings; tables asked once. Subnode and `jig open`'s kickoff: a one-answer reading is `Interpreted:`, named in the report. Drafter and retro ask once, on a card only when the owner calls. Rig's "not now" is Hold. Every `/jig:decision-cards` reference reads `/jig:decide`; CHANGELOG Unreleased lines added.


## Done-when evidence
- When a card is drawn, The card, Grouped and ordered, Only real choices, Asked once, rig's Hold: `python3 .jig/jig.py queue -- bash tests/smoke.sh decide stubnode` → 95 PASS, 0 FAIL, rc=0 (section decide, 11 checks, one per Done-when group; stubnode's report-after-each-step check updated to the new wording).
- The card's script: served from 127.0.0.1 in the browser pane: headings Merges / Releases / Held, 3 text inputs, 9 What/Why/How labels; Other filled `on item ids: only for specs`, a second click cleared it, Fill sent one reply joined by `; and`. `node --check` on the script: ok.
- The command: `grep -r decision-cards plugin docs` finds nothing (smoke decide); `claude plugin validate ./plugin` → ✔ Validation passed.
- Every part: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` → rc=0. docs/commands.md and CHANGELOG.md updated; FEATURES rows landed by the hubnode in the trunk checkout (marketing/ is untracked there).
- systems.json's `decision-cards/**` glob → `decide/**`: the hubnode's, on trunk at merge (R5).
- Sections run: decide, stubnode.


## Review
Round 1, review-work bb575c1c: 1 blocking (drafter steps 8 and 9 and the hubnode's table line drew a card on their own) — fixed; taken: 2 should-fix (retro's batches wording; the kickoff's one-answer carve-out in jig.py), 1 optional (an ungrouped item headed "Other"); deferred: 0
Round 2, review-change bb575c1c..0796b905: 0 blocking; nothing left; deferred: 0
Deferred: none


## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: the `/jig:decide` line says what the card is and that it draws only on call   (12 files)
- [x] docs/data.md — no change because it names no card, question flow or skill changed here (grep for decision card, decide, not now, Interpreted: none)   (1 file)
- [x] docs/hooks.md — no change because its one line on owner questions (line 70, unanswered messages) still holds   (1 file)
- [x] docs/jobs.md — no change because it does not quote the kickoff's question line or the card   (2 files)
- [x] docs/metarepos.md — no change because its question line (33) is about pararepos waiting, untouched   (2 files)
- [x] docs/records.md — no change because it names no card or question flow; Interpreted: lines in specs are unchanged   (4 files)
- [x] docs/workflows.md — no change because lines 37 and 127-130 (a node asks what the repo leaves open; rig asks one batch) still hold   (6 files)

## Shared files changed
- plugin/skills/decision-cards/SKILL.md → plugin/skills/decide/SKILL.md: the rename and the new card.
- plugin/skills/{hubnode,subnode,rig,drafter,retro}/SKILL.md: the rules the spec changes.
- plugin/skills/{release,send,stage,stubnode}/SKILL.md: the rename only.
- plugin/templates/jig/jig.py: one sentence added to `jig open`'s kickoff (lines 2221-2224).
- tests/smoke.sh: new section `sec_decide` before git_env, `decide` appended to UNITS, one stubnode grep updated.
- docs/commands.md (common), CHANGELOG.md (Unreleased lines), the spec's Touches (common).


## Test by hand
Both are the owner's, from the spec:
- In a jig repo in the Claude desktop app, call `/jig:decide` with three questions open: one card is drawn. Elaborate one, hold one, answer one by Other: the next card shows the elaborated item first and the held one under Held, and the Other answer was acted on.
- In a hubnode session with three questions asked and unanswered, a turn that raises a fourth shows only the fourth, and the next turn, with no state moved, shows none. A worker's reading with one realistic answer comes back as an `Interpreted:` line, not a question.


## Left
Nothing on the job. At merge, the hubnode's: systems.json's `plugin/skills/decision-cards/**` → `plugin/skills/decide/**`, and the workflow system's `decide` test.
