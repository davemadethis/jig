# Handoff: one-header-reader

Commit: c7c9963bc3f360ed1bbbe5ccd31b5d0abe94c4b0
Date: 2026-12-25
Spec: .jig/project/specs/one-header-reader.md
Id: 01MA26XHVV337FE8E7NF1EKANA
Deferred: .jig/process/deferred/one-header-reader.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`item_header` reads every `---` header jig writes; `read_staged` and `read_inbox` call it. `header_list` reads every list key (`after`, `split-from`, `joined-from`, `into`) and hands back each entry as written; `after_names` gives an entry its meaning. A value not on one line (a block list, an open bracket, a key given twice) is refused, naming its key, by `jig staging`, its `check` and `resolve`, `jig inbox check` and the commit hook. `parse_record` strips a matched pair of quotes only.

## Done-when evidence
- One reader and one list helper: smoke `staging_batches`, "header: a quoted id, a bracketed list, a block list and a value holding a quote read the same ..." PASS; it holds a `<repo>:<item id>` whole and 16 ways to write a wait on two files.
- A block list refused, naming the key: PASS in `staging_batches` ("staging check: a block list is refused"), `items` ("the hook refuses an item whose header holds a block list") and `inbox` ("inbox check: a block list is refused").
- `parse_record`: `decisions`, "a foreign ADR's front matter loses a matched pair of quotes only" PASS; `title: He said "no"` keeps its last quote.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: rc=0. The suite has no `records` section, so that case is in `decisions`.
- Test sections run, at 1f9896c1 (c7c9963b after it changes one line of rules-inbox.md): `staging staging_batches items inbox decisions` rc=0, 293 PASS; `rig family_items cites` rc=0, 110 PASS; no FAIL.

## Review
Round 1, review-work to ea570234: 0 blocking; taken: 2 should-fix, 2 optional; deferred: 0.
Round 2, review-change ea570234..c7c9963b: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 3 (2 should-fix, 1 optional).

## Fold-in
- [x] docs/commands.md — no change because it says `staging check` and `inbox check` check headers, and never how a header is read   (1 file)
- [x] docs/data.md — no change because it says nothing of how a header is read, which is all this changed in the code it covers   (1 file)
- [x] docs/hooks.md — no change because it says nothing of how a header is read, which is all this changed in the code it covers   (1 file)
- [x] docs/jobs.md — no change because it says nothing of how a header is read, which is all this changed in the code it covers   (1 file)
- [x] docs/metarepos.md — no change because it says nothing of how a header is read, which is all this changed in the code it covers   (2 files)
- [x] docs/records.md — no change because it says nothing of how a header is read, which is all this changed in the code it covers   (2 files)
- [x] docs/workflows.md — no change because it says nothing of how a header is read, which is all this changed in the code it covers   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: the readers, the list helper and the refusals.
- tests/smoke.sh: cases in `staging_batches`, `items`, `inbox` and `decisions`.
- plugin/templates/jig/process/rules/rules-staging.md: how a header's fields and lists are written. rules-inbox.md: one line, what `inbox check` refuses.
- CHANGELOG.md: one Breaking line under Unreleased.

## Test by hand
Stage a file whose header has `after:` with `- a.md` on the next line: `jig staging check <file>` refuses it, naming `after`. Write `after: a.md` instead while a.md is staged: `jig staging resolve` waits for it.

## Left
Nothing on the spec. Round 2's three findings are deferred to the release's retro (Deferred file). `after_names` cuts a roadmap ref (`alpha/host`) to a file name; `roadmap-waits` gives refs their meaning there.
