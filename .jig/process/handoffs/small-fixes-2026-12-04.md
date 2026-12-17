# Handoff: small-fixes

Commit: 3b27db6bc8c4eb40d0d571bbd95bec79f0c4c047
Date: 2026-12-04
Spec: .jig/project/specs/small-fixes.md
Id: 01MA26XHYZM5YQYP4YMPJ2N8F1
Scope: 1.0.0/jig-fixes-from-pc
Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-stop-check-loop.md)
Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-check-missing-tool.md)
Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-unquoted-paths.md)
Deferred: .jig/process/deferred/small-fixes.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
Three fixes from the PC's bug reports, and one bug found while building them.
- The Stop hook (`plugin/scripts/check.sh`) reads `stop_hook_active`. A failing check sends the agent back once. If the agent was already sent back and no file changed since the failure, the hook exits 0 with one JSON `systemMessage` that holds the end of each output stream. When it blocks, it exits 2, and stdout always starts with the line `jig: the check failed`. That way the host never takes it for a hook that couldn't run ("no such file" / "can't open").
- jig's own `.jig/process/scripts/check.sh` names a missing `claude` and shows the validator's output. It finds Python as `plugin/scripts/python.sh` does, or uses `JIG_PYTHON`, which may hold a space.
- One helper, `shell_word`, quotes every path, repo name and proposal branch in the commands jig prints.
- One helper, `proposal_branch`, makes a proposal's branch name from the folder's name, with what git refuses as `-`. A metarepo refuses a branch that two pararepos' folders make equally long. When one folder's name starts with the other's, the longest wins, as before.

## Done-when evidence
- Stop hook, smoke check_levels: first stop on failed files exits 2; the next, with `stop_hook_active` true, exits 0 and names it (PASS "a failing check sends the agent back once, then lets go, naming the failure").
- Changed files still failing: exit 2 (PASS "files changed and still failing send the agent back").
- A later turn on the same files: exit 2 once (PASS "a later turn on the same failed files is sent back once").
- Empty, closed and broken input count as false and return at once (PASS "empty, closed and broken input count as false, and don't wait").
- The original symptom: 10 calls, 1 block (PASS "ten stops on unchanged files, each after a block, block once").
- "no such file" and "can't open" alone: exit 2 with text on stdout, then exit 0 (two PASS lines).
- Nothing jig ships sets `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` (PASS "nothing jig ships sets the host's block limit").
- Quotes, backslashes, tabs, ESC and several lines: one valid JSON object on stdout, nothing else (PASS "letting go prints one JSON object, whatever the check's output holds").
- 60 lines on one stream and the cause on the other, both ways round: the cause is shown (PASS "letting go shows the cause on one stream, whatever the other prints after it").
- The field's words inside the last message don't count (PASS). Input held open (mkfifo): returns in about 2 s (PASS).
- The message as the owner sees it: not looked at (see Left).
- `docs/hooks.md` says when the agent is sent back and when it isn't; `CHANGELOG.md` has the Fixed lines.
- The repo's check.sh, run in a throwaway copy (stubs for `uname` and `python3` act as Windows):
  - no `claude` on PATH: exit 2, "check: claude isn't found on the PATH, so the plugin wasn't validated"
  - invalid plugin.json: exit 2, the validator's "Invalid JSON syntax: JSON Parse error: Expected '}'", then "check: claude plugin validate ./plugin failed"
  - Store stub as python3 and python, `py -3` real: exit 0
  - `JIG_PYTHON` at a path with a space: exit 0, that Python ran 4 times
  - (also) no Python that runs: exit 2, "check: no Python 3.9 or newer found"
