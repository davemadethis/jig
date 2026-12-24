---
id: 01MAMQ9S3T83JG0RHY17A1BWPS
target: jig
kind: feature-request
change: new
destination: a fix in `tests/smoke.sh`, the `queue` section
source: the owner, jig hubnode session, 2026-12-24 (the v0.23.0 retro)
---

The owner, 2026-12-24, in the v0.23.0 retro: "stage one fix for both timed tests". The hubnode told the owner then that a staged fix is built after the release.

The retro card named two timed smoke cases that had failed under a busy queue and passed on rerun:

- `[seen]` `grant: an --until grant is live until its time, then ends with reason time`, from the trim job's review, round 1, optional. Commit 13edf9b2 had already fixed it before the retro: the case sets its time a day ahead and reads no clock. Nothing is left to do for it, so the fix below covers one case.
- `[seen]` `tokens: a run's block file holding 0 counts as no tokens`, in the `queue` section of `tests/smoke.sh`. It failed once in fix-triage's complete check (2706 PASS / 1 FAIL). The section passed three reruns of the same tree. The case writes `0` to the run's block file, then checks `jig queue`'s listing once, with no wait. The line just above it waits with `upto "$Jq queue | grep -q 'tokens 0'"`.
- `[assumed]` Under load, the listing can read before the queue has taken in the emptied block file.

`Interpreted:` The fix is the hubnode's proposal; the owner approved staging a fix, not its shape. The case waits with `upto`, as the line above it does, for `$Jq queue | grep -q 'endT1.*tokens 0  for'`, then asserts that same match, so the assertion is unchanged.
