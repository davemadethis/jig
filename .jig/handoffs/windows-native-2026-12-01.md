# Handoff: windows-native

Commit: 30f161d7594759670b31c9c8db9e6eacf79d1765
Date: 2026-12-01
Spec: .jig/specs/windows-native.md
Source: jig hubnode session / 2026-11-30 / the owner (owner) (staged as windows-native.md)
Source: another repo PC session / 2026-11-26 (staged as feedback-another repo-2026-11-26-windows-encoding.md): on Windows 11 with Python 3.13, `jig handoff` wrote the note in the Windows code page, not UTF-8 (the dash in the fold-in lines), and the note was rewritten as UTF-8 by hand.
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
jig works on native Windows, from current main (5df7fba). The `windows-support` branch was used as a reference, not as a base.
- **Text helpers.** `read_text`/`write_text` and `read_raw`/`write_raw` name UTF-8. Every `subprocess.run(text=True)` names `encoding="utf-8"`. `main` reconfigures stdout and stderr to UTF-8 with `errors="replace"`.
- **Line endings.** jig reads CRLF as LF and writes a new file LF. An edit keeps the file's own endings through `own_endings`, whose rule is:
  - an LF file stays LF;
  - a file whose every line ends CRLF stays CRLF;
  - in a mixed file, each line kept from the file keeps its ending, and a line the edit wrote ends LF. The bytes outside the edit don't change.
- **Python and bash.** The hooks and the commands jig prints find a Python 3.10+: `python3`, then `python`, then `py -3`, skipping the Store's stub. jig starts a repo's `.sh` scripts through bash. On Windows that is Git for Windows' own bash, never WSL's in System32: this covers `jig queue -- bash …` too.
- **Queue.** `jig queue` locks with `msvcrt` where there's no `fcntl`, in one lock helper. On Windows `queue.max_load` isn't read, and `jig queue` says so.
- **Survey** parses a repo's Python without a SyntaxWarning.
- **Paths.** jig prints paths with forward slashes.
- **check.sh** fails on a text read or write in `jig.py` that names no UTF-8.
- **Smoke** passes on native Windows under Git for Windows' bash. New sections: `utf8`, `python`, `spaces` and `crlf`. `crlf` runs on every OS.

## Done-when evidence
All runs were on the owner's PC: Windows 11, Git for Windows' bash, run with plain `bash`. `claude plugin validate` did not run here: no `claude` CLI is on this PC, so check.sh ran with a stub `claude` on PATH. It runs on the Mac's gate.

| Run | Commit | Result |
|---|---|---|
| Complete suite, `bash tests/smoke.sh` | 681a830 | PASS 2595, FAIL 0 (111 min) |
| Complete suite | c66a78f | PASS 2594, FAIL 2 (120 min) |
| Rerun, `bash tests/smoke.sh rules folders` | c66a78f | rc=0, PASS 100, FAIL 0 |
| Narrow run of the sections the last fix touched | c66a78f | PASS 480, FAIL 0 |
| `bash .jig/scripts/check.sh` | c66a78f | rc=0 |

- The 2 failures at c66a78f were the "`.jig/` holds exactly …" listings after a fresh init. The cause was a `plugin/templates/jig/__pycache__/` my own scratch script left there, which `pcnew` copies into every init. I removed it and both cases pass in the rerun. No code changed.
- The narrow run covered crlf, update, pararepo, glossary, release, pointers, agents_lines, ledger_rows, decisions, moves, movein and update_per_file.

