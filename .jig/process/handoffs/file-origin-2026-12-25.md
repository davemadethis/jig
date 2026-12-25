# Handoff: file-origin

Commit: 21df7ff5bfc62fa1385660d2032bf56f7c459de2
Date: 2026-12-25
Spec: .jig/project/specs/file-origin.md
Id: 01MA2X73FVAE7BY7D9WY6HWK9K
Deferred: .jig/process/deferred/file-origin.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`origins()` reads git once and gives each file the commit that added it, the job whose merge brought it to trunk and that job's handoff notes that name it. `jig survey` prints it for every document with no home, code file in no system and orphan datasheet, and carries it as `origin` on each `homeless` entry in `--json`; `jig update` prints it for each document with no home. Strays print what names them. The survey skill proposes a home for each stray from those lines.

## Done-when evidence
All five runs went through `jig queue` at 21df7ff5 and exited 0: `check.sh`; smoke `homes` (115 PASS), `update` (25), `systems` (49), `survey` (5).
- Survey prints commit, date, subject, job and note under a stray: `PASS origin: survey prints it under each stray, and a stray its job's note names stays unlinked`.
- `--json` origin, `{}` for a file no commit has: `PASS origin: --json gives each stray its commit, date, subject, job and the notes naming it; none for a file no commit has`.
- Straight to trunk, and before jig, show a commit and no job: the same case.
- `named by` and the `not_docs` glob: `PASS origin: a stray only code names prints what names it, its job, and the not_docs glob of its folder`. The line names `.jig/product/systems.json`, where the map lives, not the spec's `.jig/process/` path.
- The heading reads "No home and nothing links them.": the second case above.
- Code in no system and orphan datasheets: `PASS origin: a code file in no system and an orphan datasheet carry it on their own line`.
- Update's row: `PASS update: the no-home row lists each document with the commit that added it`. It prints survey's whole origin line, which holds the date and, where there is one, the job. The case covers files with a commit and no job.
- One `git log` pass a run, plus one `git rev-list` of trunk. `jig survey` on this repo, before and after, alternating on a busy machine: 33.09 s and 33.44 s, 30.94 s and 31.92 s, 29.64 s and 28.00 s (user time 8.40 and 8.59, 8.38 and 8.56, 8.36 and 8.45).
- The survey skill's no-home bullet holds the four rules and waits for the owner's answer on each stray. It doesn't name `findings`: `rules-docs.md` says "A stray and a metarepo page in no genre have no id". The hubnode accepted this, and the spec's last `Interpreted:` line covers its three older lines that still say `findings`.
- The symptom: the `homes` case has strays from three jobs, not the report's seven, each listed with its job and date.
- Test sections run: homes, update, systems, survey. Not run: the full suite, and every other section.

## Review
Round 1, review-work main...6cb176e8: 0 blocking, 3 should-fix, 1 optional; taken: 3 should-fix, 1 optional; deferred: 0.
Round 2, review-change 6cb176e8..21df7ff5: 0 blocking, 1 should-fix, 2 optional; taken: 0; deferred: 1 should-fix, 1 optional. The other optional, the spec's older `findings` lines, is answered by its `Interpreted:` line. The third deferred row is the worker's own find.

## Fold-in
- [x] docs/commands.md — updated   (2 files)
- [x] docs/data.md — no change because it says only that survey lists a missing schema check   (1 file)
- [x] docs/hooks.md — no change because no hook changed   (1 file)
- [x] docs/jobs.md — no change because nothing about jobs or merges changed   (1 file)
- [x] docs/metarepos.md — no change because it says survey lists what breaks the metarepo shape, which is unchanged   (1 file)
- [x] docs/records.md — no change because it says survey lists code in no system and documents off their homes, which it still does   (2 files)
- [x] docs/workflows.md — no change because no role or flow changed   (1 file)

## Shared files changed
- `plugin/templates/jig/jig.py`: `name_forms` split out of `naming`, `origins` and `origin_line` beside it, `cmd_survey` and `home_findings`.
- `plugin/skills/survey/SKILL.md`, `docs/commands.md`, `CHANGELOG.md`: what survey and update now say.
- `tests/smoke.sh`: one block in `homes`, one case in `update`, one assertion in `systems`.

## Test by hand
Run `python3 plugin/templates/jig/jig.py survey` here and read the two "No home" lists: each file has an `added … by …` line.

## Left
Nothing of the spec. The three deferred rows each carry their fix.
