# Handoff: bug-section-list

Commit: 1b1e848e2085bb662689363a09e1ce9bc06adb51
Date: 2026-12-26
Spec: .jig/project/specs/bug-section-list.md
Id: 01MAREX6126XHCMCBJ8C54C65V
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
`UNITS` in `tests/smoke.sh` holds one unit a line, in the order the sections are defined, so two
jobs that each add a section at different places sync with no conflict. A comment above it says
where a new section goes. `pick` takes the names on one line, which its matches need.

## Done-when evidence
All at 1b1e848e.
- One unit a line, in file order: `bash tests/smoke.sh --list`, sorted, prints the same 88 names before and after; unsorted, it equals the order of the `sec_` definitions. The three joined pairs are as they were.
- The comment is above the list: beside the section nearest its subject, not last, since two jobs that add at one spot still conflict.
- Two branches in a throwaway clone, one adding a section after `survey`, one after `inbox`, each with its name in the list, merged:
  - new form: `merged clean; --list has 2 of the 2 added`, and both sections then run and pass.
  - old one-line form, the same two additions, as the control: `CONFLICT (content): Merge conflict in tests/smoke.sh`, one hunk, on `UNITS=`.
- A section left out of the list, on a copy (`cites` removed): exit 1, `FAIL  section cites is not in UNITS`. A name with no section: exit 1, `FAIL  no section zz_ghost`.
- The complete suite and its time: NOT RUN, so this item is unmet at the handoff. The hubnode ruled that the one complete run on main before the release covers it. Whoever records that run with `jig checked` compares its seconds with the longest of the ten complete checks recorded before it; today those took 4,305 to 15,818 seconds.
- Beyond the spec: with no arguments, on a copy with each unit stubbed to print its name, 85 units start, `SLOW`'s two first, and all 85 print in file order, exit 0.

Sections run: crlf, slash_names, r6_ints (with r6_takes, its pair): 32 PASS, 0 FAIL. `check.sh`: exit 0. Both through `jig queue`.

## Review
- Round 1, review-work main...1b1e848e: 0 blocking, 1 should-fix, 0 optional. Taken: 1 should-fix; deferred: 0. It asked this note to call the complete-suite item unmet, name the run that settles it and give the limit to compare with: done above.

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
- [x] no code changed — nothing to fold in

## Shared files changed
- `tests/smoke.sh`: the list, its comment and `pick`. The comment sat about 8,700 lines above the list; its line on the slowest units now sits above `SLOW`.
- Open jobs at the handoff: `bug-one-judge`, `push-guard` and `usher-skill` change `tests/smoke.sh` but not the list, so none has a line to add. A job that adds a section adds its name on a line of its own, where the section sits in the file.

## Test by hand
Nothing to click: `bash tests/smoke.sh --list` prints the sections in file order.

## Left
Nothing to build. The complete run on main before the release settles the time, as above.
