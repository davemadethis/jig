# Handoff: windows-native

Commit: fddd3ba1e05d38d83aa9c00cbdefd2ed90c8f99e
Date: 2026-12-01
Spec: .jig/specs/windows-native.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
jig works on native Windows, now synced onto main and built as one portable path, with an OS branch only where a platform truly differs, kept in one place. On a Mac, jig runs as main's does.
- **Text.** `read_text`/`write_text` and `read_raw`/`write_raw` name UTF-8, as does every `subprocess.run(text=True)`. `main` reconfigures stdout and stderr to UTF-8, with `errors="replace"`. These apply across main's new code too, and check.sh fails on a text read or write in `jig.py` that names no UTF-8.
- **Line endings.** jig reads CRLF as LF and writes a new file LF. An edit keeps the file's own endings (`own_endings`). Printed paths use forward slashes.
- **Python, on the owner's rulings "Floor at 3.9" and "Redirect it now".** There is no lookup where jig already knows its interpreter:
  - The hooks jig writes run the Python that installed them (`sys.executable`), falling back to `python3` where that path no longer runs. `jig update` reads a hook whose Python is gone as stale.
  - What jig starts gets `JIG_PYTHON`, and check.sh and smoke's runner use it.
  - `python()`, the command jig prints, is `python3`, or `py -3` on Windows.
  - `plugin/scripts/python.sh` keeps the one shell lookup, for the plugin's session-start and inbox hooks, which run before jig does. It runs only on Windows.
  - The floor is Python 3.9.
- **Scripts.** jig starts a repo's `.sh` scripts through bash: on Windows, Git for Windows' own (`bash()`, `script_cmd`).
- **Queue.** The lock is main's (`lock_file`, `try_lock`, `remove_file`, msvcrt on Windows). The sync dropped the branch's own helper. Into main's `run_command` it ported, on Windows only: `.sh` and `bash` through Git's bash, and a killed sh's high-byte exit code read as a signal.
- **git show.** `revs_only` adds `--` on Windows, so a one-letter job's `C:path` isn't read as drive C.
- **Survey** parses a repo's Python without a SyntaxWarning.
- **Smoke.** New sections `utf8`, `python` and `crlf`; `crlf` runs on every OS. Smoke tests for Windows once (`win`). Its Windows harness (venv, sitecustomize, `PYTHONUTF8`, the MSYS exclusion) is set only there.

## Done-when evidence
Mac runs are on this Mac's own `/usr/bin/python3` 3.9.6, at the heads named. The native-Windows runs were on the owner's PC at b9ace19, before the syncs (see Left).

| Run | Head | Result |
|---|---|---|
| `jig queue -- .jig/scripts/check.sh` | 8b2e775 | check-rc=0 |
| `jig queue -- bash tests/smoke.sh python` | 8b2e775 | 11 python cases pass, FAIL 0 |
| `jig queue -- bash tests/smoke.sh close python` | 898eb82 (sync) | PASS 57, FAIL 0 |
| `jig queue -- bash tests/smoke.sh python queue utf8 crlf release report_fixes roadmap update update_per_file init_old_board folders rules worktree_setup` | 75c6a11 | PASS 578, FAIL 1: the folders guard on `board_follows`, main's own (it fails on main's jig.py too), taken into fix-stale-smoke |
| `jig queue -- bash tests/smoke.sh python queue utf8 crlf release init_old_board sweep designer repos update roadmap check_levels report_fixes` | a934428 | PASS 561, FAIL 0 |
| Complete suite, natively, `bash tests/smoke.sh` | b9ace19 (PC) | PASS 2594, FAIL 2: a stray `__pycache__`, rerun clean |

The spec's boxes:
- [x] Python on Windows: smoke `python` checks each of these.
  - "the hooks run the Python that installed them, by its path, with no lookup".
  - "with python3 and python stubs on PATH, a commit breaking a rule is refused by jig through that Python".
  - "where the installing Python's path no longer runs, the hook runs python3".
  - "jig update finds a hook whose Python is gone stale, so --apply rewrites it to its own".
  - "what jig starts gets the Python running jig as JIG_PYTHON, check.sh included".
  - "the commands jig prints name python3 off Windows, py -3 on it".
  - The plugin's session-start and inbox hooks naming `py -3`, and saying so when no Python is found, through a `uname` stub.
  - On the Mac: "the session-start hook runs python3 with no lookup and names no command".
- [x] `.sh` through bash: `bash()`/`script_cmd` serve `run_repo_script`, release, update and `jig queue` on Windows. On the PC at b9ace19, every section that runs a repo script passed natively, where before this job each hit `WinError 193`.
- [x] The queue lock: one helper, main's. queue-machine-wide built it with msvcrt, so this job adds none. Smoke `queue` passes on the Mac. On Windows: Left.
- [ ] Smoke on Windows: the complete suite passed natively at b9ace19, before the two syncs. At the final head it is owed to the PC: Left.
- [x] No SyntaxWarning: "utf8: survey --levels prints no SyntaxWarning for a repo file's invalid escape".
- [x] Handoff note UTF-8: "utf8: jig handoff writes a note that decodes as UTF-8, the fold-in's dash as e2 80 93, its lines ended by \n", under `LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`.
- [x] gate, merge and next read it: the `utf8` cases named for each, and "the board's dash and quote are UTF-8 on trunk after the merge".
- [x] Spec edit byte-identical: "utf8: a spec edit by jig (the hold's Scope: line) leaves the file byte-identical outside the edited line".
- [x] New files LF, an edit keeps a file's endings: the `crlf` section's cases, and update's CRLF `.gitignore` case.
- [x] check.sh's UTF-8 check: it ran clean at every head above. At 5a6c41e it was shown failing on an appended `open(p).read()`.
- [x] Fixed line: under `## Unreleased` in `.jig/decisions.md`, in its one `### Fixed` group. This repo's installed `.jig/` keeps the log there.
- [x] CRLF in adopting repos: smoke `crlf`, on every OS. Its repo's jig.py, rules, board and roadmap are CRLF, and rules, roadmap, a hook-checked commit and `jig update` read them as LF.

