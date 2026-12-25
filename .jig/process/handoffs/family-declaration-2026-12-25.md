# Handoff: family-declaration

Commit: 09cc4ee81627d8109a39b2c53f9244a6a5c0a81c
Date: 2026-12-25
Spec: .jig/project/specs/family-declaration.md
Id: 01MAK8DZY8VHCBH73YASNBZA5X
Deferred: .jig/process/deferred/family-declaration.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
A repo's config says only `docs_only`, `head` and, in the head, `family`. `jig.py` derives meta, para and ortho from them (`docs_only`, `kind_of`) and reads each family from the listed repos' trunk configs (`family_heads`, `family_record`). `kind`, `type`, `members` and the older `meta`, `paras`, `pair` and `side` are refused at commit with their hand steps; while trunk's config holds one, every other commit, push, release and export refuses. `jig repos family` and the registry's family names are gone. `rules-repos.md` went from 78 lines to under 50. Decision 0005 is replaced: a member shares its head's schema name.

## Done-when evidence
Smoke output is PASS counts, with no FAIL in the last run of any section.

- `kind`, `type` and `members` refused, each named: smoke `kinds`, one case each.
- Three repos, one family of three, the registry holding names and paths only: smoke `repos`.
- Head not on this machine, `jig rig` and `jig status` name it: smoke `repos`.
- One function each for docs-only and meta/para/ortho, no `kind` read, no `meso` or `poly`: smoke `kinds`, a source search.
- A docs-only repo refuses code, a repo whose head holds code is an ortho and commits code: smoke `families`.
- `jig export` writes each of `publics`: smoke `export`.
- A schema other than the head's refused, naming both; a member with no database not asked: smoke `data`.
- Same head plain, any other its token: smoke `privacy`.
- `rules-repos.md` states the three keys and the derived names, and is shorter.

Run at the reviewed commit or on the review's fixes: `check.sh` exit 0; families, data, kinds, repos (128 passed); moves, touches, update (145 passed); privacy, export, family, ideas_labels (179 passed). Run on the code before those fixes, and not since: move, family_items, ideas_meta, roadmap, roadmap_edit, phase_types, touches_terms; designer, board_split, boundary, entry_globs, feedback, findings, glossary, homes, meta_docs, metarepo, pararepo, r6_ints, removals, report_fixes, cites, rig, rig_speed, inbox, autostart (616 passed). Not run: the full suite, which is the checker's, and every section not named here.

Older cases whose expectation changed, each with its reason:

- `repos family` (two cases), `privacy: jig repos family`, `--remove`, and the warning about a head outside the family: deleted, the command and the second family record are gone.
- `kinds`: a config with no kind, and an unknown kind, were refused. Deleted: there is no such key. Init now writes none of the family keys.
- `families`: the cases checking `type` against `kind`, `head` and `members`, and the clean poly and meso configs: deleted with the types. The 0.22.0 case uses the keys refused today.
- `families`, one reader: it now also allows `visibility_step`, and no longer names two functions that are gone.
- `export`: the private repo's name passed inside a shared family and is now refused (the spec's third reading). A repo sharing the family name with a public no longer passes. A public's config is `visibility: public` alone. The guard case uses `kind`, `type` and `members`.
- `move`, sideways: it ran between two repos of different registry families and expected tokens. A move is only ever inside a family, and a family has one meaning now, so it expects names.
- `family items`: the end message named the pararepo by token, as the two shared no registry name. They share a head, so it expects the name.
- Members missing from this machine (nothing lists members, so jig can't name them):
  - `ideas labels`, "named as not read" for a pararepo dropped from the repos file: deleted.
  - `touches --peers`: two cases no longer expect `not read: pc`, and the one asking for `pc/D-0001` is deleted.
  - `move`, a touch on a page of a member whose checkout is gone: adding such a touch is now refused, as a path with no page. The case now checks that a roadmap commit leaving existing touches alone passes with the member off the machine.
  - `moves` and `moves B`, a move line to X refused as outside the family: X is now registered first. A repo not on this machine gets a warning, since it may be a member.
  - `family`, pb out of the repos file: unchanged. It is still named, through the product it owns.
  - `family`, meta unreachable: `jig rig` says so in the Family line in place of the "Not read" line.

## Review
Round 1, review-work main...96141db9: 1 blocking (rules, skills and docs still naming the removed keys or the family's type), fixed by a sweep; taken: 3 should-fix, 2 optional; deferred: 2.
Round 2, review-change 96141db9..09cc4ee8: 0 blocking; taken: 0; deferred: 1 should-fix, 3 optional.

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
- [x] docs/commands.md — updated: init, repos and the coordinator row   (7 files)
- [x] docs/data.md — updated: the schema row and the refusal   (2 files)
- [x] docs/hooks.md — updated: the refusals, the token advice and the public clone   (2 files)
- [x] docs/jobs.md — no change because it says nothing of a repo's kind or family keys   (2 files)
- [x] docs/metarepos.md — updated: Setup   (2 files)
- [x] docs/records.md — no change because it describes records and moves, which work as it says   (4 files)
- [x] docs/workflows.md — updated: how a coordinator settles, Exports and the rig line   (4 files)
- [x] D-?member-schema-is-heads vs .jig/product/decisions § D-0001, D-0002, D-0003, D-0004 (docs/data.md): agrees

## Shared files changed
- `jig.py`, `tests/smoke.sh`: the change and its cases.
- The seven rulesets, `rules-roadmap.md`, the init, repos, coordinator, hubnode, rig and adopt skills, `session-start.sh`, the docs pages, `README.md`: each stated the old keys, the family's type or `jig repos family`.
- `CHANGELOG.md`: two lines, the keys with their hand steps, and the export refusing the private repo's name.
- `0005-table-names-and-schema.md`: deleted, replaced by the new record.

## Test by hand
In a family on this machine, after the update commit and then the config commit in each repo, the head first: `jig repos` prints one `family` line with the right head and members, and `jig status` opens with it.

## Left
Nothing on this job. The deferred rows are the retro's.
