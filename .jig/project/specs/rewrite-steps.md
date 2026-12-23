---
id: 01MAHJAEWT6ACCYQWPF2HB4VP6
kind: spec
target: this
change: new
destination: .jig/project/specs/rewrite-steps.md
source: a repo on jig, 2026-12-17 (feedback-2026-12-17-rewrite-leaves-dead-commits.md)
joined-from: 01MA3H7KKZEBSEST4X8SHE73MG
---
# rewrite-steps: after a history rewrite, the one commit that keeps jig's reads alive

Source: a repo on jig, 2026-12-17: "A history rewrite leaves notes naming commits that are gone": "24 handoff notes still named the old ones on their `Commit:` lines, so their items read as never ended, and the new checker refused 12 closed specs' holds."
Rests on: none

## Why
1. Why did the checker refuse closed specs' holds? Their notes' `Commit:` hashes died in the rewrite, so their items read as never ended.
2. Why does that follow? A note counts once its `Commit:` is in trunk's history (`Snapshot.landed`), and a rewritten commit isn't.
3. Why was nothing fixed? The push refusal says "clean the history" and names no step after the rewrite; only one spec's runbook does.

## Givens
- Notes' `Commit:` at trunk: read by `ended_items`, `completing_notes`, `finished_specs`, `carrier_at`, `note_carrying` and a pararepo's end messages. When it's gone, holds are refused, finished specs don't close, and ends aren't sent. [seen, reproduced]
- An open job's newest note's `Commit:`: read by gate, merge and next. A rewrite with a job open breaks that job. [seen]
- A record's `idea NN (<commit>)`: M2 judges it only when the record is added (`jig.py`, `record_rules`, `if p in old: continue`), so a rewrite leaves it harmless. A documents-map entry's `commit` is the same (`documents_rules` checks only entries new to trunk's map). [seen, reproduced]
- `.git/jig/reviewed.log` and `checked.log` are untracked: a rewrite on a fresh copy starts without them. [seen]
- After the rewrite, one trunk commit that rewrites the notes' hashes passes the hook without `--no-verify`. [seen, reproduced]

## One layer up
The push refusal and history-cleanup's runbook lead to the same rewrite. Only the runbook names the step after it, and the runbook closes with its spec. The rulebook paragraph the refusal comes from is the lasting home, and it keeps the split jig already has: jig says what to rewrite, `git filter-repo` and the owner do it.

## Correction
The rule states the step, and `privacy history --replacements` names it. jig rewrites nothing.

## Intent
A repo that rewrites its history knows, from the rule its push refusal cites, the one commit that keeps jig's handoff notes naming live commits, and makes it without `--no-verify`.

## Done when
- [ ] `rules-workflow.md`, What a push may hold, says in one paragraph:
  - a rewrite runs with no job open;
  - right after it, one trunk commit rewrites each hash a handoff note's `Commit:` line names, full or short, from `git filter-repo`'s commit map; a record's `idea NN (<commit>)` stays, since M2 checks it only when the record is added;
  - a complete check is recorded on the rewritten trunk before the next release.
- [ ] `jig privacy history --replacements` ends by naming that paragraph. The `sec_privacy` smoke asserts the line.
- [ ] A smoke case in a section trim keeps:
  - a held item is ended by a note;
  - every commit is rewritten, and the next commit is refused, naming the item;
  - one commit rewriting the note's `Commit:` to its new hash passes the hook with no `--no-verify`.
  - This is the symptom the report describes, and the hand step that fixes it.
- [ ] `docs/hooks.md`'s refused-push paragraph and `docs/commands.md`'s `privacy history` line say what the printed line says, and nothing more.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass.

## Out of scope
- A command that reads filter-repo's commit map and rewrites hashes: rejected by history-cleanup's Alternatives ("A rewrite command inside jig — rejected because migrations are by hand").
- The pushed 0.22.0 tag's notes: tags are history. No reader judges state from an old tag's notes.
- Hashes quoted in specs' and records' prose: nothing reads them. history-cleanup's runbook updates or drops them.

## Touches
- `plugin/templates/jig/process/rules/rules-workflow.md` (What a push may hold)
- `plugin/templates/jig/jig.py` (`privacy_history`'s last printed line)
- `docs/hooks.md`, `docs/commands.md`
- `tests/smoke.sh` (`sec_privacy`, and the case above in the section that holds `holds_rules`' cases)

## Alternatives considered
- A remap step inside jig that reads filter-repo's commit map and rewrites every hash — rejected because history-cleanup's Alternatives rule out a rewrite command inside jig ("migrations are by hand: jig writes the search and the replacements … and `git filter-repo` does the rewrite") — reason is [seen]
- A landed note judged by its presence in trunk's tree, not by its `Commit:` — rejected because it changes what "done" means in every repo to save one hand commit after a rare rewrite, and leaves the open-job and idea-commit readers as they are — reason is [seen]; what the `Commit:` check still guards (cherry-picked or squashed notes) is [assumed]
- The step only in history-cleanup's runbook — rejected because the push refusal sends any repo on jig to a rewrite, and that spec's steps close with it ("nothing outlives it") — reason is [seen]

## Decisions
- The owner, 2026-12-23: "keep judging a note by its Commit: line; and point history-cleanup's line at rewrite-steps". A note counts as landed by its `Commit:` line, as today; the remap stays a hand step, as history-cleanup ruled.
- The owner, 2026-12-23: "use (c)". M2 checks a record's idea commit only when the record is added; the rule rewrites handoff notes' Commit: lines only.

## Roles
