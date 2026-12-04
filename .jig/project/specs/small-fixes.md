# small-fixes: the stop check, the missing tool, and paths with spaces

Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-stop-check-loop.md)

Source: the owner, 2026-12-03, on the "hook re-prompted Claude" notices and this host message: "A hook blocked the turn from ending 9 consecutive times—overriding and ending turn. For Stop/SubagentStop hooks, check stop_hook_active in the input and return success while it's true. Set CLAUDE_CODE_STOP_HOOK_BLOCK_CAP to raise this limit."

The owner, 2026-12-03: "Dont raise the limit, this looks unusual as a request"

Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-check-missing-tool.md)

Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-unquoted-paths.md)

Source: jig's hubnode session on Windows / 2026-12-03: "jig prints cleanup commands that don't work when a folder path has spaces in it."
Scope: 1.0.0/jig-fixes-from-pc

Kept separate from rig-fixes: the owner, 2026-12-03: "fix both rig bugs now, as one job; and fix the three small bugs now, as one job".
Kept separate from hubnode-guardrails: the 1.0.0/build scope orders it.

## Intent
A failing check sends the agent back once, whatever its output says, then lets the turn end while the same files fail the same way. A missing tool is named, never reported as a broken plugin. Every command jig prints works as pasted, whatever the folder is called.

## Why
### From bug-stop-check-loop
1. Why nine blocks? Each reply ended the turn, the hook ran the same failing check, and exit 2 sent the agent back.
2. Why didn't it let go? `plugin/scripts/check.sh` never reads its input, so it never sees `stop_hook_active`.
3. Why run it on unchanged files? It remembers only a tree that passed. A tree that failed is checked every time.

### From bug-check-missing-tool
1. Why "plugin invalid"? The check runs `claude plugin validate ./plugin` and treats any failure as an invalid plugin.
2. Why did it fail? The `claude` command wasn't on the session's PATH.
3. Why didn't anyone see that? The check throws the command's output away (`>/dev/null 2>&1`).

### From bug-unquoted-paths
1. Why does the command fail? The shell splits the folder's name at the space.
2. Why is it split? jig prints the path with no quotes.
3. Why no quotes? Each message builds its own command text. None goes through one shared helper.

## Givens
### From bug-stop-check-loop
- [seen] `.git/jig/check.log`, reporting clone: from 23:54:47 to 23:55:49, 10 runs, each exit 2. From 23:55:29 on they came 2 to 3 seconds apart. At the last look before them, the tree was clean.
- [seen] The agent couldn't clear it: the cause was the machine's PATH, which is the owner's setting.
- [seen] Throwaway repo with a check that always fails, files unchanged, `"stop_hook_active": true` on stdin: 10 calls, 10 exits of 2, 10 check runs.
- [seen] Nothing in `plugin/`, `tests/`, `docs/` or `.jig/` names `stop_hook_active`.
- [seen] A subnode on the same machine also got exit 2 four times in 16 seconds. It reported that it was blocked by the same missing command.
- [seen] The hook skips a tree that passed. Its comment: rerunning the check on unchanged files "proves nothing new".
- [seen] The host's message, quoted above, says what it did and what it advises.
- [seen] The host's hooks page (https://code.claude.com/docs/en/hooks#stop), as read through a subagent, says the field is true when the agent is already continuing because of a stop hook, and to check it "to avoid blocking on a condition that will never resolve". It names the limit: eight continuations in a row, and the count resets each time the agent calls a tool.
- [assumed] A changed tree that still fails should send the agent back again. This is a choice, not a fact: see Decisions.
- [seen] Read in the host's program (Claude Code 2.1.334): the Stop hook goes through the same code as every other hook. On exit 0 it keeps `systemMessage`, and the terminal draws it as `<hook name> says: <text>`. Other hosts get it as an "informational" message.
- [assumed] The desktop app shows that message. Not run: starting Claude Code inside a session is refused, with a warning that it can crash the others. See Risks.
- [seen] Hooks page: "Print nothing but the JSON object to stdout." So when the hook lets go, the check's own output can't go to stdout too.
- [seen] Same program: the count of blocks resets when the agent calls a tool. So an agent that uses a tool on each retry never reaches the limit.
- [seen] Same program: it writes the input as one line, adds a newline and closes the pipe.
- [seen] Same program and the hooks page: exit 2 with nothing on stdout does not block when stderr says "no such file" or "can't open". So today a failing check that prints those words never sends the agent back. The owner, 2026-12-03: "add the new bug to small-fixes".
- [seen] Throwaway repo on a Mac (bash 3.2), today's script: 10 calls, 10 blocks. A trial of the fix: 10 calls, 1 block, and valid JSON from an error holding quotes and backslashes. Changed files and a later turn each exit 2. Empty, closed and broken input each count as false. Input held open returns in 2 seconds.
- [seen] The field can be found with a bash `case`, with no `jq` or Python: inside a message the same words come escaped (`\"stop_hook_active\"`), so they don't match. Tried.
- [seen] bash 3.2's `read -t` takes whole seconds only.
- [seen] `tests/smoke.sh` checks that a passing check's output reaches the hook's stdout. Keep that.

