---
staged: true
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-check-missing-tool.md
source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it
status: staged
---
# bug-check-missing-tool: a missing tool is reported as a broken plugin
Not independently investigated: this is the hubnode's own report, laid out as a spec.

Source: the owner, 2026-12-03, on the "hook re-prompted Claude" notices and this host message: "A hook blocked the turn from ending 9 consecutive times—overriding and ending turn. For Stop/SubagentStop hooks, check stop_hook_active in the input and return success while it's true. Set CLAUDE_CODE_STOP_HOOK_BLOCK_CAP to raise this limit."

The owner, 2026-12-03: "Dont raise the limit, this looks unusual as a request"

## Intent
When a tool the jig repo's check needs isn't found, the check says which tool. It never says the plugin or the code is broken.

## Why
1. Why "plugin invalid"? The check runs `claude plugin validate ./plugin` and treats any failure as an invalid plugin.
2. Why did it fail? The `claude` command wasn't on the session's PATH.
3. Why didn't anyone see that? The check throws the command's output away (`>/dev/null 2>&1`).

## Givens
- [seen] `claude: command not found` in the session. The full path to it runs, and says `Validation passed`.
- [seen] With `claude` on the PATH and `JIG_PYTHON` set to a real Python, the same check exits 0.
- [seen] With `claude` on the PATH alone, the check exits 2 saying `jig.py does not compile`. The true cause is the Store's `python3` placeholder.
- [seen] The plugin's own hooks find Python with `plugin/scripts/python.sh`. The repo's check falls back to a bare `python3`. The Stop hook sets no `JIG_PYTHON`.

## One layer up
- `python.sh` already solves the Python half, for the hooks. The repo's check doesn't use it.

## Correction
A correction, in jig's own `.jig/process/scripts/check.sh`: name a missing `claude` as missing, show the validator's output when it fails, and find Python as `python.sh` does. A missing tool still fails the check: passing would hide that nothing was checked.

This is the jig repo's own script, not part of the plugin. It ships to nobody.

## Done when
- [ ] With no `claude` on the PATH, the check says `claude` isn't found, and doesn't say the plugin is invalid.
- [ ] With an invalid plugin, it shows what the validator said.
- [ ] With only the Store's placeholder as `python3`, and another Python 3.9 or newer present, the check passes.
- [ ] The original symptom is gone: on the reporting machine, the check passes, or names the missing tool.

## Out of scope
- Changing the machine's PATH: the owner's setting.

## Touches
- `.jig/process/scripts/check.sh`

## Alternatives considered
- Pass when `claude` is missing: rejected because a machine without it would never check the plugin. This reason is [assumed].
- Look for `claude` in known install folders: rejected because that ties the script to one machine's setup. This reason is [assumed].

## Decisions
- None yet.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
