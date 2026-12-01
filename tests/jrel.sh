#!/usr/bin/env bash
# jrel <args>: `jig release` for a smoke case, its retro written and committed first when the
# release asks for one and no deferred file waits. Run from anywhere in the repo, as jig is.
# The retro gate's own cases call `jig release` themselves.
top=$(git rev-parse --show-toplevel)
J="python3 $top/.jig/jig.py"
out=$($J release "$@" 2>&1); rc=$?
v=$(printf '%s\n' "$out" | sed -n 's/.*no retro for \(v[0-9.]*\): .*/\1/p' | head -1)
if [ -n "$v" ] && [ -z "$(ls "$top/.jig/process/deferred" 2>/dev/null)" ]; then
  mkdir -p "$top/.jig/process/retros"
  printf '# Retro %s\n\n- **Date:** 2026-11-30\n\n## Deferred files read\n\nnone\n\n## Workarounds\n\nnone\n' "$v" > "$top/.jig/process/retros/$v.md"
  git -C "$top" add .jig/process/retros && git -C "$top" -c core.hooksPath=/dev/null commit -qm "TOOL: retro $v" >/dev/null 2>&1
  exec $J release "$@"
fi
printf '%s\n' "$out"
exit $rc