- On the reporting machine: not run (see Left).
- Printed paths, smoke spaces: the worktree refusal's remove, the moved worktree's repair then remove, a merge's left worktree, a gate scratch: each pasted, and each works (four PASS "printed commands: …").
- A pararepo in folder `R&D; pa`: the `worktree add` from `jig propose` and `jig sync`, and the `branch -D` after `--withdraw`, pasted, work (PASS).
- `shell_word`: a path with a space, a single quote, a backslash each one shell word; `a/b.md` and `C:/Users/x` unchanged (PASS).
- Every listed message goes through the helper: read, and the reviewer's script over every f-string found none left.
- Proposals, smoke roadmap_edit: a pararepo in folder `my repo` makes `propose/my-repo-s`, its `jig sync` reports it, the metarepo's hook takes a commit on it and refuses another repo's section, and the printed delete after `--withdraw` removes it (four PASS). All six of those tests FAIL with jig.py from 7094eec.
- `proposal_branch` output passes `git check-ref-format --branch` for refused names, and is unchanged for names git takes (PASS).
- Shared names: `my repo`/`my-repo`, `a..b`/`a-b` (both orders) and two `firmware` folders are refused; a repo listed as `app` in another folder doesn't stop the one in folder `app` (four PASS).
- One code path on every OS: no new test of the system; `python.sh`'s own is reused.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` at 3b27db6: exit 0.
- Sections at 3b27db6: check_levels spaces roadmap_edit movein sync_buffer pararepo_commands merge_after_sync update worktree_setup moves move rig rig_batch: 545 PASS, 0 FAIL among them. The isolation line failed: ~/.config/jig/repos.json changed at 15:42 during the run, and it holds none of the tests' repo names. A rerun of roadmap_edit and spaces gave 52 PASS and isolation PASS, the file unchanged.

## Review
Round 1, review-work 65a50b2: 1 blocking (the let-go message dropped stderr past 40 lines of stdout), taken; 3 should-fix (two repos' names compared by folder length, the refusal of ordinary names unstated, unquoted proposal branches), taken after the owner's "Yes, refuse it"; 1 optional (paste every printed `git worktree` command), partly taken: taken: 3 should-fix, 1 optional; deferred: 2
Round 2, review-change 65a50b2..228d7b2: 0 blocking; 2 should-fix (the refusal's advice didn't work alone; the text claimed more than the code refuses), taken as wording on the owner's "Yes, fix wording"; 1 optional (advice for a repo not on this computer), taken: taken: 2 should-fix, 1 optional; deferred: 0
Round 3, review-change 228d7b2..9889ad1: 0 blocking; 0 should-fix; 2 optional: taken: 0 should-fix, 0 optional; deferred: 2

## Fold-in
- [x] docs/commands.md — no change because only the quoting of printed commands changed, and the page states none of them
- [x] docs/hooks.md — updated: the Stop hook's line says when a failing check sends the agent back and when the turn ends
- [x] docs/jobs.md — no change because the merge and gate messages it describes say the same, only quoted
- [x] docs/metarepos.md — no change because it says `propose/<repo>-<slug>` in general, still true; the refusal is in rules-roadmap.md
- [x] docs/records.md — no change because the move and log lines it describes keep their meaning, only quoted
- [x] docs/workflows.md — no change because the proposal and gate steps it states are the same

## Shared files changed
- `plugin/templates/jig/jig.py`: the two helpers and the messages that use them, and the metarepo hook's reader.
- `tests/smoke.sh`: the stop hook's cases in check_levels, the printed commands in spaces, the proposal cases in roadmap_edit.
- `docs/hooks.md`: the Stop hook's line.
- `CHANGELOG.md`: four Fixed lines, one of them Breaking.
- `plugin/skills/hubnode/SKILL.md`: the list of a pararepo's proposals, by the branch name its folder makes.
- `plugin/templates/jig/process/rules/rules-roadmap.md`: the hook's refusal of a branch two folders make.

## Test by hand
- In the desktop app, in a repo whose check always fails (exit 2), end a turn twice without changing a file. The first stop sends the agent back. The second ends the turn and shows "jig: the check still fails, and no file changed since it last did, so the turn ends." with the check's output.
- On the Windows PC that reported it: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, or names the missing tool.

## Left
- The run on the reporting Windows PC: not done here.
- How the desktop app shows the let-go message: nobody has looked yet.
- A possible bug, seen in the code and not run: `open_roadmap_proposal` and `roadmap_spec_path` use `root.name`, which in a job's worktree is the job's folder, while `open_proposal` uses the main checkout's name.
