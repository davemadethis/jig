# windows-support

Source: jig hubnode session / 2026-11-23 / the owner (staged as feedback-jig-2026-11-23-windows-python.md): "`python3` isn't a working command … every `python3 .jig/jig.py …` exits 49 with "Python was not found"" (its §1; §2 and §3 are another group's)
Source: another repo hubnode session f8d8afcf / 2026-11-23 / the owner (staged as feedback-another repo-2026-11-23-windows-plugin-hooks-bash.md): "jig's plugin hooks need bash and `python3`, which Windows doesn't have"
Source: jig hubnode session / 2026-11-23 / the owner (staged as feedback-jig-2026-11-23-windows-python.md): "`jig update` (the dry run) dies with `UnicodeEncodeError: 'charmap' codec can't encode character '→'` at its first `print` (`cmd_update`, the `→`). It works with `PYTHONIOENCODING=utf-8`."
Source: jig hubnode session, the owner, 2026-11-23 (staged as feedback-jig-2026-11-23-windows-python.md, §3): "every run prints `jig.py:2933: SyntaxWarning: "\[" is an invalid escape sequence`"
Source: the owner, 2026-11-24, in the jig hubnode session: "merge the three specs into one job; and add the jig queue fix to the merged job's spec"
Kept separate from bug-deferred-scope: an open job already builds it; shares plugin/templates/jig/jig.py, plugin/templates/jig/RULES.md, tests/smoke.sh
Kept separate from ideas-log: an open job already builds it; shares plugin/templates/jig/jig.py, plugin/templates/jig/RULES.md, tests/smoke.sh
Kept separate from moving-in-command: an open job already builds it; shares plugin/templates/jig/jig.py, plugin/templates/jig/RULES.md, tests/smoke.sh
Kept separate from roadmap-labels: an open job already builds it; shares plugin/templates/jig/jig.py, plugin/templates/jig/RULES.md, tests/smoke.sh

Merged from bug-windows-launch, bug-console-encoding and bug-invalid-escape (each investigated
at 36787df; their whys and givens are in those files at af3df88), plus the owner's queue fix.
Line numbers below are rechecked at af3df88.

## Intent
jig runs on Windows, with python.org's Python and Git for Windows, as it does on macOS and Linux:
it starts Python and a repo's `.sh` scripts with commands that run there, reads and writes UTF-8
whatever the platform default, and `jig queue` holds the machine's slots with locks Windows has;
and `jig survey --levels` no longer prints compile warnings about the repo's own Python.

## Where, at af3df88
- **Launch** (from bug-windows-launch, rechecked): `HOOK` is `jig.py:892`, and `jig.py:902` runs
  `feed python3 "$copy" hook {name} "$@"`. `run_repo_script` is `jig.py:993`, and its exec-bit test
  is at 997. The other four `os.access(…, os.X_OK)` sites are 3428 (printed), 7291, 7361 and 13609.
  Printed `python3 {DIR}/jig.py` commands: 1266, 1860, 2851–2858, 2903, 3427–3432. The template
  AGENTS.md line is at 12668. `cmd_update`'s apply reinstalls the hooks at 13603.
  `session-start.sh:17` and `inbox.sh:20` are unchanged.
- **Encoding** (from bug-console-encoding, rechecked): jig.py names `encoding="utf-8"` nowhere.
  There are 186 `read_text(`, 61 `write_text(`, 2 `.open("a` and 8 `text=True` calls. Non-ASCII
  in prints: `→` 62, `⇢` 17, `←` 2, `✓` 2. Smoke's flows line is at `smoke.sh:2143`.
- **Escape** (from bug-invalid-escape): 52d5b21 (merge bug-docstring-escape) made `link_spans`'
  docstring raw, and `.jig/scripts/check.sh` now compiles `jig.py` and `scripts/roles_svg.py`
  under `-W error`. `py -3 -W error` compiles the plugin's jig.py clean at af3df88 `[seen]`.
  `import_edges` (`jig.py:4379`) still parses each `.py` with no warning filter. In a throwaway
  repo with `src/a.py` = `X = "\["`, `py -3 plugin/templates/jig/jig.py survey --levels` exits 0
  and prints `<unknown>:1: SyntaxWarning: "\[" is an invalid escape sequence …` on stderr
  `[seen, af3df88]`. The levels assertion is now at `smoke.sh:3950`.
- **Queue** (new, read at af3df88; `[seen]` on this machine, Windows 11, py 3.14.10):
  - `try_lock` (`jig.py:1790`) imports `fcntl` and calls `flock`. Windows has no `fcntl`, so every
    `jig queue` exits 1 with `ModuleNotFoundError` (seen by bug-console-encoding).
  - Past that, a run still dies on Windows:
    - `cmd_queue` installs `signal.SIGHUP` (`jig.py:1951`) after `Popen`. Windows has no SIGHUP
      (`hasattr` False), so jig would raise while the command runs, leaving it unwatched. The
      raise is `[seen]`; what follows is `[assumed]` from reading.
    - `cmd_queue` unlinks its wait file before closing it (`jig.py:1935`). Windows refuses to
      unlink an open file: `WinError 32` `[seen]`.
    - `over_load` calls `os.getloadavg` (`jig.py:1841`), which Windows lacks (`hasattr` False).
      It's reached only when the repo sets `queue.max_load`; this repo sets `width` only.
  - `held` reads the holder's stamp from the locked file itself (`jig.py:1818`). Windows'
    byte-range locks are mandatory, so a read of a locked range fails `[assumed]`. `jig queue`
    would then list a holder as `{}`, losing its command and place.
  - RULES.md's complete check is `jig queue --full -- ./.jig/scripts/check.sh --full`, and
    `Popen` can't start a `.sh` on Windows. That's the same `WinError 193` that bug-windows-launch
    saw for `setup.sh` `[seen]`.

## Done when
From bug-windows-launch:
- [ ] Smoke, a new section that runs on every OS. PATH starts with a dir where `python3` is a stub
  that prints "Python was not found" and exits 49, `python` is a stub that does the same, and
  `py` runs the real interpreter, dropping a leading `-3`. In a throwaway repo:
  - a commit that breaks a rule is refused with jig's own message, and a clean one goes through;
  - `plugin/scripts/session-start.sh` in a job's worktree prints the subnode line naming
    `py -3 .jig/jig.py`;
  - `plugin/scripts/inbox.sh`, with a message in `.jig/inbox/`, prints `` `py -3 .jig/jig.py inbox` ``;
  - one jig command that prints a jig command line (the gate's hint, say) names `py -3`.
- [ ] Smoke: with a failing stub for all three names first on PATH, `git commit` is refused with
  a line naming `python3`, `python` and `py -3`. In a jig repo, `session-start.sh` prints its
  no-Python line and exits 0.
- [ ] Smoke: the hook text tries `python3` first, and every existing section passes unchanged.
- [ ] By hand on this Windows machine, with the output in the handoff. In a throwaway repo after
  `py -3 .jig/jig.py init`, `git commit` is checked by jig (a rule refusal shows jig's message)
  and doesn't print "Python was not found". This is report 1's symptom, gone.
- [ ] By hand on this Windows machine: in a repo with `.jig/scripts/setup.sh`, `git worktree add`
  run from Git Bash, and `py -3 .jig/jig.py open <job>` run from PowerShell, both show
  `setup.sh`'s output instead of `WinError 193`.
- [ ] By hand on this Windows machine: a new Claude Code session in a job's worktree of a repo
  with jig's hooks installed opens with the jig subnode line, naming a command that runs here.
  The UserPromptSubmit hook, with a message in the trunk's `.jig/inbox/`, prints the unread line
  with a command that runs here. This is report 2's symptom with Git for Windows installed, gone.
- [ ] `jig update`'s apply on a repo with the old hooks writes hooks that contain the lookup.
- [ ] `claude plugin validate ./plugin` passes, and the smoke sections touched pass.

From bug-console-encoding:
- [ ] On Windows, `py -3` ≤3.14, `PYTHONIOENCODING` unset, stdout piped (`> out.txt`): in a clone
      of the jig repo, `jig update` exits 0 and its first line holds `→` (the reported
      symptom); `jig rig`, `jig status` and `jig flows` exit 0.
- [ ] On Windows, the same way: `jig roadmap --write` with an Up next item `Ágil sync` exits 0,
      and ROADMAP.md decodes as UTF-8 with its separator as `—` (E2 80 94).
- [ ] Smoke `workflow`: `PYTHONIOENCODING=cp1252 $J flows` exits 0 and prints the
      `Job: spec (spec) ⇢ work …` line as UTF-8. This proves the stdio reconfigure fires, on
      any OS.
- [ ] `check.sh` fails, naming the line, when jig.py gains a `Path(x).read_text()` with no
      encoding, and passes on the fixed file.
- [ ] `bash tests/smoke.sh` and `claude plugin validate ./plugin` pass. (bug-windows-launch's last
      item is the same check, narrower.)

From bug-invalid-escape:
- [ ] Smoke, `structure` section: a `.py` file in the fixture's `src/` holds `"\["`. `$J survey --levels` writes no `SyntaxWarning` to stderr, and the existing levels assertion (`smoke.sh:3950`) still passes, so that file's import edges are still found.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh structure` pass.
- Dropped, already built by 52d5b21 (merge bug-docstring-escape): "`python3 -W error -m
  py_compile plugin/templates/jig/jig.py` exits 0 with empty stderr" (check.sh compiles it under
  `-W error`); "the check fires … `check.sh` exits 2 with `check: jig.py does not compile`";
  "`.jig/scripts/check.sh` compiles `scripts/roles_svg.py` under `-W error` too."

From the owner, 2026-11-24:
- [ ] By hand on this Windows machine (`py -3`, no `PYTHONIOENCODING`), with the output in the
  handoff, in a throwaway jig repo with `queue.slots: 1`:
  - `jig queue -- py -3 -c "print('ok')"` prints `ok` and exits 0;
    `jig queue -- py -3 -c "import sys; sys.exit(3)"` exits 3; `jig queue` alone prints its
    slots, running and waiting lines and exits 0;
  - while one `jig queue -- py -3 -c "import time; time.sleep(20)"` runs, a second
    `jig queue -- …` from another shell prints `waiting for a slot: 1 running, 1 waiting` and
    starts once the first ends. Meanwhile `jig queue` from a third shell lists the first's
    command and folder under `running`. Afterwards no `wait-*.lock` is left in
    `.git/jig/queue/`;
  - after `taskkill /F` on the jig that holds the slot, the next `jig queue -- …` starts without
    waiting;
  - `jig queue -- ./.jig/scripts/check.sh` runs the script and exits with its code, not
    `WinError 193`;
  - with `queue.max_load` set, `jig queue -- …` runs, and `jig queue` says the load isn't read on
    this OS.
- [ ] macOS and Linux: smoke's `queue` section (`sec_queue`, `smoke.sh:9959`) passes unchanged,
  and so does every section that runs through `$J queue`.

## Out of scope
- Report 2's no-Git-Bash state: Claude Code's "Git Bash wasn't found" warning, and `bash` not
  found in PowerShell. The whys moved. That state is a Windows machine without Git for Windows,
  and report 2's had no git on PATH at all. jig's git hooks (`#!/bin/sh`) and scripts (bash)
  can't run there either, so Claude Code's own advice, "Install Git for Windows", is the fix.
  `hooks.json` stays `bash`. Left on purpose, so the owner sees it.
- Skill command lines running *as written* where `python3` doesn't work (report 1's third Done
  when). They keep `python3 .jig/jig.py`, the working command on most machines. RULES.md's line
  and the session's opening line name the one that runs here.
- Making this repo's own tests and check run on Windows. `tests/smoke.sh` and
  `.jig/scripts/check.sh` belong to the repo, not the product. Until they're portable, run them
  here with a `python3` on PATH that runs Python 3.10+ (a shim outside the repo) and with
  `claude` on PATH. Installing jig's hooks in this checkout turns the plugin's Stop hook on, and
  it runs that `check.sh` on every stop. Here it would block (exit 2) until both resolve.
- Installing jig's git hooks in the jig checkout and report 2's. That's the owner's
  `jig install-hooks` once this lands. Why they're missing is `[assumed]` unknown: a fresh clone
  never has them, by design.
- PATH that stays stale until a new session after installing Git or Python. That's Windows
  behavior. A README note goes in with the release notes, which is where README changes
  (AGENTS.md).
- Unchanged by this job: `plugin/hooks/hooks.json`, `plugin/scripts/check.sh`,
  `plugin/scripts/format.sh`, and the skills (from bug-windows-launch's Touches).
- CRLF: on Windows, `write_text` writes `\r\n` (seen in ROADMAP.md above). No symptom: git's
  `core.autocrlf=true` here normalizes it on commit (git's LF/CRLF warning, seen). Its own report
  if it bites.
- The plugin's `scripts/session-start.sh` runs inline Python under the same default and prints a
  job name. That output is ASCII unless a job's name isn't, and its stderr goes to `/dev/null`.
  Left as it is; same fix if reported.
- Files a repo keeps in another encoding are read as UTF-8 with `errors="replace"`, as
  bug-git-output-encoding decided.
- `.jig/jig.py`, the installed copy, keeps the warning until the next release and `/jig:update`. AGENTS.md: `.jig/` changes only by `/jig:update`.
- The template `plugin/templates/jig/scripts/check.sh`: it is a placeholder for any project's language and names no Python.
- Linting the adopting repo's Python for its own invalid escapes. That is its check's job, not jig's.
- The queue's overflow route to GitHub (`overflow_route`) beyond its printed `python3` line,
  which the printed-commands helper covers: it runs `git` and `gh`, which work on Windows as they
  are.
- Dropped from the inputs' Out of scope, now in scope by the owner's merge: each input's line
  calling the other reports' sections "their own groups", and bug-console-encoding's "`jig queue`
  on Windows … Its own bug."

## Touches
- `plugin/templates/jig/jig.py`:
  - launch: `HOOK`, a helper that names jig's Python for printed commands, and a helper that
    starts a repo's shell script (the five exec-bit sites);
  - encoding: `main` (stdio), and every `read_text`, `write_text`, `open` and `text=True` call;
    `git()`'s comment;
  - escape: `import_edges` (a warning filter around `ast.parse`);
  - queue: `try_lock`, `held`/`stamp`, `over_load`, `cmd_queue` (signals, the wait file's
    removal, starting a shell script through the launch helper), and the status line's note on
    load.
- `plugin/scripts/session-start.sh`, `plugin/scripts/inbox.sh`, and a shared lookup they source,
  if one is clearer than a few repeated lines.
- `plugin/templates/jig/RULES.md`: one line naming jig's Python.
- `.jig/scripts/check.sh`, or a script under `scripts/` it runs: the encoding check.
- `tests/smoke.sh`: the stub-PATH section, `workflow`, `sec_structure`.

## Alternatives considered
From bug-windows-launch:
- Report 2's correction: rewrite the four hooks as Python and call them from `hooks.json` by
  program and arguments, without `bash`. Rejected. The program form has to name one interpreter
  for every OS, and none works everywhere: `python3` is the stub here (`[seen]`) and `py` is
  Windows-only (`[assumed]`). It also fixes only the no-Git-for-Windows state, where jig can't
  run anyway (`[seen]`: `HOOK` is `#!/bin/sh`, and the repo scripts are bash). This reason is
  `[seen]`.
- `"shell": "powershell"` copies of each hook for Windows. Rejected: two scripts per hook that
  drift apart, for the same state jig can't run in. This reason is `[assumed]`.
- Use `sys.executable` for the commands jig prints. Rejected: it prints a full machine path with
  spaces, and it isn't the rule the hooks use, so the two would disagree. This reason is
  `[assumed]`.
- A launcher script in every repo (`.jig/jig`), so that skills run as written. Rejected: it adds
  a file to every repo and changes over 300 command lines in skills and smoke, for what one
  RULES.md line and the session line already reach. This reason is `[assumed]`.
- Fix only the git hooks (report 1's scope). Rejected: `session-start.sh` fails silently in Git
  Bash too, and once Python runs, `git worktree add` crashes on `setup.sh`. This reason is
  `[seen]`.
- Turn off the Windows App execution alias, or install a `python3` shim, per machine. Rejected:
  python.org installs no `python3.exe`, so turning the alias off leaves `python3` missing, and a
  shim fixes one machine, not jig. This reason is `[seen]` for the missing exe and `[assumed]`
  for "missing".

From bug-console-encoding:
- Reconfigure stdio only, the report's correction — rejected because files still go out in
  cp1252: ROADMAP.md gets byte 0x97, and an `Ágil` item crashes the write — reason is [seen]
- Re-run jig under `-X utf8` when the locale encoding isn't UTF-8 (one place, no per-site edits)
  — rejected because each run then pays interpreter start and the jig.py compile twice, ~0.36 s
  on a ~0.72 s command, on every command and hook on Windows — reason is [seen: timings above]
- Set `PYTHONUTF8=1` in the hook template, or tell Windows users to set it — rejected because it
  covers hooks only, or depends on each machine. The skills' command lines and agents' shells
  carry no such variable, and the reported crash ran without one — reason is [seen]
- `errors="replace"` on a cp1252 stdout — rejected because `→` prints as `?`, and files are left
  as they are — reason is [seen]
- Wait for Python 3.15's UTF-8 default — rejected because jig sets no minimum and 3.14 is current
  here — reason is [seen] for 3.14 here, [assumed] for PEP 686's version

From bug-invalid-escape (its docstring and check alternatives were settled by 52d5b21 and are dropped):
- Pass `filename=f` to `ast.parse` in `import_edges` so the warning at least names the file: rejected because jig would still lint a repo's code during a docs survey, which isn't its job. This reason is [assumed]: the owner may want it reported. If so, that is a survey finding, not a stderr warning.

For the queue:
- Fix only the `fcntl` import — rejected because the run then dies at `signal.SIGHUP` and at the
  wait file's unlink on Windows — reason is [seen] (`hasattr` False; `WinError 32`)
- A lock that isn't the OS's (a pid file checked for a live process) — rejected because a killed
  run then leaves a file to clean up, and `try_lock`'s promise is that the OS frees it — reason
  is [seen] (`try_lock`'s docstring)
- A third-party lock package (`portalocker`, `filelock`) — rejected because `jig.py` is stdlib
  only (AGENTS.md), and `msvcrt.locking` covers it — reason is [seen]

## Decisions
- One spec, not two. With Git for Windows in, Claude Code runs the plugin hooks in Git Bash
  (`[seen]`), so `hooks.json` needs no change. What's left in the plugin hooks is the same
  `python3` lookup as the git hooks, fixed by the same rule. The `.sh` launch is in because
  fixing the interpreter is what exposes it, on the first `git worktree add`. (bug-windows-launch)
- Silence warnings only around the `ast.parse` call, with `warnings.catch_warnings()` and `simplefilter("ignore")`, importing `warnings` inside `import_edges` like `ast` is. It must not be global: a global filter would hide jig's own warnings. (bug-invalid-escape)
- bug-invalid-escape's "`-W error`, not `-W error::SyntaxWarning`, in check.sh" was built by
  52d5b21 and is dropped here.
- One job for all three groups and the queue: the owner, 2026-11-24, "merge the three specs into
  one job; and add the jig queue fix to the merged job's spec". It replaces the inputs' lines
  that kept each report section in its own group.
- Interpreted: "the jig queue fix" means every path `cmd_queue` takes runs on Windows (status,
  run, wait, `--full`), not only the `fcntl` import. With the import alone fixed, a run still
  dies at `signal.SIGHUP` and at the wait file's unlink.
- Interpreted: on Windows the lock is stdlib `msvcrt.locking`, non-blocking, with the same
  promise as `flock`: the OS frees it when its holder dies. `fcntl` stays on macOS and Linux.
  The stamp `held` reads has to stay readable while the lock is held, for example by locking a
  byte past it.
- Interpreted: `queue.max_load` on Windows, which has no load average, is not read, and
  `jig queue`'s status line says so. It is not refused: `.jig/config.json` is shared by every
  machine that works the repo.
- Interpreted: on Windows, a queued command whose first word is a `.sh` starts through the same
  bash helper that bug-windows-launch adds for repo scripts. RULES.md's own complete-check line,
  `jig queue --full -- ./.jig/scripts/check.sh --full`, is that case. jig still never chooses
  what runs, only how a `.sh` starts.
- Interpreted: SIGHUP is forwarded where the platform has it, and SIGTERM everywhere.
- Interpreted: "runs on Windows" is checked by hand on this machine, with the output in the
  handoff, because smoke doesn't run on Windows (Out of scope). "Still works on macOS and Linux"
  is `sec_queue` and the sections that run through `$J queue`, passing unchanged.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
