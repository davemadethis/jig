#!/usr/bin/env bash
# Plugin hook, on Stop. In the trunk checkout, on a turn the owner's prompt began, it refuses once
# to let the turn end while a started wave has a spec with no worker recorded (`jig wave started`
# prints them), so a wave's workers all start on the owner's yes. It never holds a session: it
# takes away the mark inbox.sh made for the turn, lets go when a Stop hook already sent the agent
# back, and says nothing with no mark, no started wave, or anywhere but the trunk checkout.
set -u
event=""
# With a limit, as check.sh: input may never come.
IFS= read -r -t 2 event 2>/dev/null
cd "${CLAUDE_PROJECT_DIR:-$PWD}" 2>/dev/null || exit 0
top=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
[ "$(cd "$top" && pwd -P)" = "$(cd "$(dirname "$common")" && pwd -P)" ] || exit 0
[ -f "$common/jig/enabled" ] || exit 0
session=$(printf '%s' "$event" | sed -n 's/.*"session_id": *"\([A-Za-z0-9_-]*\)".*/\1/p' | head -1)
[ -n "$session" ] && [ -f "$common/jig/owner-turns/$session" ] || exit 0
rm -f "$common/jig/owner-turns/$session"
case "$event" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;; esac
[ -f "$common/jig/wave-workers.json" ] || exit 0
. "$(dirname "$0")/python.sh"
[ -n "${py:-}" ] || exit 0
left=$(cd "$top" && $py .jig/jig.py wave started 2>/dev/null)
[ -n "$left" ] || exit 0
echo "jig: a started wave has workers missing"
printf '%s\n' "$left" | sed 's/^/jig: /' >&2
exit 2