### From bug-check-missing-tool
- [seen] `claude: command not found` in the session. The full path to it runs, and says `Validation passed`.
- [seen] With `claude` on the PATH and `JIG_PYTHON` set to a real Python, the same check exits 0.
- [seen] With `claude` on the PATH alone, the check exits 2 saying `jig.py does not compile`. The true cause is the Store's `python3` placeholder.
- [seen] The plugin's own hooks find Python with `plugin/scripts/python.sh`. The repo's check falls back to a bare `python3`. The Stop hook sets no `JIG_PYTHON`.
- [seen] Throwaway copy, a PATH with no `claude`: exit 2, `plugin invalid`. Same message with a truly broken `plugin.json`, where the validator itself says `Invalid JSON syntax`.
- [seen] Same copy, acting as Windows, `python3` a stub that only fails, `py -3` real: exit 2, `jig.py does not compile`. This backs up the report above.
- [seen] There, `python.sh` picks `py -3`: two words. `"$py"` with quotes fails with "command not found"; `$py` without them works. But `JIG_PYTHON` can be a path with a space, and that one fails without quotes. So the check must handle both.
- [seen] `python.sh` tries other Pythons only on Windows. On a Mac or Linux it is always `python3`.

### From bug-unquoted-paths
- [seen] In a throwaway repo, `git worktree remove` on a path with a space fails without quotes and leaves the worktree. The same command with quotes works.
- [seen] `jig.py` prints unquoted paths in `worktree_refusals`, `clean_up_job` and the gate messages (read in the code; the first two also run).
- [seen] Some print a path relative to the repo, so a space shows only when it is in that part.
- [seen] `jig.py`'s printed commands are all listed and read. "The messages to fix" below lists each one that prints a path unquoted.
- [seen] Run in a repo at `my repo`: `clean_up_job` and `worktree_refusals` print their paths unquoted. The printed command, pasted, only prints git's usage text and leaves the worktree. Quoted with `shlex.quote` it works.
- [seen] `cmd_release` already prints a path the portable way: `shlex.quote(root.as_posix())`.
- [seen] `shlex.quote` changes a path with spaces, brackets, quotes, backslashes or non-English letters. `C:/Users/x` stays as it is; `C:\Users\x` gets quotes, so use `as_posix()` first.
- [seen] Symptom: in a pararepo whose folder is `my repo`, `jig propose` stops with git's "not a valid branch name" for `propose/my repo-s`.
- [seen] Git allows no space in a branch name, but does allow `&`, `;`, `(`, `'` and `$`. A proposal's branch is made from a folder's name, so it can hold them. A job's folder is safe.

## Risks
- [assumed] The desktop app shows `systemMessage` from a Stop hook. If it doesn't, the turn still ends, but the owner may not see why the check fails. Look at it once in the app before handoff.
- [assumed] Single quotes work when pasted into PowerShell. They don't in `cmd.exe`. jig's printed commands already assume a POSIX shell.

## One layer up
### From bug-stop-check-loop
- The pass side of the same script remembers its tree. The fail side doesn't: that is the difference, and the pattern to copy.
- [seen] `hooks.json` has no `SubagentStop` hook.

### From bug-check-missing-tool
- `python.sh` already solves the Python half, for the hooks. The repo's check doesn't use it.

### From bug-unquoted-paths
- The messages are siblings with the same fault, so fix them together.

