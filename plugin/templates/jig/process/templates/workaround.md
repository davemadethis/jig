# NN. What the workaround patches, in a line

- **Date:** YYYY-MM-DD
- **Status:** in force
- **Where:** path/to/file.c, its `WORKAROUND:` comment

## Context

What broke, and why the real fix can't be made now.

## Patch

What the workaround does.

## Consequences

What it costs, and the proof it fires (a log line, a test).

## Alternative rejected

The fix not taken, and why. [seen] or [assumed]

<!-- A ledger item: it lives while its WORKAROUND: comment does, and is deleted in the commit
that removes the comment (R7). A job writes it as new-<slug>.md and `jig merge` numbers it. -->