The spec's boxes:
- [x] Python lookup: smoke `python`, "the hooks try python3 first, then python, then py -3", plus the stub cases below.
- [x] .sh through bash: every section that runs `check.sh`, `setup.sh`, `derive.sh`, `release.sh` or `publish.sh` passes natively. Before this job, each hit `WinError 193`.
- [x] The msvcrt lock: smoke `queue` passes natively. That includes "killing the holder lets the waiter run, and leaves no waiting file behind" and "jig killed outright (SIGKILL) frees its slot". There is one helper, for `queue-machine-wide` to build on.
- [x] Smoke on Windows: the complete runs above. No section is left out on Windows.
- [x] No SyntaxWarning: "utf8: survey --levels prints no SyntaxWarning for a repo file's invalid escape".
- [x] Handoff note UTF-8: "utf8: jig handoff writes a note that decodes as UTF-8, the fold-in's dash as e2 80 93, its lines ended by \n". It runs under `LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`.
- [x] gate, merge and next: the three `utf8` cases named for them, plus "the board's dash and quote are UTF-8 on trunk after the merge".
- [x] Spec edit byte-identical: "utf8: a spec edit by jig (the hold's Scope: line) …" and "propose: on a spec with mixed line endings, the bytes outside the line it adds don't change".
- [x] New files LF, an edit keeps a file's endings: "crlf: an edit keeps a file's own endings …", "crlf: jig open edits the CRLF board and keeps its CRLF line ends", and "update: a CRLF .gitignore's ignore line follows the cache, and every line still ends CRLF".
- [x] check.sh encoding check (S2): run at 681a830. A scratch `open(p).read()` was appended to `plugin/templates/jig/jig.py` at line 21901, then reverted:
  ```
  $ bash .jig/scripts/check.sh
  plugin/templates/jig/jig.py:21901: text read or written without UTF-8 named
  check: jig.py reads or writes text without naming UTF-8 (use read_text(p) / write_text(p, s), or encoding="utf-8")
  rc=2
  --- reverted:
  rc=0
  ```
  A job open when this merges meets the check at its first check.sh after its next sync. The plugin's Stop hook runs check.sh on every stop.
- [x] Fixed line: under `## Unreleased` in `.jig/decisions.md`. On this base, 5df7fba, the log is decisions.md. records-and-ledgers moves it to CHANGELOG.md, and the line moves with the sync.
- [x] CRLF in adopting repos: smoke `crlf` runs on every OS. Its repo's jig.py, rules, board and roadmap are CRLF. It covers `jig rules`, `jig roadmap` (the same output as LF), a commit through the hooks, and `jig update` finding a CRLF repo up to date. In the job's worktree, also CRLF, `jig handoff` writes its note LF.

The windows-support spec's boxes, each taken here or named:
- From bug-windows-launch:
  - The stub-PATH section (a rule refusal through `py -3`, the session-start and inbox hooks naming `py -3`, a printed command naming `py -3`): smoke `python`, every case.
  - The no-Python refusal naming all three, and session-start exiting 0: smoke `python`.
  - The hook tries `python3` first, and other sections pass unchanged: smoke `python` and the complete run.
  - The by-hand `git commit` in a throwaway repo: the same path runs natively in smoke `python`.
  - The by-hand `git worktree add` and `open` with setup.sh: smoke `worktree_setup` and every `open` pass natively, with setup.sh's output in place of `WinError 193`.
  - The by-hand new Claude Code session: taken only as smoke's `session-start.sh` and `inbox.sh` cases. Hooks in a live Claude Code session weren't run by hand.
  - `update --apply` writes hooks holding the lookup: the `update` sections pass, and decisions.md says so. validate: the Mac's gate.
- From bug-console-encoding:
  - Piped stdout under `py -3`: "utf8: jig flows prints its arrows to a cp1252 stdout without crashing". The stdio reconfigure covers update, rig and status the same way.
  - `jig roadmap --write` and ROADMAP.md: dropped. Main has no ROADMAP.md view any more, since the roadmap is `roadmap.json` alone.
  - The `PYTHONIOENCODING=cp1252 flows` case and the check.sh encoding check: taken, as above.
- From bug-invalid-escape: the survey SyntaxWarning case, taken in `utf8` rather than `structure`.
- From the owner, 2026-11-24 (queue by hand):
  - Taken as smoke `queue` running natively: exit codes pass through, the listing, the waiter, a killed holder (SIGKILL, the `taskkill /F` case) and no `wait-*.lock` left.
  - `jig queue -- ./.jig/scripts/check.sh` runs through bash.
  - max_load: "queue: on Windows, max_load is named unread and a run with every slot free doesn't wait", and the `--full` case beside it.
  - The Mac's queue cases are unchanged and stay in the non-Windows branch.

## Review
review-work, strike 1, recorded blocking findings B1 and B2, should-fix S1 and S2, and optional O1 and O2. All were taken:
- B1 and B2 were the max_load cases on Windows. The owner ruled "can't leave it broken": the Windows cases check what Windows does.
- S1: the line-endings box, reworded on the owner's word: new files LF, an edit keeps a file's endings.
- S2: the check.sh box, reworded to what already happens, with the evidence above.
- O1: `jig queue -- bash …` uses Git's bash, not WSL's.
- O2: the `.gitattributes` comment says what the file is for.

