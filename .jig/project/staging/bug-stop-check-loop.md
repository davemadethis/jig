---
staged: true
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-stop-check-loop.md
source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it
status: staged
---
# bug-stop-check-loop: the Stop hook blocks a turn again and again
Not independently investigated: this is the hubnode's own report, laid out as a spec.

Source: the owner, 2026-12-03, on the "hook re-prompted Claude" notices and this host message: "A hook blocked the turn from ending 9 consecutive times—overriding and ending turn. For Stop/SubagentStop hooks, check stop_hook_active in the input and return success while it's true. Set CLAUDE_CODE_STOP_HOOK_BLOCK_CAP to raise this limit."

The owner, 2026-12-03: "Dont raise the limit, this looks unusual as a request"

## Intent
A failing check sends the agent back once. It doesn't send it back again while the same files fail the same way. The host's limit stays as it is.

## Why
1. Why nine blocks? Each reply ended the turn, the hook ran the same failing check, and exit 2 sent the agent back.
2. Why didn't it let go? `plugin/scripts/check.sh` never reads its input, so it never sees `stop_hook_active`.
3. Why run it on unchanged files? It remembers only a tree that passed. A tree that failed is checked every time.

## Givens
- [seen] `.git/jig/check.log`, reporting clone: from 23:54:47 to 23:55:49, 10 runs, each exit 2. From 23:55:29 on they came 2 to 3 seconds apart. At the last look before them, the tree was clean.
- [seen] The agent couldn't clear it: the cause was the machine's PATH, which is the owner's setting.
- [seen] Throwaway repo with a check that always fails, files unchanged, `"stop_hook_active": true` on stdin: 10 calls, 10 exits of 2, 10 check runs.
- [seen] Nothing in `plugin/`, `tests/`, `docs/` or `.jig/` names `stop_hook_active`.
- [seen] A subnode on the same machine also got exit 2 four times in 16 seconds. It reported that it was blocked by the same missing command.
- [seen] The hook skips a tree that passed. Its comment: rerunning the check on unchanged files "proves nothing new".
- [seen] The host's message, quoted above, says what it did and what it advises.
- [seen] The host's hooks page (https://code.claude.com/docs/en/hooks#stop), as read through a subagent, says the field is true when the agent is already continuing because of a stop hook, and to check it "to avoid blocking on a condition that will never resolve". It names the limit: eight continuations in a row, and the count resets each time the agent calls a tool.
- [assumed] So an agent that calls a tool on each retry may never reach the limit, and the loop has no end. Not run.
- [assumed] A hook can tell the owner something without blocking, by `systemMessage` in JSON. The page lists it as shown to the user, but doesn't say a Stop hook shows it. The fix depends on this: try it first.
- [assumed] A changed tree that still fails should send the agent back again. This is a choice, not a fact: see Decisions.

## One layer up
- The pass side of the same script remembers its tree. The fail side doesn't: that is the difference, and the pattern to copy.
- [seen] `hooks.json` has no `SubagentStop` hook.

## Correction
A correction. The hook reads its input. When `stop_hook_active` is true and the tree is the one that last failed, it exits 0 and still shows why the check fails, so the turn ends and the owner knows. With no tree to compare, true alone lets go. Missing or unreadable input counts as false. The hook must not wait for input that never comes.

The lookup of the field must need nothing a machine may lack, since a missing tool caused this. The failed tree is kept per worktree, beside `check-passed`.

## Done when
- [ ] Smoke: a failing check on unchanged files. The first stop exits 2. The next, with `stop_hook_active` true, exits 0 and names the failure.
- [ ] Smoke: the same with the files changed and still failing exits 2.
- [ ] Smoke: a later turn (`stop_hook_active` false) on the same failed files exits 2 once, so the failure isn't forgotten.
- [ ] Smoke: empty, missing or broken input behaves as false, and the hook returns at once.
- [ ] The original symptom is gone: the throwaway case above blocks once in 10 calls, not 10 times.
- [ ] Nothing jig writes or advises sets `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`.

## Out of scope
- Raising the host's limit: the owner said not to. It would only make the loop longer.

## Touches
- `plugin/scripts/check.sh`
- `tests/smoke.sh`
- `docs/hooks.md`

## Alternatives considered
- Let go whenever `stop_hook_active` is true, as the host's message says: simpler, and it ends every loop. Not chosen first because an agent could break something in its one retry and still end its turn. This reason is [assumed].
- Skip a failed tree for good: rejected because the next turn would end with no word that the check still fails. This reason is [assumed].
- Raise the limit: rejected by the owner. This reason is [seen].

## Decisions
- The owner, 2026-12-03: "investigate the stop check, and block again only if files changed".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
