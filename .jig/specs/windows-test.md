# windows-test: prove 0.19.0 works on native Windows

Source: The owner (owner), 2026-12-02, in jig's hubnode session: "Prepare the test job for windows and push it, I'll have it stage, spec, and walk through the steps with pushes you can see."

## Intent
jig 0.19.0 is tested on a real Windows PC, with each result pushed, so the owner knows what works there.

## How the two machines work
- The Mac's hubnode owns main, the board, reviews, the merge and the release.
- The PC runs the steps on branch `windows-test`, and pushes after every step. It never pushes main, a tag or any other branch, and never force-pushes.
- A step's result is one row in Results below, in a commit named `windows-test step <n>: pass` (or `fail`, `blocked`), pushed at once.
- When the Mac has something to say, it pushes it to main, in Notes from the Mac below. Before each step, the PC runs `git fetch origin` and reads `git show origin/main:.jig/specs/windows-test.md`. The PC never edits that section.
- This repo is public. Write counts and failing lines only. Leave out user names, folders above the repo, emails, session ids, and the names of other projects.
- Run in Git for Windows' bash, not WSL. Commands name the plugin's copy of jig: this repo's own `.jig/jig.py` is an older release, and its queue doesn't run on Windows.
- Nothing is fixed during the steps. A failure is written down and the next step runs, unless it can't. Code changes start only on the owner's word. Any fix keeps one path that works on every system, and changes nothing on a Mac that Windows doesn't need.

## Steps
Run them in order.

1. **Set up.** `git fetch origin`, then bring this clone's main up to `origin/main` with `git merge --ff-only origin/main`: the hooks read the board from it. If that is refused, change nothing, tell the owner what main holds, and stop. Then `git worktree add .git/jig/worktrees/windows-test windows-test` (git makes the branch from `origin/windows-test`), and work there. Record: Windows version, Git version, `py -3 --version`, what `python3 --version` does (a Python, the Store stub, or missing), and the commit tested.
2. **The quick check.** `py -3 plugin/templates/jig/jig.py queue -- bash .jig/scripts/check.sh`
3. **The sections Windows changes most.** `py -3 plugin/templates/jig/jig.py queue -- bash tests/smoke.sh utf8 python crlf queue release check_levels worktree_setup update update_per_file folders inbox`
4. **The whole suite, once.** `py -3 plugin/templates/jig/jig.py queue -- bash tests/smoke.sh`. The Mac's count on this code is 2610 passed, 0 failed. Write down any section that didn't run. If a section fails, rerun only that section once and say whether it fails again.
5. **The queue, by hand.** Start a command that waits 60 seconds through `jig queue`, then a second one in another window. The second waits, then runs. Kill the first one outright and check the second still gets its turn, and no waiting file is left.
6. **A real repo.** In a throwaway repo outside this one, with `JIG_CONFIG` and `XDG_CONFIG_HOME` set to a throwaway folder on every command, and running the plugin's copy of jig: `jig init`, commit, open a job, make an allowed commit, and see a commit outside the job's files refused. Then review record, handoff, gate, checked, mark and merge. Text with accents and a dash must come through unchanged.
7. **The update.** Skipped, on the owner's word, 2026-12-02: "skip step 7". Its first try was `blocked`: 0.17.1 can't commit on this PC, and updating an older repo natively on Windows stays untested.
8. **The installed plugin.** The owner installs v0.19.0 on the PC. A new Claude Code session in step 6's job worktree prints jig's start line, and the command it names runs.

## Done when
- [ ] Every step has a pushed result row.
- [ ] Each failure has its failing lines, whether it happens again, and a best guess at the cause, marked as a guess.
- [ ] The README, the release notes and the changelog say what the results show: the owner decides the wording.

## Out of scope
- Fixing what fails. Each fix is proposed to the owner first.
- WSL.

## Touches
- `.jig/specs/windows-test.md` (Results, Notes from the Mac)

## Alternatives considered
- Sending the results by pasting them between the two sessions: rejected by the owner: "walk through the steps with pushes you can see". [seen]