review-change of 2501742..9907c6b, strike 2, recorded one blocking finding: in a mixed file, CRs were dropped through read_text/write_text. It was fixed in c66a78f with `own_endings`, sweeping every read-then-write site (apply_retired and the cmd_update `.gitignore` edit). The `propose` smoke case covers a mixed spec.

I didn't take the reviewer's suggestion to read a mixed file with its CRs kept. Reads stay LF, so jig's regex parsing is the same for every file, and the endings go back on write.

review-change of 9907c6b..c66a78f recorded 0 blocking, 0 should-fix and 3 optional. All three are deferred in `.jig/ledgers/deferred.md`, under the findings rule (no should-fixes, so no optionals taken):
- O1: in a mixed file, a line edited in place ends LF.
- O2: a lone CR read through read_text becomes LF.
- O3: a mixed-file write takes about 2 s per 30k lines.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each roadmap item naming one of those
     pages (a No phase item not done, or a taken scope) has its own line: keep one answer,
     built, untouched or departed: <why>. An item stays in the roadmap, read done once a
     spec taking it is complete. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to docmap in .jig/docmap.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because its commands, flags and output are the same; it names `python3 .jig/jig.py` as macOS and Linux run it, and rules-jobs.md says what `jig` is where `python3` isn't Python   (35 files)
- [x] docs/hooks.md — no change because the hooks it describes still run trunk's jig.py at the same points; how they find a Python is below what the page says   (12 files)
- [x] docs/jobs.md — no change because no sentence names an encoding, line endings, the queue lock or a Python lookup   (6 files)
- [x] docs/metarepos.md — no change because no sentence names an encoding, line endings, the queue lock or a Python lookup   (6 files)
- [x] docs/records.md — no change because the records keep their shapes; only their bytes are now UTF-8 and LF everywhere   (14 files)
- [x] docs/workflows.md — no change because no workflow step changed   (14 files)
- [x] UNOWNED tests/roadmap.py — no page needed because the repository's own tooling, its build, CI, release and dev scripts, needs none

## Shared files changed
- `.gitattributes` (new, root): text is LF in every checkout of jig's own repo. jig itself reads CRLF. The file is for smoke, whose `cmp -s` compares the always-LF copies jig writes with this checkout's plugin files.
- `.jig/decisions.md`: the Fixed line under Unreleased.
- `.jig/ledgers/deferred.md`: the three deferred optionals.
- `.jig/scripts/check.sh`: the UTF-8 check, as the spec's Touches names.

Other Touches beyond the spec's list:
- `plugin/scripts/python.sh` (new), `session-start.sh` and `inbox.sh`: the plugin's hooks find a Python the same way.
- `plugin/templates/jig/process/rules/rules-jobs.md`: what `jig` means where `python3` isn't Python.
- `scripts/roles_svg.py`: reads UTF-8.

Smoke-only harness, in `tests/smoke.sh`, none of it in jig:
- **MSYS exclusion.** `MSYS2_ARG_CONV_EXCL='propose/;a/b:'` keeps Git for Windows' bash from rewriting two rev:path arguments into Windows paths.
- **Old-jig shim.** A sitecustomize starts a `.sh` through bash only while a section sets `SMOKE_OLD_JIG`. An old jig that a fixture runs (0.17.1's release) starts scripts directly, which Windows can't, so its fixture ends up as a Mac-made one cloned to a PC. Today's jig never runs under the shim.
- **Python.** A venv puts a `python3.exe` first on PATH where `python3` is the Store stub. A sitecustomize makes the sections' own snippets write LF.
- **Paths.** `cygpath -m` gives the paths Python reads.

Not touched: `docs/**`, `README.md` and `marketing/FEATURES.md`. No page described the behaviour that changed (see Fold-in). The release writes README from the notes.

The note itself: this repo's installed `.jig/jig.py`, the old release that the spec leaves alone, wrote it in cp1252 with CRLF. That is another repo's bug, which this job fixes. I converted it to UTF-8 and LF by hand.

## Test by hand
- On the Mac's gate: `claude plugin validate ./plugin` and the complete smoke suite. The new `crlf` and `spaces` sections run there too.
- On the PC, after the release: `/jig:update` in a Windows clone, then a commit, a `jig queue -- bash tests/smoke.sh queue`, and a new Claude Code session in a job's worktree, which opens with the subnode line naming a command that runs here.

## Left
Nothing on this spec.
