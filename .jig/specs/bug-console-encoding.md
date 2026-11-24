# bug-console-encoding

Source: jig hubnode session / 2026-11-23 / Dave Seeman (staged as feedback-jig-2026-11-23-windows-python.md): "`jig update` (the dry run) dies with `UnicodeEncodeError: 'charmap' codec can't encode character '→'` at its first `print` (`cmd_update`, the `→`). It works with `PYTHONIOENCODING=utf-8`."

## Intent
jig reads and writes text as UTF-8 on every platform. On Windows under Python 3.14 or older,
where the default is the ANSI code page (cp1252), no command crashes on a character that code
page lacks, and no file jig writes comes out in cp1252.

## Why
- Why the crash? `print` encodes stdout as cp1252 when stdout is a pipe (an agent's shell, a
  hook's captured output), and cp1252 has no `→`.
- Why cp1252? On Windows, Python ≤3.14 takes the default for stdio pipes, files and `text=True`
  subprocesses from the ANSI code page unless UTF-8 mode is on. jig names an encoding nowhere.
- Why did nothing catch it? Smoke runs where the default is UTF-8, so a call that omits
  `encoding=` behaves the same as one that names it there. They only differ on Windows.

## Givens
- `[seen]` Here: Windows 11, `py -3` 3.14.10, stdout piped: `sys.flags.utf8_mode` 0; stdout,
  stderr and `locale.getpreferredencoding(False)` all `cp1252`.
- `[seen]` The symptom, reproduced on trunk 36787df (the report ran 8990c123c8c1): in a clone of
  the jig repo, `py -3 .jig/jig.py update > out` exits 1, `UnicodeEncodeError … '→'` at
  `cmd_update`'s `print(f"jig update: … → …")`. With `PYTHONIOENCODING=utf-8` it exits 0.
- `[seen]` The report's `[assumed]` "any other command that prints these crashes", converted and
  narrowed. Only characters cp1252 lacks crash. Of jig.py's non-ASCII literals, `§` (87), `—`
  (60), `…` (46), `–` and `·` are in cp1252. `→` (61), `⇢` (17), `←` (2) and `✓` (2) are not.
  `jig flows` crashes on `⇢`. In a fresh repo, `status`, `rig`, `next`, `roles`, `rules` and an
  up-to-date `update` exit 0.
- `[seen]` Repo text jig echoes crashes too, on stderr as on stdout: `jig open 'x→y' …` dies
  printing, after it has written `jobs.json` and created the worktree. The command is half run
  and its report never prints.
- `[seen]` One layer up, files: 184 `read_text(`, 61 `write_text(` and 2 `.open("a")` calls name
  no encoding, so on Windows they read and write cp1252. `jig roadmap --write` with an Up next
  item `Café → tea` keeps the item's bytes (decoded and re-encoded cp1252), but writes jig's own
  `—` separator as byte 0x97: ROADMAP.md is no longer valid UTF-8. With an item `Ágil sync`
  (UTF-8 C3 81; cp1252 leaves 0x81 undefined) the read gives U+FFFD and the write dies,
  `UnicodeEncodeError … '�'`, exit 1.
- `[seen]` One layer up, git: `git()` and the other `text=True` calls (8) decode with the locale
  encoding, cp1252 here, while `git_raw`, `read_raw`, `blob` and `grep_hits` decode UTF-8. On
  Windows jig holds one file's text in two encodings, depending on which path read it.
- `[seen]` Under `py -3 -X utf8`, where every default is UTF-8 (the end state naming
  `encoding="utf-8"` everywhere gives): `update` and `flows` exit 0 printing `→` and `⇢`.
  `roadmap --write` exits 0 for both items, and ROADMAP.md decodes as UTF-8 with `—` as E2 80 94.
  `open 'x→y'` prints its message.
- `[seen]` `PYTHONIOENCODING=cp1252:replace` prints the `→` as `?`.
- `[seen]` Timings here: a jig command ~0.72 s, interpreter start ~0.09 s, compiling jig.py
  ~0.27 s. A script run as `__main__` is never cached, so every run compiles it.
- `[assumed]` In a real console window (not a pipe), Python writes through the console's UTF-16
  API and doesn't crash. Not tested: this shell is piped. The fix doesn't depend on it.
- `[assumed]` Python 3.15 makes UTF-8 mode the default (PEP 686), which would hide this. jig sets
  no minimum Python, and 3.14 is what python.org installed here.

## One layer up
Every sibling path has it: stderr (`die`, refusals), files (`read_text`, `write_text`, `open`),
git's text output. jig already has the pattern that solves this: `git_raw`, `read_raw`,
`write_raw` and `blob` decode and encode UTF-8 explicitly (`bytes.decode()` is UTF-8 on every
platform), from bug-git-output-encoding. The rest of the IO assumes the platform default is
UTF-8, which is true wherever smoke has run.

## Correction
Name the encoding at every site, and put stdio in UTF-8 at startup. This changes what produced
the symptom (jig relying on a platform default), not just the print that tripped.

## Design
- **Stdio.** First thing in `main()`, before argparse (which prints to stderr): reconfigure
  `sys.stdout` and `sys.stderr` to `encoding="utf-8", errors="replace"`, and `sys.stdin` to
  `encoding="utf-8"`. Hooks run through `main()` too.
- **Every IO site.** Every `read_text`, `write_text`, `open` and `subprocess.run(…, text=True)` in
  jig.py names `encoding="utf-8"`, keeping its `errors=`. `git()`'s comment says why UTF-8.
- **Kept that way.** check.sh's quick part runs a static check: an `ast` walk of jig.py that
  fails, naming the line, on a `read_text`, `write_text` or `open` call, or a call with
  `text=True`, that has no `encoding` keyword. Smoke never runs where the default differs, so
  the check has to be static.

## Done when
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
- [ ] `bash tests/smoke.sh` and `claude plugin validate ./plugin` pass.

## Out of scope
- §1 (`python3` isn't a command on Windows) and §3 (the `SyntaxWarning`) of the same report:
  their own groups.
- CRLF: on Windows, `write_text` writes `\r\n` (seen in ROADMAP.md above). No symptom: git's
  `core.autocrlf=true` here normalizes it on commit (git's LF/CRLF warning, seen). Its own report
  if it bites.
- `jig queue` on Windows: `try_lock` imports `fcntl`, which Windows lacks, so it exits 1 with
  `ModuleNotFoundError` (seen). Its own bug.
- The plugin's `scripts/session-start.sh` runs inline Python under the same default and prints a
  job name. That output is ASCII unless a job's name isn't, and its stderr goes to `/dev/null`.
  Left as it is; same fix if reported.
- Files a repo keeps in another encoding are read as UTF-8 with `errors="replace"`, as
  bug-git-output-encoding decided.

## Touches
- `plugin/templates/jig/jig.py` (`main`; every `read_text`, `write_text`, `open` and `text=True`
  call; `git()`'s comment)
- `.jig/scripts/check.sh`, or a script under `scripts/` it runs (the encoding check)
- `tests/smoke.sh` (`workflow`)

## Alternatives considered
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

## Decisions

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