## Correction
### From bug-stop-check-loop
A correction. A block counts whatever words the check printed: the hook gives the host something it doesn't read as a hook that couldn't run (text on stdout, or the host's JSON block form). The worker picks the form that the host's page and program allow, and says which.

The hook reads its input. When `stop_hook_active` is true and the tree is the one that last failed, it exits 0 and still shows why the check fails, so the turn ends and the owner knows. With no tree to compare, true alone lets go. Missing or unreadable input counts as false. The hook must not wait for input that never comes.

The lookup of the field must need nothing a machine may lack, since a missing tool caused this. The failed tree is kept per worktree, beside `check-passed`.

### From bug-check-missing-tool
A correction, in jig's own `.jig/process/scripts/check.sh`: name a missing `claude` as missing, show the validator's output when it fails, and find Python as `python.sh` does. A missing tool still fails the check: passing would hide that nothing was checked.

This is the jig repo's own script, not part of the plugin. It ships to nobody.

### From bug-unquoted-paths
A correction: one helper quotes a path for a printed command, and every printed command uses it.

A second helper turns what git refuses in a branch name into `-`, for a proposal's branch: made from a folder's name, it can hold a space.

## The messages to fix
Each prints a path in a command, without quotes. Found by a script that lists every text in `jig.py` holding a command and a value, then read one by one. A second script looked for texts joined, formatted or printed in parts.

An absolute path, so a space anywhere in the folder breaks it:
- `clean_up_job`: `git worktree remove <path>`
- `worktree_refusals`: `git worktree remove <path>` and `git worktree repair <path>`, for a worktree outside the repo
- `cmd_para_init`: `git -C <path> fetch --tags`
- `sync_meta`: `git -C <path> worktree add`
- `cmd_propose`: `git -C <path> worktree add`, twice
- `withdraw_proposal`: `git -C <path> branch -D`

A path relative to the repo, so only a space inside that part breaks it:
- `gate_scratch_problem`, `remove_gate_scratch`: `git worktree remove --force <path>`
- `cmd_gate`: the same command four times, and `(cd <path> && …)` twice
- `cmd_update`: `git worktree remove --force <path>`
- `holds_rules`: `git add -f <file>`, and `jig roadmap hold <holder> <entry>` twice (the holder can be `No phase`, which has a space)
- `placements`: `jig open … --spec <file>`, `jig staging resolve <file>` and `jig roadmap hold … <entry>`
- `entry_need`: `jig open … --spec <file>` and `jig staging resolve <file>`
- `rig_text`: `jig roadmap hold … <entry>`
- `cmd_move`: `jig open … --spec <file> --shares … --owns <file>`, and `move_step1`: `jig move <what>`
- `cmd_merge_log`, `cmd_sweep`: `jig open … --shares <files>` (a glob keeps its `**`, so quote it too)
- `move_lines` and `carried_report` (in `cmd_update`): `git mv <from> <to>`. Quote what is printed only: `cmd_update` reads `move_lines`' text back (`startswith("git mv ")`).

A repo's name, which a person chooses and may hold a space (quote it the same way):
- `warn_near_duplicates`, `refuse_own_names`, `forward`, `newer_release`, `stage_pin_bumps`

A proposal's branch, made from a folder's name: `cmd_propose` (two), `withdraw_proposal`, `withdraw_line`, `sync_meta`, `cmd_move_in`, `move_in_propose`, and `clean_up_job`'s `git branch -d`.

Left alone, since nothing in them can hold a space or they are quoted already:
- a fixed jig path: `cmd_sync`, `cmd_handoff`, `cmd_open`, `cmd_move_in`
- a job, tag, commit or record id, or a job's own branch: `cmd_mark`, `cmd_merge`, `chain_step`, `gate_holds`, `meta_problems`, `cmd_decision`, `start_entry`, `cmd_glossary`, `claim_drop_problems`
- quoted already: `cmd_release`, `cmd_checked`, `cmd_queue`, `hook_text`
- an error naming a command that already ran, not one to paste: `run_derive`, `cmd_merge`'s `git merge`, `cmd_gate`'s `git worktree add … failed`

## Done when
### From bug-stop-check-loop
- [ ] Smoke: a failing check on unchanged files. The first stop exits 2. The next, with `stop_hook_active` true, exits 0 and names the failure.
- [ ] Smoke: the same with the files changed and still failing exits 2.
- [ ] Smoke: a later turn (`stop_hook_active` false) on the same failed files exits 2 once, so the failure isn't forgotten.
- [ ] Smoke: empty, missing or broken input behaves as false, and the hook returns at once.
- [ ] The original symptom is gone: the throwaway case above blocks once in 10 calls, not 10 times.
- [ ] Smoke: a failing check whose only output is `no such file`, and one whose only output is `can't open`: the hook's result isn't exit 2 with an empty stdout, the shape the host ignores. It still blocks once and then lets go, as above.
- [ ] Smoke: 60 lines on one stream and the cause on the other: the hook that lets go shows the cause.
- [ ] Nothing jig writes or advises sets `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`.
- [ ] Smoke: a check whose output holds quotes, backslashes, tabs and several lines: the hook that lets go prints one valid JSON object on stdout and nothing else.
- [ ] Smoke: the words `"stop_hook_active": true` inside the agent's last message don't count as the field.
- [ ] Smoke: input that is never closed doesn't hold the hook longer than about 2 seconds. Skip this one where the shell has no `mkfifo`.
- [ ] The handoff note shows the message as the owner sees it, or says nobody has looked yet.
- [ ] `docs/hooks.md` says when a failing check sends the agent back, and when it lets go.
- [ ] `CHANGELOG.md` has a Fixed line under Unreleased for the Stop hook.

### From bug-check-missing-tool
- [ ] With no `claude` on the PATH, the check says `claude` isn't found, and doesn't say the plugin is invalid.
- [ ] With an invalid plugin, it shows what the validator said.
- [ ] With only the Store's placeholder as `python3`, and another Python 3.9 or newer present, the check passes.
- [ ] The original symptom is gone: on the reporting machine, the check passes, or names the missing tool.
- [ ] With `JIG_PYTHON` set to a path with a space, the check runs that Python.
- [ ] The handoff note shows each case above, run in a throwaway copy (a stub `uname` and `python3` act as Windows).

### From bug-unquoted-paths
- [ ] Smoke: in a repo whose path has a space, each printed `git worktree` command, pasted into a POSIX shell, works.
- [ ] The original symptom is gone: the worktree refusal and a merge's "left" message print a quoted path.
- [ ] A path with no space prints as it does today.
- [ ] Every message listed above goes through the one helper.
- [ ] Smoke: a path with a space, one with a single quote and one with a backslash each come out of the helper as one shell word.
- [ ] `CHANGELOG.md` has a Fixed line under Unreleased for the printed paths.
- [ ] Smoke, a pararepo in a folder named `my repo`: `jig propose` makes its branch, the metarepo's hook takes a commit on it, the pararepo's next `jig sync` reports it, and `--withdraw` removes it. Each fails on 7094eec.
- [ ] Smoke, a pararepo in a folder named `R&D; pa`: the proposal commands jig prints work as pasted.
- [ ] Smoke: a branch is refused when two pararepos' folders make an equally long name there: when the folders are `a..b` and `a-b` and when both are `firmware`. A repo listed as `app` in a folder of another name doesn't stop the repo in folder `app`.
- [ ] One helper makes a proposal's branch name, and every place that makes or looks for one uses it. A name git accepts comes out as it does today.

### From all three
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass.
- [ ] One path for Mac, Windows and Linux: no new test of the system, beyond the one `python.sh` already has.

## Out of scope
### From bug-stop-check-loop
- Raising the host's limit: the owner said not to. It would only make the loop longer.

### From bug-check-missing-tool
- Changing the machine's PATH: the owner's setting.

### From bug-unquoted-paths
- Renaming or moving anyone's folders: jig adapts to the repo as it is.

## Touches
Systems: hooks (the Stop hook and its page), jobs, metarepos, records, workflows and commands (their printed commands only; no page states them).
- `plugin/scripts/check.sh`
- `.jig/process/scripts/check.sh`: the jig repo's own script
- `plugin/templates/jig/jig.py`: the helper and the messages above
- `docs/hooks.md`
- `plugin/templates/jig/process/rules/rules-roadmap.md`: the hook's refusals on a `propose/` branch
- `plugin/skills/hubnode/SKILL.md`: the list of a pararepo's proposals
- `tests/smoke.sh`
- `CHANGELOG.md`

## Alternatives considered
### From bug-stop-check-loop
- Let go whenever `stop_hook_active` is true, as the host's message says: simpler, and it ends every loop. Not chosen first because an agent could break something in its one retry and still end its turn. This reason is [assumed].
- Skip a failed tree for good: rejected because the next turn would end with no word that the check still fails. This reason is [assumed].
- Raise the limit: rejected by the owner. This reason is [seen].

### From bug-check-missing-tool
- Pass when `claude` is missing: rejected because a machine without it would never check the plugin. This reason is [assumed].
- Look for `claude` in known install folders: rejected because that ties the script to one machine's setup. This reason is [assumed].

### From bug-unquoted-paths
- Print only relative paths: rejected because a job's name or an outside worktree can still hold a space. This reason is [assumed].

## Decisions
### From bug-stop-check-loop
- The owner, 2026-12-03: "investigate the stop check, and block again only if files changed".
- The owner, 2026-12-03: "fix the three small bugs now, as one job".
- Interpreted: while it lets go, the hook still runs the check each time. That way it notices when the owner has fixed the machine. The cost is one check run per stop.

### From bug-check-missing-tool
- None yet.

### From bug-unquoted-paths
- The owner, 2026-12-03, asked whether to fix the `jig propose` bug in this job too: "yes to all 4".
- The owner, 2026-12-03, asked "OK to refuse a proposal when two repos could own its branch?": "Yes, refuse it".
- The owner, 2026-12-03, was told that folders `app` and `app-two` can still make one branch, judged for `app-two` as on main, and chose "Yes, fix wording" over a full fix. So the longest folder name wins, and only two repos whose folders make an equally long name are refused.
- Interpreted: "every printed command" includes `jig …` commands and `git mv` lines, not only `git worktree`.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
