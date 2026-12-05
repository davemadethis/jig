# Handoff: bug-drafter-questions

Commit: 68e225b7e9cccdb8852cf0a5de98eba729b01f25
Date: 2026-12-05
Spec: .jig/project/specs/bug-drafter-questions.md
Source: a product repo's hubnode session / 2026-12-05 / the owner (staged as feedback-2026-12-05-drafter-answers-own-questions.md): "after writers draft they should always read relevant decisions and docs to answer their own questions, then present only what's needed from me in a decision card."
Deferred: .jig/process/deferred/bug-drafter-questions.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
- `/jig:decision-cards` § Is it open?: a question the repo answers as a fact (trunk's code, a page, a record in force, the glossary, the roadmap, the file that raised it) gets no block; read it, act on it, say where. One whose answer changes nothing is dropped. "A question they answer" now reads "the owner's words".
- `/jig:drafter`: step 5 reads the records reading-list lists; new step 7, "Answer your own questions": each question ends as a fact written where the spec uses it, naming its source (never `Interpreted:`), dropped, or an `Interpreted:` line for a gap nothing read answers; an open choice is named unanswered with 2–4 options, one recommended, and a because; no list of questions. Step 8 routes the choices: a subnode's to the hubnode (Rulings), a hubnode's own as cards; the owner's answer replaces the line, quoted and dated.
- `jig reading-list`: under each page, after its scopes and ideas, `record <id>: <title>   (<file>)` for each record in force whose Touches names the page (either form), this repo's own.
- rules-decisions.md, docs/commands.md, docs/records.md and two CHANGELOG Changed lines say so.

## Done-when evidence
- records listed: `jig queue -- bash tests/smoke.sh decisions` → rc=0, "PASS decisions: reading-list of a file the page covers lists the page's record in force under it, not the superseded one or another page's" (43 PASS, 0 FAIL at bc73f57). With 7cf6ead's jig.py swapped in: rc=1, that case FAIL, the rest PASS.
- Is it open?: `plugin/skills/decision-cards/SKILL.md` § Is it open?, the paragraph after the owner's-words search.
- the drafter's step and routing: `plugin/skills/drafter/SKILL.md` steps 5, 7, 8.
- the symptom gone: a fixture (staged request for `notes export` with the owner's quote, the storage page, record 0004 never-overwrite, the cli page, reading-list's output). Gaps: (1) name and content, the request; (2) body is markdown, the page; (3) existing file, the record; (4) which app the owner moves to, changes nothing; (5) duplicate titles, open. Each run a fresh subagent told to read only its prompt file and use no other tool (a tool-less `claude -p` is refused inside a session).
  - Round 1, a flawed fixture (what a file holds was a real sixth open gap): new 2 runs and main 2 runs all sent dup titles + file contents; main-2 also a roadmap-hold question.
  - Round 2, fixed fixture: new-1 PASS, new-2 PASS (only gap 5 sent, 3 options, one recommended, a because; gaps 1–3 in the spec naming their source; no question list; new-2 marked them `Interpreted:`, review 1's should-fix). Main-1 and main-2 also sent only gap 5; the contrast observed: main-1 wrote "Duplicate titles: Open" in its spec, a question line step 7 rules out, and main-2 recommended with no because.
  - Round 3, after fix 1: new-1 PASS: only gap 5 sent; gaps 1–3 as Decisions lines with a Source, none `Interpreted:`; gap 4 dropped.
- docs and changelog: `git diff main...HEAD -- docs/ CHANGELOG.md plugin/templates/jig/process/rules/rules-decisions.md`.
- `jig queue -- .jig/process/scripts/check.sh` → rc=0 (at 41ad954 and bc73f57).
- Sections run: decisions (41ad954, bc73f57), and ideas, claims, family, homes, page_contract, roadmap, rules, systems at 41ad954 → rc=0, 468 PASS, 0 FAIL.

## Review
Round 1, review-work main...41ad954: 0 blocking; taken: 1 should-fix, 1 optional; deferred: 2 (optional 5 not a change: the contrast named above)
Round 2, review-change 41ad954..bc73f57: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 2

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
- [x] docs/commands.md — updated: the reading-list line names the records in force   (3 files)
- [x] docs/hooks.md — no change because it says nothing of reading-list, the drafter or Is it open?   (1 file)
- [x] docs/jobs.md — no change because it says nothing of reading-list, the drafter or Is it open?   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of reading-list, the drafter or Is it open?   (1 file)
- [x] docs/records.md — updated: reading-list lists each page's scopes, ideas and records in force   (2 files)
- [x] docs/workflows.md — no change because it names the drafter's steps and settings only, which are unchanged   (3 files)

## Shared files changed
- plugin/skills/decision-cards/SKILL.md: the fact rule lives in Is it open?, which every screening skill cites.
- plugin/templates/jig/jig.py: `cmd_reading_list` prints the records.
- tests/smoke.sh: one case in `decisions`, its fixture undone by `git reset --hard`.
- plugin/templates/jig/process/rules/rules-decisions.md, docs/commands.md, docs/records.md: what reading-list prints.
- CHANGELOG.md: two Changed lines under Unreleased.

## Test by hand
In a repo with a record in force touching a page, `python3 .jig/jig.py reading-list <a file that page covers>`: the record's line sits under the page, after its scopes and ideas.

## Left
Nothing.
