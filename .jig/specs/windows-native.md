# windows-native: jig works on native Windows, its text read and written as UTF-8

Source: jig hubnode session / 2026-11-30 / the owner (owner) (staged as windows-native.md)

Source: another repo PC session / 2026-11-26 (staged as feedback-another repo-2026-11-26-windows-encoding.md): on Windows 11 with Python 3.13, `jig handoff` wrote the note in the Windows code page, not UTF-8 (the dash in the fold-in lines), and the note was rewritten as UTF-8 by hand.
Source: The owner (owner), 2026-11-30, in jig's hubnode session, taking it as a fix of its own ("agreed on all, settled"), then: "Settled, finalize all specs."
Source: the PC's jig hubnode, 2026-11-30: a local job `windows-support` (branch at 78fa81c, from 276 commits behind origin/main, review-work strike 1 fixed, review-change not run), built from two Windows feedback reports (jig's own and another repo's), merged there into `.jig/specs/windows-support.md`. It made jig and the hooks find a working Python, started the repo's `.sh` scripts through Git for Windows' bash, named UTF-8 at every text read and write with a `utf8_check` in `check.sh`, removed survey's SyntaxWarning, and gave `jig queue` an `msvcrt` lock. Never run there: smoke, or `claude plugin validate`.
Source: The owner (owner), 2026-11-30, folding the PC's Windows problems in here: "could you build 1,2, and 4 into bug-utf8-text and let the PC start that one?" (1: `jig queue` crashes, no `fcntl`; 2: the hooks find no Python, only the Microsoft Store stub; 4: smoke has never run under Git for Windows' bash.)
Source: The owner (owner), 2026-11-30, relayed by jig's hubnode to this job's work session: a box for line endings in adopting repos. jig is Mac-native and has to work on Windows with the same repos as they are; the root `.gitattributes` fixes only jig's own clone, so any repo adopting jig on Windows still checks out CRLF, and the first native smoke run showed jig mis-comparing those files.

## Intent
jig works on native Windows: its hooks find a working Python, `jig queue` locks without `fcntl`, the repo's scripts run through Git for Windows' bash, smoke passes there, and every text read, write and `subprocess.run(..., text=True)` names UTF-8 with `\n` line endings, so a non-UTF-8 locale changes nothing.

## 1. Why
- Q: Why did the note hold a code-page dash? A: `write_text` without `encoding=` used cp1252.
- Q: Why that? A: jig never names an encoding, so every text file follows the locale.
- Q: Why was it never seen? A: On macOS and Linux the locale is UTF-8. Root: jig has no single helper for text IO, so the default leaks into every call site.

## 2. Givens
- [seen] The report: `.jig/jig.py` named no `encoding=`, and about 216 call sites used `open(`, `read_text(` or `write_text(` without it.
- [seen] `subprocess.run(..., text=True)` decodes git's output with the locale's default, and `errors="replace"` hides the damage.
- [assumed] On Windows without UTF-8 mode, Python's default text encoding is the ANSI code page. Python 3.15 is due to default to UTF-8; 3.13 doesn't.

## 3. One layer up
Every file jig reads or writes has the same shape: the board, the config, the records, the specs, the ledgers, the hooks, the caches. One pair of helpers serves them all.

## 4. Correction
Two helpers, `read_text(p)` and `write_text(p, s)`, that name UTF-8 and `\n`. Every call site uses them, and every `subprocess.run(text=True)` names `encoding="utf-8"`. `main` reconfigures stdout and stderr to UTF-8 with `errors="replace"`. This is the correction, not a workaround: re-exec with `-X utf8` would miss anything importing jig without `main`.

## Done when
**Builds from the `windows-support` branch.** That branch is a reference, not a base: the job starts from current main and takes what it can from the branch's code and its spec, `.jig/specs/windows-support.md` there. Every box of that spec is a box here, or is named in the handoff note with why it isn't.

**Python and scripts on Windows (problem 2):**
- [ ] On Windows, no Store stub runs jig: the hooks `install-hooks` writes run the Python that installed them (`python3` where that path no longer runs), what jig starts gets it as `JIG_PYTHON`, and every command jig prints for a person to run names `py -3`. The plugin's hooks, which run before jig does, find the first of `python3`, `python` and `py -3` that runs. Smoke shows each with stub commands on `PATH`.
- [ ] jig starts a repo's `.sh` scripts (`check.sh`, `setup.sh`, `derive.sh`, `release.sh`, `publish.sh`) through bash, finding Git for Windows' bash where `bash` isn't on `PATH`.

**The queue on Windows (problem 1):**
- [ ] `jig queue`'s lock uses `msvcrt.locking` where `fcntl` is missing, with the same behaviour: a lock frees when its holder dies, however it dies. The lock is one helper, which `queue-machine-wide` builds on instead of adding its own.

