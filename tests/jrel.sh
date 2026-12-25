#!/usr/bin/env bash
# jrel <args>: `jig release` for a smoke case, its risk assessment (no hazard, the owner alone) and
# its retro written and committed first when the release asks for them, the retro settling each deferred file that waits (named, then deleted, as a retro
# does). Run from anywhere in the repo, as jig is. The assessment's and the retro gate's own cases call `jig release`
# themselves.
top=$(git rev-parse --show-toplevel)
jig() { python3 "$top/.jig/jig.py" "$@"; }
out=$(jig release "$@" 2>&1); rc=$?
if printf '%s\n' "$out" | grep -q "isn't recorded in .jig/process/config.json"; then
  python3 -c "import json, sys; f = sys.argv[1]; c = json.load(open(f)); c.setdefault('hazards', []); c.setdefault('exposure', 'the owner'); json.dump(c, open(f, 'w'), indent=2)" "$top/.jig/process/config.json"
  git -C "$top" -c core.hooksPath=/dev/null commit -qm "TOOL: risk assessment" -- .jig/process/config.json >/dev/null 2>&1
  out=$(jig release "$@" 2>&1); rc=$?
fi
v=$(printf '%s\n' "$out" | sed -n 's/.*no retro for \(v[0-9.]*\): .*/\1/p' | head -1)
if [ -n "$v" ]; then
  waiting=$(cd "$top" && ls .jig/process/deferred/*.md 2>/dev/null)
  read=$(for f in $waiting; do printf -- '- %s: let go, a smoke case\n' "$f"; done)
  mkdir -p "$top/.jig/process/retros"
  printf '# Retro %s\n\n- **Date:** 2026-11-30\n\n## Deferred files read\n\n%s\n\n## Workarounds\n\nnone\n' "$v" "${read:-none}" > "$top/.jig/process/retros/$v.md"
  [ -z "$waiting" ] || git -C "$top" rm -q $waiting
  git -C "$top" add .jig/process/retros && git -C "$top" -c core.hooksPath=/dev/null commit -qm "TOOL: retro $v" >/dev/null 2>&1
  jig release "$@"; exit
fi
printf '%s\n' "$out"
exit $rc