## Results
| Step | Commit tested | Result | Passed | Failed | Seconds | What failed, or what was seen |
|---|---|---|---|---|---|---|
| 1 | b054a65 | pass | - | - | - | Windows 11 Home 10.0.26200.9974; git 2.56.1.windows.1; `py -3 --version` Python 3.14.10; `python3 --version` is the Microsoft Store stub ("Python was not found", exit 49). Main came up to origin/main on the owner's word: `--ff-only` was refused because this clone's main held 3 old local spec commits, kept on origin/windows-support. |
| 2 | 4c5e30c | fail | - | 1 | 2 | rc=2: `check: plugin invalid (claude plugin validate ./plugin)`. check.sh stops at its first failure, so the compile and UTF-8 checks after it didn't run. Guess: no `claude` CLI on this PC's PATH (`command -v claude` finds none), so validate can't run; not a fault in the plugin. Also printed: two notes that `.jig/process/config.json`'s `queue.width` and `queue.overflow` are no longer read and `jig update --apply` removes them. |
| 3 | 6295385 | fail | 1 | 11 | 15 | All 11 sections: `FAIL  section <name> did not finish`, each after `python3.exe: can't open file '<first word of the repo's path>': [Errno 2] No such file or directory`. Only `isolation: the user's real jig config folder is unchanged by the run` passed. Guess: the repo's path has a space, and smoke's per-section token line, `tok="python3 $P/jig/jig.py queue --token --"` (tests/smoke.sh ~13647), is expanded unquoted, so the path splits at the space. Mac paths with a space would hit it too when run through `jig queue`. |
| 4 | 49a9295 | fail | 1 | 81 | 24 | Every section (81 of 81) didn't run: each is `FAIL  section <name> did not finish` after the same `can't open file '<first word of the repo's path>'` as step 3. Only the isolation case passed (Mac: 2610 passed, 0 failed). Rerun once (`rules` alone): fails again, the same way. Guess: the same unquoted token line as step 3. |
| 5 | a72493a | pass | - | - | 12 | Throwaway state folder. Run A (`sleep 60`) took the queue; run B, started 4 s later, waited (an `ask-…lock` and a `block-…` file present). A's `py.exe` and `python.exe` were killed with `Stop-Process -Force` at 12 s; B ran at once (12 s), exit 0. After: only `pool.lock`, `slot-0.lock`, `slot-1.lock`, no waiting file left. A first try where the kill missed also passed the other half: B waited the full 60 s, then ran. |
| 6 | 989d892 | pass | - | - | 64 | Throwaway repo (its folder name has a space), `JIG_CONFIG`/`XDG_CONFIG_HOME`/`XDG_STATE_HOME` throwaway. Set up as `/jig:init` does: `plugin/templates/jig` copied to `.jig/`, then `py -3 .jig/jig.py init` (rc 0, hooks installed). `open J1 --owns 'src/**'`, an allowed commit in its worktree, `reviewed`, `handoff`, `gate` (made the gate checkout), `checked` there, `mark J1 gated`, `merge J1`: all rc 0; J1 left the board and its worktree and branch were removed. A commit of `CLAUDE.md` from a job's worktree was refused: `jig: R3 CLAUDE.md is not job J2's: ask the hubnode to add it to shares`. (A first try with `docs/notes.md` went through, rightly: `docs/**` is in `common`.) `Café — naïve résumé – dash: “quoted”` came through unchanged in the file, the commit subject, and the spec line in the board and handoff note (UTF-8). Seen: with `core.autocrlf=true`, git checks the handoff note out with CRLF on main after the merge; git's doing, not jig's. Seen: the plugin's `jig.py init` run on a bare repo writes the board but not `.jig/jig.py`, so the hooks skip until the template is copied, as `/jig:init` does. |
| 7 | 018bdf7 | blocked | - | - | 14 | 0.17.1's templates (from `v0.17.1`) copied in and its `init` run with `py -3`: rc 0, the old layout written and hooks installed. The commit of that init failed: `Python was not found; run without arguments to install from the Microsoft Store…` (rc 1). 0.17.1's hooks start `python3`, which on this PC is the Store stub, so no commit can be made in a 0.17.1 repo here. With the init uncommitted, 0.19.0's `update --apply` refused both times: `refused: commit or stash tracked changes first; update moves files by name`, and named its plan as "this run .jig/jig.py alone", the move waiting for a second run. Hooks weren't skipped (`--no-verify`) to get past it. Guess: blocked by 0.17.1 itself on Windows, not by 0.19.0; a 0.17.1 repo made on a Mac and cloned here would be the case to try. |
| 8 | 90fefe5 | pass | - | - | - | Installed plugin.json says 0.19.0. A new Claude Code session in step 6's J2 worktree printed: ``jig: this session is the subnode for job J2. Run /jig:subnode before anything else, then the role your brief names. Here jig is `python .jig/jig.py`.`` Run there in Git Bash, the prefix alone starts jig and exits 2 (`the following arguments are required: cmd`), as it has no subcommand. From the test's own session, in the same worktree with step 6's throwaway folders set, `python .jig/jig.py status` and `python .jig/jig.py next` both gave rc 0. `python` here is Python 3.13.17; the Store stub wasn't used. `/jig:subnode` wasn't run. |
| 3 (again) | 2375975 | fail | 335 | 8 | 755 | With the Mac's fix merged, run from the folder with a space: every section ran, and no path was cut at a space. `jig sync` didn't run (`jig: not on a job branch`, rc 1), so main was merged with `git merge main`. Failing: `gate: prints check.sh --full through jig queue --full in the scratch checkout…`; `folders history: jig merge numbers a job's new record 0013…`; and six `python:` cases: `the hooks run the Python that installed them`, `where the installing Python's path no longer runs, the hook runs python3`, `jig update finds a hook whose Python is gone stale`, and on Windows `session-start hook… names py -3`, `inbox hook names py -3`, `with no Python found the session-start hook says so`. Guesses: the gate case expects `python3` in a command that says `py -3` on Windows; the folders case stops when a test helper writes a file named `?-thirteen.md` (`[Errno 22] Invalid argument`), a name Windows doesn't allow; the python cases have no known cause yet. Not rerun alone yet. An earlier run of the same sections at d5cd028, before the fix, in a throwaway copy whose path has no space: 305 passed, 38 failed, 694 s. |
| 4 (again) | be7f0dc | fail | 2476 | 135 | 5339 | Whole suite from the folder with a space: no section `did not finish`. Failing cases by section: move 29, touches 22, moves 17, ideas 14, decisions 8, metarepo 7, cheaper_rounds 7, python 6, supersede 5, touches_terms 4, staging 3, ideas_meta 2, close 2, and 1 each in r6_ints, merge_after_sync, repos, report_fixes, homes, family_report, glossary_form, check_levels, folders. 40 errors are `OSError: [Errno 22] Invalid argument`, the ones read naming a file like `.jig/product/decisions/?-retry-cap.md`. Guess: most of the decision, idea, touches and move failures come from this. jig's rules name a job's new record or idea `?-<slug>.md` (and a workaround's), and Windows doesn't allow `?` in a file name, so this is in jig and not only its tests (corrects the guess in step 3 (again), which put it on a test helper). Not caused by it, as far as seen: the 6 python cases and check_levels. The rest weren't looked into one by one. Rerun of the failing sections: pending, its own row. |
| 4 (failing sections, rerun once) | 6c1b487 | fail | 674 | 134 | 2591 | The 22 sections with a failure in step 4 (again), run together once: 134 of the 135 cases fail again, the same ones, and no new case fails. The one that passed: `form: a one-page edit in a tree of hundreds of pages is judged in seconds, not minutes` (guess: a time limit missed while the whole suite was loading the PC). Step 3 (again)'s 8 cases are among the 134. Every section finished. |
| 2 (again) | 7618892 | pass | - | 0 | 5 | rc=0, every check in check.sh passed. Claude Code 2.1.334 is installed. Its folder isn't on this session's PATH, so it was added to PATH for this run only. The two notes about `queue.width` and `queue.overflow` printed again. |

## Notes from the Mac
- 2026-12-02: skip step 7. Steps 3 and 4 failed on a space in the folder path, which is a fault in the test script. Its fix is on main now (2613 passed, 0 failed, from a folder with a space on the Mac). Bring main up to origin/main with `git merge --ff-only origin/main`, then run `py -3 plugin/templates/jig/jig.py sync` in this job's worktree. If sync doesn't run there, say so and use `git merge main`. Push windows-test, then run steps 3 and 4 again as new rows, and step 2 once `claude` is installed. If step 3 fails, still run step 4 once.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
