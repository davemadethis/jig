#!/usr/bin/env bash
# Plugin hook, on UserPromptSubmit. In the trunk checkout of a jig repo whose .jig/project/inbox/ holds
# unread messages, prints one line with their count and the command that reads them; in a repo
# with stubnodes, on a prompt the owner typed, it first runs `jig watch --owner`, which lets the node's watcher wake it again and
# names the node's questions for the owner still unanswered. It reads and moves nothing: a subnode session may have the trunk folder as its project too, and only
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
# .jig/inbox/ in a repo still on 0.17's layout, until its `/jig:update` moves it.
inbox="$top/.jig/project/inbox"; [ -d "$inbox" ] || inbox="$top/.jig/inbox"
. "$(dirname "$0")/python.sh"
# The owner spoke: a node's watcher may wake its session again (`jig watch --owner` resets the
# count, and prints the node's questions for the owner that no message answers yet). Only where
# the repo lists stubnodes: elsewhere there is no node to talk to, and no Python runs here.
if [ "$owner" = yes ] && [ -n "${py:-}" ] && grep -q '"stubnodes"' "$top/.jig/process/config.json" 2>/dev/null; then
  (cd "$top" && $py .jig/jig.py watch --owner 2>/dev/null)
fi
n=$(find "$inbox" -maxdepth 1 -type f -name '*.md' 2>/dev/null | wc -l | tr -d ' ')
[ "${n:-0}" -gt 0 ] || exit 0
s=""; [ "$n" = 1 ] || s="s"
echo "jig: $n unread message$s in ${inbox#"$top"/}/ for this repo's hubnode: \`${py:-python3} .jig/jig.py inbox\` shows and marks them read."
exit 0
