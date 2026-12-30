---
id: 01MANGK1ZR3RQBSMSH7RRZCGTR
target: jig
kind: spec
change: new
destination: .jig/project/specs/code-hunk-hash-validity.md
source: the owner / 2026-12-21
---
# code-hunk-hash-validity: an open job's entry carries a hash of its own change, and the models that built and reviewed it

Source:
- The owner, 2026-12-21: approved adopting a content-addressed rule from a multi-model wave design in which parallel jobs merge in sequence without each needing a new review when their own changes did not move, with the explicit limit that the hash skips only the re-review, never the re-check on the merged trunk.

Build after `check-records`
Build after `handoff-review-flow`
Build after `cross-flavor-interop`

## Intent

`handoff-review-flow` builds the rule that keeps a review while the job's own change is the same. What is left here is what other jig flavors read: where the `interop-v1` envelope exists, each open job's entry carries a hash of the job's own change and the names of the models that worked on it and reviewed it. They are labels. jig decides nothing by them.

## Givens

- `[seen]` No content hash of a change exists in jig today.
- `[seen]` The hash leaves out line numbers, so an added line moved to another function keeps the same hash. That is why no review is judged by it.
- `[seen]` `jig reviewed` records what a review ran on (`ran`) in `.git/jig/reviewed.log`.

## Decisions

- The owner, 2026-12-29, since this spec and `handoff-review-flow` both built the review rule, and this one's would miss a line moved to another function: "build the review rule in the handoff and review job, and shrink the later spec".
- `Interpreted:` **The hash.** `code_hunk_hash` is a SHA-256 over `git diff --unified=0 <merge-base of trunk and the commit> <commit>`, with the `index` lines and the `@@` line-number headers removed, so what remains is the changed file names and the added and removed lines. It is computed from the job's own change, never from trunk's, when the envelope is written. Nothing is stored.
- `Interpreted:` **The fields.** Where the `interop-v1` envelope exists (`cross-flavor-interop.md`), each entry of `open_jobs[]` may carry `code_hunk_hash` (string or null), the hash of the job's HEAD; and opaque `worker_model` and `reviewer_model` (string or null). `reviewer_model` is the `ran` text of the newest recorded review, `worker_model` the worker's settings text where a wave plan or the hubnode recorded one, else null. They are labels, never parsed. A flavor that does not compute a hash emits null, and a reader that does not know the keys ignores them. `cross-flavor-interop` builds the envelope, so this waits on it.

## Done when

- [ ] Where `interop-v1` exists, `open_jobs[]` carries `code_hunk_hash`, `worker_model` and `reviewer_model` as above (smoke, with the envelope present).
- [ ] The hash is the same before and after trunk adds lines above and below an unchanged hunk, and differs when one added or removed line changes (smoke).
- [ ] No review, gate, handoff or merge reads the hash.
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building.

## Out of scope

- When a review still counts, and what that never skips: `handoff-review-flow`.
- When a check is owed: `check-records`.
- Computing the hash for another flavor's jobs: each flavor emits its own, or null.
- A generated delta-review brief, and the hub-side commit helper: each is left out.

## Touches

- `plugin/templates/jig/jig.py`, through its modules (the `interop-v1` open-job entry where it exists)
- `marketing/FEATURES.md`, `docs/interoperability.md`
- `tests/` (the envelope's cases)

## Alternatives considered

- Judge a review by this hash, as this spec first said: rejected by the owner, 2026-12-29, quoted above. [seen]
- Drop the spec with the review rule gone: rejected, since the owner said to shrink it, and the labels are built nowhere else. [seen]

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
