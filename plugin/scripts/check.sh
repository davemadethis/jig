#!/usr/bin/env bash
# Plugin hook. Delegates to the repo's own .jig/process/scripts/check.sh — but only in a repo that
# opted in. The marker lives in .git/, which is never cloned or committed, so a repo
# you fetched from someone else cannot turn this on for itself and get its scripts run.
# `jig init` / `jig install-hooks` writes it.
# It runs the quick level only (no argument): the complete one is the check step's.
set -u
repo="${CLAUDE_PROJECT_DIR:-$PWD}"
cd "$repo" 2>/dev/null || exit 0
gitdir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
[ -f "$gitdir/jig/enabled" ] || exit 0
# It runs as itself when executable, so a repo may write it in any language; through bash
# when not, so a lost executable bit can't switch it off.
s="$repo/.jig/process/scripts/check.sh"
[ -f "$s" ] || exit 0
if [ -x "$s" ]; then run=("$s"); else run=(bash "$s"); fi

# A session ends a turn many times with nothing changed; rerunning the check then proves
# nothing new. The key is the tree git would commit from this worktree, untracked files
# included, hashed through a temporary index so the real one (and anything staged) is left
# alone. Empty when there is nothing to compare. What the check said of each tree is one file
# for every worktree, which `jig queue` reads and writes too: the newest line for a tree decides.
here=$(git rev-parse --absolute-git-dir 2>/dev/null)
state="$here/jig"
quick="$gitdir/jig/quick.log"
worktree_tree() {
  [ -n "$here" ] || return
  # A submodule enters the tree as its HEAD alone, so edits inside one would read as no change.
  git status --porcelain=v2 --ignore-submodules=none 2>/dev/null | grep -qE '^[12] .. S(.M.|..U)' && return
  local tmp
  tmp=$(mktemp "${TMPDIR:-/tmp}/jig-index.XXXXXX")
  # Seeded from the real index, so unchanged files are not hashed again.
  cp "$(git rev-parse --path-format=absolute --git-path index)" "$tmp" 2>/dev/null || rm -f "$tmp"
  GIT_INDEX_FILE="$tmp" git add -A >/dev/null 2>&1 && GIT_INDEX_FILE="$tmp" git write-tree 2>/dev/null
  rm -f "$tmp"
}
tree=$(worktree_tree)
if [ -n "$tree" ]; then
  [ "$(grep "^$tree" "$quick" 2>/dev/null | tail -n 1 | cut -f 2)" = 0 ] && exit 0
  # The board and staged chat files are not code: a change to only those checks nothing.
  changed=$(git diff --name-only HEAD "$tree" 2>/dev/null) && [ -n "$changed" ] \
    && ! printf '%s\n' "$changed" | grep -qvE '^(\.jig/project/jobs\.json|\.jig/project/staging/.*)$' && exit 0
fi

# True when the agent is already going on because a Stop hook sent it back. The host writes its
# input as one line. Read with a limit, since input may never come, and found with no tool a
# machine may lack. Inside a message the same words come with their quotes escaped. A line cut
# short counts as false.
again=""
input=""
IFS= read -r -t 2 input 2>/dev/null
case "${input%$'\r'}" in
  '{'*'"stop_hook_active":true'*'}'|'{'*'"stop_hook_active": true'*'}') again=1;;
esac

# The output is kept, because what may go to stdout depends on how the check ends.
out=/dev/null err=/dev/null
kept=$(mktemp -d "${TMPDIR:-/tmp}/jig-check.XXXXXX") && out="$kept/out" err="$kept/err" && trap 'rm -rf "$kept"' EXIT
start=$(date +%s)
# The check writes each optional step it skips to the file JIG_SKIPPED names; its output says them too.
JIG_SKIPPED="${kept:+$kept/skipped}" "${run[@]}" </dev/null >"$out" 2>"$err"
rc=$?
mkdir -p "$state" 2>/dev/null
# What each stop's check cost, so slow ones show up before they hit the hook's time limit.
printf '%s\tquick\t%s\t%s\n' "$(date +%Y-%m-%dT%H:%M:%S)" "$(( $(date +%s) - start ))" "$rc" >> "$state/check.log" 2>/dev/null
# A pass is kept only when the files are the same after it: an edit made meanwhile may have been
# read by some of its steps and not by others.
if [ -n "$tree" ] && { [ "$rc" != 0 ] || [ "$(worktree_tree)" = "$tree" ]; }; then
  skipped=$(paste -sd ';' "$kept/skipped" 2>/dev/null | sed 's/;/; /g')
  printf '%s\t%s\t%s\n' "$tree" "$rc" "$skipped" >> "$quick" 2>/dev/null
fi
if [ "$rc" != 2 ]; then
  cat "$out"; cat "$err" >&2
  exit "$rc"
fi

# The agent was sent back and the files are the ones that last failed (or can't be compared):
# sending it back again would loop on something it can't fix. The turn ends, and the owner is
# told why the check fails. Only the JSON object may go to stdout.
if [ -n "$again" ] && { [ -z "$tree" ] || [ ! -w "$state" ] || [ "$(cat "$state/check-failed" 2>/dev/null)" = "$tree" ]; }; then
  # The end of each stream, so neither crowds out the other, whichever names the cause.
  why=$({ tail -n 40 "$out"; echo; tail -n 40 "$err"; } | LC_ALL=C tr -d '\000-\010\013-\037' \
    | LC_ALL=C sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e $'s/\t/\\\\t/g' -e 's/$/\\n/' | tr -d '\n')
  printf '{"systemMessage": "jig: the check still fails, and no file changed since it last did, so the turn ends.\\n%s"}\n' "$why"
  exit 0
fi
# Hashed after the check, which may itself write files: the next stop starts from these.
[ -n "$tree" ] && worktree_tree > "$state/check-failed" 2>/dev/null
# With nothing on stdout the host takes "no such file" or "can't open" on stderr for a hook that
# couldn't run, and lets the turn end. The line comes first, so stdout is never read as JSON.
echo "jig: the check failed"
cat "$out"; cat "$err" >&2
exit 2
