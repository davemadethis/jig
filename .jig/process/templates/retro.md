# Retro vX.Y.Z

- **Date:** YYYY-MM-DD

## Deferred files read

- .jig/process/deferred/<job>.md

## Findings

- <job>, round N, <rank>: <finding> — let go: <the owner's reason>
- <job>, round N, <rank>: <finding> — staged as <file>

## Workarounds

- .jig/process/workarounds/NN-<slug>.md: keep — <why>
- .jig/process/workarounds/NN-<slug>.md: stage a fix as <file>

<!-- One record per release, written by /jig:retro before `jig release`, which refuses while a
deferred file waits that this retro doesn't name. The retro deletes each deferred file it
settled, in its own commit. `## Workarounds` is needed for a milestone (X.0.0): a line for each
workaround record, the owner's word on it. Nothing has to be resolved. -->
