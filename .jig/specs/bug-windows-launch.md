# Bug: jig starts Python, and the repo's scripts, by fixed Unix names

Source: jig hubnode session / 2026-11-23 / the owner (staged as feedback-jig-2026-11-23-windows-python.md): "`python3` isn't a working command … every `python3 .jig/jig.py …` exits 49 with "Python was not found"" (its §1; §2 and §3 are another group's)
Source: another repo hubnode session f8d8afcf / 2026-11-23 / the owner (staged as feedback-another repo-2026-11-23-windows-plugin-hooks-bash.md): "jig's plugin hooks need bash and `python3`, which Windows doesn't have"

Both reproduce at 36787df. The reports were filed at jig 8990c123c8c1 and f0005adc5fe4 (older).
The files they name haven't changed in the parts quoted.

## Intent
jig starts Python, and a repo's `.sh` scripts, with a command that runs on the machine it is
on. One rule names jig's Python: the first of `python3`, `python`, `py -3` that runs Python 3.10
or newer, checked by running it, because Windows' Store stub is on PATH and fails. The git hooks,
the plugin's hook scripts and the commands jig prints all use that rule. On Windows, jig starts a
`.sh` through Git for Windows' bash. On macOS and Linux `python3` comes first, so nothing changes
there.

## 1. Why
- Why does jig fail on Windows? It runs `python3`, and with python.org's Python that is the Store
  stub: "Python was not found", exit 49.
- Why `python3`? jig names its interpreter by one Unix name: the git hook template, two plugin
  hook scripts, the commands jig.py prints, every skill. python.org gives `python` and `py`.
- Why wasn't it caught? The plugin hook fails silently (stderr to /dev/null, exit 0), and neither
  reporting checkout had jig's git hooks, the loud failure. Root: jig picks a launcher by name.

## 2. Givens
- `[seen]` Here (Windows 11, Git for Windows, python.org 3.14.10), `python3` resolves to
  `WindowsApps\python3.exe` in Git Bash (`type -a`) and in PowerShell (`Get-Command`). Run, it
  prints "Python was not found; …" and exits 49. `py -3 --version` prints `Python 3.14.10`.
- `[seen]` Here `python` is the real 3.14.10, because `Python314\` comes before `WindowsApps\` on
  PATH. Report 1 saw `python` resolve only to the stub. Which name works varies by machine, so no
  single one does.
- `[seen]` python.org's install folder holds `python.exe` and `pythonw.exe`, and its Launcher
  folder holds `py.exe`. There's no `python3.exe`.
- `[seen]` Report 1 reproduced in a throwaway repo. `py -3 .jig/jig.py init` installs six hooks;
  pre-commit runs `feed python3 "$copy" hook pre-commit`. The next `git commit` prints "Python was
  not found" and exits 1. The hooks fail closed: every commit is refused, not just unchecked.
- `[seen]` Report 2's third why, reproduced. `bash plugin/scripts/session-start.sh` under Git
  Bash, with `CLAUDE_PROJECT_DIR` at this worktree, prints nothing and exits 0. With a `python3` on
  PATH that runs `py -3`, it prints "jig: this session is a subnode, outside the main checkout. …".
  This session started without that line.
- `[seen]` `plugin/scripts/inbox.sh:20` prints `` `python3 .jig/jig.py inbox` `` for the session
  to run. `check.sh` and `format.sh` don't call Python. `hooks.json` runs all four as
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.sh"`.
- `[seen]` Report 2's first `[assumed]` given, converted: with Git for Windows installed, Claude
  Code runs the plugin hooks in Git Bash. This session's Stop hook (`bash ".../check.sh"`) ran
  clean in 187 ms (`stop_hook_summary`, no `hookErrors`). Run the PowerShell way here, the same
  command exits 127, because PowerShell's `bash` is `WindowsApps\bash.exe` (WSL), which can't
  open a `C:\` path. Report 2's own transcript shows PowerShell's "The term 'bash' is not
  recognized" on every hook until 19:09 UTC, and clean Stop hooks from 19:44, after Git for
  Windows went in.
- `[seen]` Report 2's second `[assumed]` given, converted: in Git Bash `python3` is the Store
  stub (`type -a python3` → `WindowsApps`; exit 49).
- `[seen]` Neither the jig checkout nor report 2's has jig's git hooks: `.git/jig/` holds only
  `worktrees/` (no `enabled` marker), and `.git/hooks` holds only samples. There the plugin's
  Stop, format and inbox hooks exit at their opt-in check, and no commit is checked.
- `[seen]` One layer up, reproduced. With a working `python3` on PATH, `git worktree add` in the
  throwaway repo (which has `.jig/scripts/setup.sh`) fails in jig's post-checkout hook with
  `OSError: [WinError 193] %1 is not a valid Win32 application`. `run_repo_script`
  (`jig.py:987`) runs the script itself when `os.access(script, os.X_OK)`. That is True for any
  file on Windows, and Windows can't start a `.sh`. Four more sites use the same test: 3371
  (printed), 7045, 7115, 12398.
- `[seen]` From Git Bash, `bash` started by Python's `subprocess` is Git's (`BASH=/usr/bin/bash`,
  `MINGW64`). From PowerShell, `shutil.which("bash")` is `WindowsApps\bash.EXE`, which is WSL's.
  `git --exec-path` is `C:/Program Files/Git/ucrt64/libexec/git-core`, and both
  `Git\bin\bash.exe` and `Git\usr\bin\bash.exe` exist.
- `[seen]` README: "You need git, Python 3.10 or newer, and Claude Code." `jig update`'s apply
  reinstalls the hooks (`cmd_update` → `cmd_install_hooks`, `jig.py:12392`).
- `[seen]` 21 skills name `python3` ("`jig` below is `python3 .jig/jig.py`"), and their command
  lines are POSIX shell (`VAR=… cmd`, `(cd … && …)`). RULES.md doesn't name an interpreter.
- `[seen]` This repo's own `tests/smoke.sh` names `python3` 311 times. Its
  `.jig/scripts/check.sh` runs `python3` twice and `claude plugin validate` once, and
  `command -v claude` is empty in this Git Bash.
- `[assumed]` `py` isn't on macOS or Linux. Unconverted, and the fix doesn't depend on it: the
  lookup tries all three names. It is one of two reasons a hook can't name one fixed interpreter.
- `[assumed]` A Windows machine that runs jig has git from Git for Windows, which brings bash.
  Unconverted, and a risk: a git without bash (a GUI client's bundled copy) would leave Claude
  Code's hooks in PowerShell. Report 2's machine had no git on PATH at all before the install.

## 3. One layer up
- What starts jig's Python: the git hook template (`HOOK`), `session-start.sh`, `inbox.sh`'s
  printed line, jig.py's printed commands (around lines 1256, 1837, 2830–2837, 2882,
  3370–3375), skills, the AGENTS.md template. All of them name `python3`.
- What starts a shell script: `hooks.json` (`bash`, which works once Git for Windows is in,
  `[seen]` above), and jig.py's five `os.access(…, os.X_OK)` sites, which fail on Windows
  (`[seen]` above).
- A pattern that already fits: jig.py already runs `bash <script>` when the exec bit is
  missing, from bug-hook-modes. On Windows it takes that path every time, with Git's bash.

## 4. Correction
Correction. The root is choosing a launcher by its name, and the fix chooses it by whether it
runs. A per-machine shim, or a line telling Windows users what to install, would leave every new
Windows machine broken the same way.

- **Jig's Python**: the first of `python3`, `python`, `py -3` for which
  `-c 'import sys; sys.exit(sys.version_info < (3, 10))'` exits 0.
- **Git hooks** (`HOOK`): do that lookup in sh, then run trunk's copy with it. If none is found,
  print one line naming the three it tried and exit 1. That's the same refusal as today, but it
  says why.
- **Plugin hook scripts**: `session-start.sh` uses the lookup. When jig's Python isn't
  `python3`, its line adds the command that runs here (for example "jig runs here as
  `py -3 .jig/jig.py`"). In a jig repo with no Python found, it prints one line saying so instead
  of nothing. `inbox.sh` prints its command with the looked-up name. `hooks.json`, `check.sh` and
  `format.sh` don't change.
- **jig.py's printed commands**: one helper names jig's Python by the same rule. It runs only
  when something is printed, and on macOS and Linux it prints `python3` as today.
- **RULES.md**: one line saying `jig` is `python3 .jig/jig.py`, or, where `python3` isn't a
  working Python 3.10+, the first of `python`, `py -3` that is. Skills keep `python3` and rely
  on that line.
- **Repo scripts on Windows** (`os.name == "nt"`): every `.sh` goes through bash, and the bash is
  Git for Windows' (the one beside `git --exec-path`), falling back to `bash` on PATH. The five
  sites share one helper, so a jig command typed in PowerShell, where `bash` is WSL's, still runs
  `setup.sh`. macOS and Linux keep today's exec-bit rule.

## Done when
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
- Report 1's §2 (cp1252 output) and §3 (`SyntaxWarning`): not this group.
- PATH that stays stale until a new session after installing Git or Python. That's Windows
  behavior. A README note goes in with the release notes, which is where README changes
  (AGENTS.md).

## Touches
- `plugin/templates/jig/jig.py`: `HOOK`, a helper that names jig's Python for printed commands,
  and a helper that starts a repo `.sh` (the five `os.access` sites).
- `plugin/scripts/session-start.sh`, `plugin/scripts/inbox.sh`, and a shared lookup they source,
  if one is clearer than a few repeated lines.
- `plugin/templates/jig/RULES.md`: one line.
- `tests/smoke.sh`: the stub-PATH section.
- Not touched: `plugin/hooks/hooks.json`, `plugin/scripts/check.sh`, `plugin/scripts/format.sh`,
  `plugin/skills/`.

## Alternatives considered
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

## Decisions
- One spec, not two. With Git for Windows in, Claude Code runs the plugin hooks in Git Bash
  (`[seen]`), so `hooks.json` needs no change. What's left in the plugin hooks is the same
  `python3` lookup as the git hooks, fixed by the same rule. The `.sh` launch is in because
  fixing the interpreter is what exposes it, on the first `git worktree add`.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
