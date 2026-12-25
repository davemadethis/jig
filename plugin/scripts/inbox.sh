#!/usr/bin/env bash
# Plugin hook, on UserPromptSubmit. In the trunk checkout of a jig repo whose .jig/project/inbox/ holds
# unread messages, prints one line with their count and the command that reads them; on a prompt the
# owner typed, it names each spec of a started wave with no worker recorded, and marks the turn as
# the owner's for wave-workers.sh, the Stop hook; in a clone
# where a watcher has run, on a prompt the owner typed, it first runs `jig watch --owner`, which lets the watcher wake the
# session again and names the questions for the owner still unanswered. It reads and moves nothing: a subnode session may have the trunk folder as its project too, and only
# the hubnode's `jig inbox` marks a message read. Anywhere else (no .jig/, a job's worktree, an
# empty inbox, a repo that never ran `jig install-hooks`) it prints nothing. Always exits 0, so
# it can never block a prompt.
set -u
# The event's JSON. The host fires this hook for prompts the owner never typed too: a background
# command's exit notice (the watcher's own wake), another session's message, a side session's
# event. Each comes wrapped in one of these tags, and none is the owner speaking.
not_owner='task-notification cross-session-message side-sessions-event'
event=$(cat 2>/dev/null)
owner=yes
for tag in $not_owner; do
  case "$event" in *"<$tag"*|*"\\u003c$tag"*) owner=no ;; esac
done
cd "${CLAUDE_PROJECT_DIR:-$PWD}" 2>/dev/null || exit 0
top=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
[ "$(cd "$top" && pwd -P)" = "$(cd "$(dirname "$common")" && pwd -P)" ] || exit 0
# Only in a repo that opted in, as check.sh: the marker is in .git/, which a fetched repo
# can't bring with it.
[ -f "$common/jig/enabled" ] || exit 0
inbox="$top/.jig/project/inbox"
. "$(dirname "$0")/python.sh"
# Per session: another one may have the trunk folder as its project too. A prompt the owner didn't
# type takes the mark away, so no turn an event began is ever refused its end.
session=$(printf '%s' "$event" | sed -n 's/.*"session_id": *"\([A-Za-z0-9_-]*\)".*/\1/p' | head -1)
if [ -n "$session" ]; then
  if [ "$owner" = yes ]; then
    mkdir -p "$common/jig/owner-turns" 2>/dev/null && : > "$common/jig/owner-turns/$session"
  else
    rm -f "$common/jig/owner-turns/$session"
  fi
fi
if [ "$owner" = yes ] && [ -n "${py:-}" ] && [ -f "$common/jig/wave-workers.json" ]; then
  (cd "$top" && $py .jig/jig.py wave started 2>/dev/null | sed 's/^/jig: /')
fi
# The owner spoke: the watcher may wake its session again (`jig watch --owner` resets the count,
# and prints the questions for the owner that no message answers yet). Only where a watcher has
# run (its lock file stays): elsewhere nothing wakes the session, and no Python runs here.
if [ "$owner" = yes ] && [ -n "${py:-}" ] && [ -f "$common/jig/watch.lock" ]; then
  (cd "$top" && $py .jig/jig.py watch --owner 2>/dev/null)
fi
n=$(find "$inbox" -maxdepth 1 -type f -name '*.md' 2>/dev/null | wc -l | tr -d ' ')
[ "${n:-0}" -gt 0 ] || exit 0
s=""; [ "$n" = 1 ] || s="s"
echo "jig: $n unread message$s in ${inbox#"$top"/}/ for this repo's hubnode: \`${py:-python3} .jig/jig.py inbox\` shows and marks them read."
exit 0
