---
id: 01MA26XHVV337FE8E7NF1EKANA
kind: spec
target: this
change: new
destination: .jig/project/specs/one-header-reader.md
source: the owner, 2026-12-09 (jig-?formats-1.0.0-greenfield), on the chat's proposal: "yesss one reader sounds like the way to do this, an excellent example of the simplification I want to bring to jig. ... I approve of these changes." And: "the first table, for scope 1.0.0".
---
# one-header-reader: one function reads every header jig writes, literally

Source: the owner, 2026-12-09 (jig-?formats-1.0.0-greenfield), on the chat's proposal: "yesss one reader sounds like the way to do this, an excellent example of the simplification I want to bring to jig. ... I approve of these changes." And: "the first table, for scope 1.0.0".

What was approved, as the chat wrote it: a flat header, `---` lines around `key: value` lines, one field per line, split at the first colon, values literal strings, nothing coerced or nested; a list is one comma-separated line, read by one list helper that strips the brackets and quotes models write; one reader for what jig writes or templates; `parse_record` keeps its lenient reading only for foreign ADRs, with its `strip` fixed to remove a matched pair; anything nested is JSON; a block list in a jig-written header is refused ("write `a, b` on one line").

## Intent
Every `---` header jig writes or templates (items, inbox messages, the message pickup, record templates) is read by one function, so one header has one reading, and a block list is refused rather than dropped.

## Done when
- [ ] One function reads a header; `item_header`, `read_staged`, `read_inbox` and the message pickup call it, and `after_names` becomes the one list helper every list key uses (smoke: the four cases the chat ran, a quoted id, a bracketed list, a block list, a value holding a quote, read the same through every caller).
- [ ] A block list in a jig-written header is refused by `jig staging check` and the hook, naming the key: "write `a, b` on one line" (smoke).
- [ ] `parse_record` reads a foreign ADR's header as before, and its `strip` removes a matched pair of quotes only (smoke: `title: He said "no"` keeps its last quote).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `staging`, `inbox` and `records` smoke sections pass while building.

## Out of scope
- Changing any file's format: only how headers are read.
- The rest of the greenfield table: rows 2 to 4 are `standards-rulesets`', row 5 is `check-records`', row 6 (a board's Components and Wiring as JSON) is a cut candidate for the owner, and row 7 changes nothing.

## Touches
- `plugin/templates/jig/jig.py` (`item_header`, `read_staged`, `read_inbox`, the message pickup, `after_names`, `parse_record`, `jig staging check`, the hook's item check)
- `tests/smoke.sh` (`staging`, `inbox`, `records`)

## Alternatives considered
- A YAML parser: rejected by the owner's approval above; jig has none and needs none. [seen]
- Leave the readers and fix each one's bugs: rejected, since four loops give three readings of one header. [seen: the chat's run of 0.20.0's readers]

## Decisions
- Interpreted: the owner's "I approve of these changes" covers refusing a block list, the chat's one recommended fork.
- Interpreted: a quoted value that reads differently after this (its quotes now kept by every reader, or stripped as a list item) is checked in each repo by hand at its next update; no repo was found relying on it, and none was searched.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
