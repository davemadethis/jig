#!/usr/bin/env bash
# jrel <args>: `jig release` for a smoke case, its retro written and committed first when the
# release asks for one and no deferred file waits. The retro gate's own cases call
# `jig release` themselves.
J="python3 .jig/jig.py"
out=$($J release "$@" 2>&1); rc=$?
v=$(printf '%s\n' "$out" | sed -n 's/.*no retro for \(v[0-9.]*\): .*/\1/p' | head -1)
if [ -n "$v" ] && [ -z "$(ls .jig/process/deferred 2>/dev/null)" ]; then
  mkdir -p .jig/process/retros && printf '# Retro %s\n\n- **Date:** 2026-11-30\n\n## Deferred files read\n\nnone\n' "$v" > ".jig/process/retros/$v.md"
  git add .jig/process/retros && git -c core.hooksPath=/dev/null commit -qm "TOOL: retro $v" >/dev/null 2>&1
  exec $J release "$@"
fi
printf '%s\n' "$out"
exit $rc