## Review
Every round, oldest first:
- **review-work (PC), strike 1:** B1 and B2 were two queue cases on Windows, for a setting main has since retired. S1 and S2 reworded the line-endings and check.sh boxes. O1 runs `jig queue -- bash …` through Git's bash; O2 is the `.gitattributes` comment. All taken.
- **review-change 5613470..911cee2 (PC), strike 2:** one blocking finding, CRs dropped in a mixed file. Fixed in b9ace19 with `own_endings`.
- **review-change 911cee2..b9ace19 (PC):** 0 blocking, 0 should-fix, 3 optional, all deferred in `.jig/ledgers/deferred.md`.
- **review-work 17e01c3 (Mac, after the sync):** 2 blocking, 4 should-fix and 4 optional.
  - B1: the `spaces` section and its harness are dropped.
  - B2: the Windows run is owed (Left).
  - S1: session-start names jig only when it isn't `python3`.
  - S2: the lookup runs only on Windows.
  - S3: `PYTHONUTF8` and the sitecustomize are Windows-only.
  - S4: the spaced-path harness is reverted.
  - O1 and O2: `revs_only` and `run_command` are gated on Windows.
  - O3: one lookup per side.
  - O4: this note.
- **review-change a934428:** 0 blocking, 3 should-fix, 4 optional.
  - S1: one `### Fixed` group.
  - S2: the lookup's copies. The owner's ruling "Redirect it now" superseded this: no lookup where jig knows its interpreter.
  - S3: the text says what runs on Windows.
  - O1 one `win` test, O2 the stale comment and O4 the Windows-only sitecustomize are taken.
  - O3 (bake the interpreter) was taken by the ruling, with a `python3` fallback for a `.git` WSL and Git Bash share.
- **review-change 75c6a11 (at 898eb82):** 0 blocking, 1 should-fix, 1 optional. S1: a hook whose Python is gone reads as stale (`live_python`). O1: smoke reads a hook's `py=` through shlex. Both taken.
- **review-change 8b2e775:** 0 blocking, 0 should-fix, 1 optional, deferred in `.jig/ledgers/deferred.md`. In a `.git` WSL and Git Bash share, each side reads the other's Python as stale. The spec builds in separate clones.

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
- [x] docs/commands.md — no change because its commands, flags and output are the same: it names `python3 .jig/jig.py` as jig is on Mac and Linux, and rules-jobs.md says what it is on Windows   (1 file)
- [x] docs/hooks.md — no change because the hooks still run trunk's jig.py at the same points; which Python runs them is below what the page says   (4 files)
- [x] docs/jobs.md — no change because no sentence names an encoding, line endings, the queue lock or a Python   (2 files)
- [x] docs/metarepos.md — no change because no sentence names an encoding, line endings, the queue lock or a Python   (1 file)
- [x] docs/records.md — no change because the records keep their shapes; only their bytes are UTF-8 and LF everywhere   (1 file)
- [x] docs/workflows.md — no change because no workflow step changed   (2 files)

## Shared files changed
- `.gitattributes` (new, root): text is LF in every checkout of jig's own repo, for smoke's `cmp -s` of jig's LF copies against this checkout's plugin files. jig itself reads CRLF.
- `.jig/decisions.md`: the Fixed line under Unreleased.
- `.jig/ledgers/deferred.md`: four deferred optionals.
- `.jig/scripts/check.sh`: the UTF-8 check, and `JIG_PYTHON`.
- `plugin/scripts/python.sh` (new), `session-start.sh`, `inbox.sh`: the plugin's hooks run before jig does, so the one shell lookup lives here, Windows-only. These are in the job's shares.
- `plugin/templates/jig/process/rules/rules-jobs.md`: what `jig` is on Windows.
- `scripts/roles_svg.py`: reads UTF-8. In shares.
- `README.md`: Python 3.9 or newer.
- `tests/smoke.sh`: the new sections, and a Windows harness set only under `win`: a venv of `JIG_PYTHON`, the sitecustomize, `PYTHONUTF8`, `MSYS2_ARG_CONV_EXCL`, and `cygpath -m` paths. Smoke's spaced-path harness and `spaces` section are gone; `tests/jrel.sh` is main's.

## Test by hand
- On the Mac: a commit in any jig repo after `jig update --apply`. The hook's `py=` line names the Python that ran update, and the commit is judged as before.
- On the PC, at the final head: see Left. Then, after the release, `/jig:update` in a Windows clone, a commit, and a new Claude Code session in a job's worktree, whose subnode line names `py -3 .jig/jig.py`.

## Left
- Owed to the PC before the release: check.sh and the complete smoke at the final head under Git for Windows' bash (queue above all: main's msvcrt lock and the ported run_command)
- On the PC, run the smoke through `jig queue` (or with JIG_PYTHON set): straight `bash tests/smoke.sh` stops if python3 is the Store stub.
- Follow-up: jig's own Stop hook (plugin/scripts/check.sh) runs this repo's check.sh with no JIG_PYTHON, so on Windows it runs python3, possibly the stub; only jig's own repo is affected.
