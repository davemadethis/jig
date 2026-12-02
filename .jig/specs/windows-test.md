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

## Notes from the Mac
- 2026-12-02: skip step 7. Steps 3 and 4 failed on a space in the folder path, which is a fault in the test script. Its fix is on main now (2613 passed, 0 failed, from a folder with a space on the Mac). Bring main up to origin/main with `git merge --ff-only origin/main`, then run `py -3 plugin/templates/jig/jig.py sync` in this job's worktree. If sync doesn't run there, say so and use `git merge main`. Push windows-test, then run steps 3 and 4 again as new rows, and step 2 once `claude` is installed. If step 3 fails, still run step 4 once.
- 2026-12-02: the file name bug has a fix to test, on branch `portable-record-names` at `2547147`: a job's new record is `new-<slug>.md`, and the test script's own Windows mistakes are fixed. It isn't merged. Run `git fetch origin`, then `git worktree add --detach .git/jig/worktrees/fix-test 2547147`, and from that folder rerun the 22 sections that failed in step 4: `py -3 plugin/templates/jig/jig.py queue -- bash tests/smoke.sh move touches moves ideas decisions metarepo cheaper_rounds python supersede touches_terms staging ideas_meta close r6_ints merge_after_sync repos report_fixes homes family_report glossary_form check_levels folders`. Write one new row on windows-test, `step 4 (fix 2547147)`, and push it. Give each failing case's name, and the first error line of each. Change nothing in fix-test.
- 2026-12-02: the fix is on main (merged at `f58d8c2`; the Mac's full suite: 2615 passed, 0 failed), with three lines more for the last 3 cases. Bring main up to origin/main with `git merge --ff-only origin/main`, then in the windows-test worktree run `git merge main`, and there run `py -3 plugin/templates/jig/jig.py queue -- bash tests/smoke.sh repos move`. Write one new row, `steps 3 and 4 (fix merged)`, and push it. Give each failing case's name, if any. Then the test is done: remove the fix-test worktree with `git worktree remove .git/jig/worktrees/fix-test`.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