**Smoke on Windows (problem 4):**
- [ ] On the owner's PC, in native Windows under Git for Windows' bash, `check.sh` and the complete smoke suite pass. They run straight through `bash tests/smoke.sh`, not through the repo's own `.jig/jig.py queue`, which this job doesn't update. Each fix smoke needed for Windows is in this job. A section that can't pass on Windows is listed in the note with its reason, and left only on the owner's word. The run's output is the evidence.
- [ ] Survey prints no SyntaxWarning on Windows' Python.

**UTF-8 text (another repo's report):** in a throwaway repo, with `JIG_CONFIG` and `XDG_CONFIG_HOME` set on every jig command and a non-UTF-8 locale forced (`LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`, or a cp1252 locale):
- [ ] A job whose spec, board entries and fold-in hold an en dash and a curly quote: `jig handoff` writes a note whose bytes decode as UTF-8, the dash as `e2 80 93` (smoke).
- [ ] `jig gate`, `jig merge` and `jig next` read that note, the spec and the board without an error, and print the dash, not mojibake (smoke).
- [ ] A spec edit by jig leaves the file byte-identical outside the edited line (smoke).
- [ ] New files end their lines with `\n`; an edit keeps a file's own endings (smoke).
- [ ] A check in `check.sh` fails on any `open(`, `read_text(`, `write_text(` or `subprocess.run(..., text=True)` in `jig.py` without UTF-8 named, outside the two helpers. Jobs open when it merges meet it at the first check.sh after their next sync (the Stop hook runs it on every stop), which names their lines.
- [ ] `CHANGELOG.md` has a Fixed line (records-and-ledgers moved the changelog there).

**Line endings in adopting repos (owner, 2026-11-30):**
- [ ] jig reads every file it reads the same whether its lines end in CRLF or LF, writes new files LF, and an edit keeps a file's own endings. Smoke shows this in a throwaway repo whose jig files and templates are CRLF, as a Windows checkout with `core.autocrlf=true` leaves them, including the comparisons `jig update`, rules and roadmap make. That section runs on every OS, so the Mac's CI catches a regression too.

## Out of scope
- A repo's own scripts: another repo's `.venv/bin/python` path in its `check.sh` is another repo's.
- jig's own `.jig/` on Windows: it changes only by `/jig:update`, after the release that carries this job.
- `claude plugin validate` on Windows: it runs on the Mac's gate.

## Touches
- `plugin/templates/jig/jig.py`: every text read and write and every `subprocess.run(text=True)`, two new helpers, the lock helper, the Python and bash finders, the hooks it writes, survey
- `plugin/templates/jig/process/scripts/*.sh`, `plugin/templates/jig/process/rules/*.md` (where they name `python3`)
- `.jig/scripts/check.sh` (the encoding check)
- `tests/**` (smoke's fixes for Windows; the new cases)
- `docs/**` (install and commands on Windows), `README.md`, `marketing/FEATURES.md`

## Alternatives considered
- Turn on UTF-8 mode by re-executing with `-X utf8`: rejected, because it adds a re-exec to every command and misses anything that imports jig without its `main`. [seen: the report's weighing]

## Decisions
- The owner, 2026-11-30: this job is no longer after `jig-modules`. It builds now, on the PC, and opens on the Mac's trunk once records-and-ledgers has merged, so it starts from that main. `jig-modules` then splits code that already uses the helpers.
- The PC's own `windows-support` job is stopped and its branch kept as a reference; the PC's three local main commits live on that branch.
- Builds in the PC's WSL clone, whose Linux runs `jig queue` and the hooks today. Native Windows is where the smoke box is proven, from a Windows clone with the job's branch checked out.
- The owner, 2026-12-01, on the Python lookup's floor, since the Mac's own `python3` is 3.9.6 and jig runs on it: "Floor at 3.9". The hooks, `check.sh`, `python()` and the README say Python 3.9 or newer.
- The owner, 2026-12-01, on how jig adapts to Windows: "What I ideally want is an OS-independent tool … I develop primarily on Mac, so it's the priority. However I want to use my PC and Linux more, so it needs to be compatible. I just thought it's adaptation was not the right way, it was complicating and would be hard to maintain." So one portable path where it works everywhere, and an OS branch only where a platform truly differs, kept in one place.
- The owner, 2026-12-01, on the Python lookup: "Redirect it now". No lookup where jig already knows its interpreter: the hooks it writes run `sys.executable`, falling back to `python3`; what it starts gets `JIG_PYTHON`; `python()` is `python3`, or `py -3` on Windows. Only the plugin's `python.sh`, which runs before jig does, looks Python up, and only on Windows.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
