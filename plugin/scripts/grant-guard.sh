#!/usr/bin/env bash
# Plugin hook, on PreToolUse for the shell tool. A grant starts only from the owner's typed
# /jig:grant, whose skill runs `jig grant` from its own shell line (the host fires no PreToolUse
# hook for that line). So a command the model runs that starts a grant is refused: `jig grant` or
# `jig.py grant` with any form but --end, --status or --review, or one that sets the variable
# jig grant's own commit carries. Everything else passes with no output. Exit 2 refuses, its
# stderr shown to the model.
set -u
event=$(cat 2>/dev/null)
. "$(dirname "$0")/python.sh"
[ -n "${py:-}" ] || exit 0
printf '%s' "$event" | $py -c '
import json, re, sys
try:
    cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
except ValueError:
    sys.exit(0)
if not isinstance(cmd, str):
    sys.exit(0)
why = ""
if "JIG_GRANT_COMMIT" in cmd:
    why = "it sets JIG_GRANT_COMMIT, which only jig grant'"'"'s own commit carries"
for m in re.finditer(r"(?:^|[\s;&|(`])(?:\S*/)?jig(?:\.py)?\s+grant(?=[\s;&|)`]|$)([^;&|`)\n]*)", cmd):
    words = m.group(1).split()
    if not words or words[0].split("=")[0] not in ("--end", "--status", "--review"):
        why = "it starts a grant"
if why:
    print(f"jig: refused: {why}. Only the owner starts a grant, by typing /jig:grant with its bound: "
          "if the owner asked for one, put the exact /jig:grant line on the run card (/jig:decide, A run card); the owner'"'"'s send of it is the grant. "
          "`jig grant --status`, `--review` and `--end` are anyone'"'"'s.", file=sys.stderr)
    sys.exit(2)
'
