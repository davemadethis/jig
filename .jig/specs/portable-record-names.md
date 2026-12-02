# portable-record-names: a new record's file name that every system accepts

Source: the windows-test job's results, 2026-12-02 (steps 3, 4 and the rerun): 135 of 2611 cases
failed on Windows, 40 with `OSError: [Errno 22] Invalid argument`, the ones read naming a file
like `.jig/product/decisions/?-retry-cap.md`. The owner, 2026-12-02: "Yes, draft it".

## Intent
A job can write a new decision, idea or workaround on Windows as on a Mac or Linux, from one name
used everywhere, and the test suite's Windows-only mistakes are gone.

## Why
1. Why do the cases fail? jig names a job's new record `?-<slug>.md` until its merge numbers it.
2. Why does that fail? Windows allows no `?` in a file name. It can't write one, or check out a
   branch that holds one.
3. Why wasn't it seen? The Windows work ran on a Mac, and the path rules it made portable were
   separators and encodings, not names.

Givens:
- [seen] The file's name is the problem, not its text: `D-?<slug>`, `# ?. <title>` and
  `superseded by ?-<slug>` are text inside files, which Windows takes.
- [seen] The name is built or read in `jig.py` at `WORKAROUND_FILE`, `RECORD_FILE`, `IDEA_FILE`,
  `record_id`, `number_placeholders`, `cmd_staging`'s resolve, `moving_record`, R7's refusal and
  the changelog's staged render.
- [seen] No registered repo tracks a `?-` file on its current branch.
- [seen] The six `python:` cases all need a folder put on PATH by `$TU`. Under the queue each
  section is started by Python, and Git for Windows rewrites the run folder to `C:/…` on the way,
  so `$TU` is `C:/…` too, which PATH splits at its colon.
- [assumed] That rewrite is why they fail: read from the code, not run on Windows. The PC's rerun
  settles it.
- [seen] `check_levels` and `merge_after_sync` each expect a printed `python3 .jig/jig.py`, where jig
  prints `py -3` on Windows.
- [assumed] Most of the other failures are the name. The rest show after it.

## Done when
- [ ] A job's new record, idea and workaround is `new-<slug>.md`, in every place jig writes, reads,
  moves, stages or refuses one, on every system (smoke: decisions, ideas, supersede, staging,
  move, close).
- [ ] `jig merge` numbers a `new-<slug>.md` and rewrites each citation of its path and of its id, as
  it does today (smoke: decisions, folders).
- [ ] The text is unchanged: the id `D-?<slug>`, the heading `# ?. <title>`, and `?-<slug>` in a
  record's Status and Replaces (smoke: supersede).
- [ ] A finished record whose own slug starts with `new-` (`0012-new-cache.md`) is read as numbered,
  and a job's is `new-new-cache.md` (smoke).
- [ ] In a repo where a job wrote one of each, no tracked name holds a character Windows forbids
  (`< > : " | ? *` or a backslash) (smoke).
- [ ] The rulesets, templates, skills and docs say `new-<slug>.md`: `git grep -F '?-<slug>.md'` finds
  nothing in `plugin/` or `docs/`.
- [ ] `tests/smoke.sh` sets `TU` to the `/tmp/…` form on Windows whatever form it was given, and the
  two cases expect jig's own command. No case or code path changes on a Mac or Linux beyond that.
- [ ] The symptom: on Windows, the 22 failing sections rerun with no `OSError: [Errno 22]` naming a
  record (windows-test, a new row, pushed by the PC before the gate).
- [ ] From the PC's rerun of `4bfaefa` (131 of 134 pass; the owner, 2026-12-02: "Sure"): `jig move`
  prints its spec's path, and a staged update's refusal its register's, with forward slashes (by
  reading; the `move` section still passes), and the `repos` case for a board's old name compares
  the folders, as the alias case after it does (`repos` passes).

## Out of scope
- Reading the old `?-` name: no repo holds one, and 1.0.0 reads only its own layout.
- Any failure still left once the PC reruns: each is looked at then, from the PC's row.

## Touches
- plugin/templates/jig/jig.py (Records; Merge)
- plugin/templates/jig/process/rules/rules-decisions.md, rules-handoff.md, rules-jobs.md,
  rules-pararepo.md, rules-staging.md
- plugin/templates/jig/process/templates/decision.md, idea.md, workaround.md
- plugin/skills/hubnode/SKILL.md, investigator/SKILL.md, stage/SKILL.md, worker/SKILL.md
- docs/records.md
- tests/smoke.sh, tests/records.py (the helper that writes and looks up records)

## Alternatives considered
- `new-` in the text too (`superseded by new-<slug>`): rejected because Replaces is prose, where an
  ordinary word like "new-style" would read as a record. [seen] in `REPLACES_RECORD`.
- `0000-<slug>.md`: rejected because it reads as record number 0 to `\d{4}`. [seen] in `RECORD_FILE`.
- A different name on Windows only: rejected because a branch crosses systems, and one path serves
  all. [seen] the owner's rule for other systems.
- `TU` set by a Windows-only start of each section: rejected because `cygpath -u` in the line that
  already handles Windows takes either form. [seen]

## Decisions
- `new` stands for the missing number in a file's name; `?` stands for it in text.
- The slug stays as it is, so the numbered name is the same but for its prefix.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
