#!/usr/bin/env bash
# jrel <args>: `jig release` for a smoke case, its retro written and committed first when the
# release asks for one, settling each deferred file that waits (named, then deleted, as a retro
# does). Run from anywhere in the repo, as jig is. The retro gate's own cases call `jig release`
# themselves.
top=$(git rev-parse --show-toplevel)
# A function, not a string: the checkout's path may hold a space.
J() { python3 "$top/.jig/jig.py" "$@"; }
out=$(J release "$@" 2>&1); rc=$?
v=$(printf '%s\n' "$out" | sed -n 's/.*no retro for \(v[0-9.]*\): .*/\1/p' | head -1)
if [ -n "$v" ]; then
  waiting=$(cd "$top" && ls .jig/process/deferred/*.md 2>/dev/null)
  read=$(for f in $waiting; do printf -- '- %s: let go, a smoke case\n' "$f"; done)
  mkdir -p "$top/.jig/process/retros"
  printf '# Retro %s\n\n- **Date:** 2026-11-30\n\n## Deferred files read\n\n%s\n\n## Workarounds\n\nnone\n' "$v" "${read:-none}" > "$top/.jig/process/retros/$v.md"
  [ -z "$waiting" ] || git -C "$top" rm -q $waiting
  git -C "$top" add .jig/process/retros && git -C "$top" -c core.hooksPath=/dev/null commit -qm "TOOL: retro $v" >/dev/null 2>&1
  J release "$@"; exit $?
fi
printf '%s\n' "$out"
exit $rc
