---
id: 01MANGK1ZR3RQBSMSH7RRZCGTR
target: jig
kind: spec
change: new
destination: .jig/project/specs/code-hunk-hash-validity.md
source: the owner / 2026-12-21
---
# code-hunk-hash-validity: a review stays valid across a trunk catch-up when the job's own change is byte-for-byte the same, judged by one content hash

Source:
- The owner, 2026-12-21: approved adopting a content-addressed rule from a multi-model wave design in which parallel jobs merge in sequence without each needing a new review when their own changes did not move, with the explicit limit that the hash skips only the re-review, never the re-check on the merged trunk.

Build after `check-records`
Build after `handoff-review-flow`

## Intent

A review is recorded against one commit. When a job catches up with trunk (`jig catch-up`, the job half of today's `jig sync`, renamed by `skills-point-only`), its commit changes even if the job's own change does not, and `jig` today covers only a few such cases by rule. Record a content hash of the job's own change with each review, and treat a review as still covering the job whenever the hash of the job's change now equals the hash recorded with the review. One invariant then replaces those special cases. It skips a re-review only: the check on what the job and trunk now make together still runs.

## Givens

- `[seen]` `jig reviewed` records the commit it ran on, plus tier, effort, `ran` and blocking count, in `review_marker(root)` and in the append-only `.git/jig/reviewed.log` (`plugin/templates/jig/jig.py:3872`, `:4056–4060`). `last_review(chain, kind)` (`jig.py:3914`) finds the newest full or change review on the job's first-parent chain (`job_chain`, `jig.py:3896`).
- `[seen]` Two rules already say a review needn't be new: "a clean `jig sync` of a reviewed commit hands off with" no new review (today's wording; `skills-point-only` renames that job half `jig catch-up`) (`rules-handoff.md:80`; `rules-workflow.md:173`), and deferred-file rows whose net change deletes no line. `handoff-review-flow.md` adds rules by file kind for paperwork edits.
- `[seen]` `jig gate` checks a job in a detached scratch checkout of its note's commit with trunk merged in, and `jig catch-up` is how a job takes trunk's changes (`rules-roadmap.md`, R5; `rules-jobs.md`, Keeping merges mechanical, "Append, never edit, shared prose").
- `[seen]` `check-records.md` makes a check record what ran, so a gate, a merge or a release asks only for what is owed.
- `[seen]` No content hash of a change exists in `jig.py` today.
- `[seen]` `AGENTS.md` requires a `marketing/FEATURES.md` row for each feature before the code lands.

## Decisions

- `Interpreted:` **The hash.** `Code-Hunk-Hash` is a SHA-256 over `git diff --unified=0 <merge-base of trunk and the commit> <commit>`, with the `index` lines and the `@@` line-number headers removed, so what remains is the changed file names and the added and removed lines. Moving a hunk down a file because trunk added lines above it leaves it unchanged. It is computed from the job's own change, never from trunk's.
- `Interpreted:` **Where it is kept.** `jig reviewed` adds the hash of the commit it records to the same record it already writes (the marker and the log). Nothing is committed, and no review recorded before this lands is invalidated: a record with no hash is judged as today.
- `Interpreted:` **What a matching hash skips.** If the Code-Hunk-Hash of HEAD equals the one recorded with the newest full review, or the newest review-change after it, on the job's chain, `jig next`, `jig handoff` and `jig gate` treat that review as covering HEAD, so the hubnode asks for no new review. This replaces the case-by-case reading in `rules-handoff.md:80` and `rules-workflow.md:173` with one rule that also covers a catch-up whose merge changed only what trunk brought. **The same job deletes those special cases** (the clean-`jig catch-up` rule and the deferred-file-rows rule, with their smoke cases) so the rule exists once and nothing is left that says it a second way.
- `Interpreted:` **What a matching hash never skips.** It does not skip the **re-check**. A matching hash proves the job's own lines are unchanged; it says nothing about code another job added to trunk that those lines call. So `jig gate` and the batch check still run on the job merged with current trunk, as they do now, and the check records `check-records.md` defines still decide whether one is owed. "No re-gate" is claimed only for the review.
- `Interpreted:` **No silent conflict resolution.** A catch-up whose merge conflicts is still the worker's to resolve by hand and is reviewed as a Sync is today (`rules-workflow.md`, Sync workflow). No step resolves a two-sided insertion conflict automatically, not even for append-only files: a resolution is a code change no hook judged.
- `Interpreted:` **Append-only shared files** (an index, a registry, a docs page that jobs only add lines to) keep the existing convention from `rules-jobs.md`: each job adds its lines in its own place so that two merges leave each job's hash unchanged. This spec adds no new rule for it; the hash is what makes the convention pay off.
- `Interpreted:` **Optional interop fields.** Where the `interop-v1` envelope exists (`cross-flavor-interop.md`), each entry of `open_jobs[]` may also carry `code_hunk_hash` (string or null), the hash of the job's HEAD; and opaque `worker_model` and `reviewer_model` (string or null). `reviewer_model` is the `ran` text of the newest recorded review, `worker_model` the worker's settings text where a wave plan or the hubnode recorded one, else null. They are labels, never parsed. A flavor that does not compute a hash emits null, and a reader that does not know the keys ignores them. Adding them waits on nothing: a repo with no `interop-v1` envelope has nothing to add them to.

## Done when

- [ ] `jig reviewed` records the Code-Hunk-Hash of the commit it records, in the marker and the log, and a record without one is read as before (smoke: a record from before and a record with a hash).
- [ ] A catch-up (`jig catch-up`) of a reviewed job whose own change is unchanged leaves the review covering HEAD, so `jig next` and `jig handoff` ask for no new review; a catch-up after any line of the job's own change moved or changed asks for one (smoke, both, including a hunk that only shifted position).
- [ ] The hash is the same before and after trunk adds lines above and below an unchanged hunk, and differs when one added or removed line changes (smoke).
- [ ] `jig gate` and the batch check still run on the merged tree when the hash matches, and a stock case where trunk changes what an unchanged hunk calls fails that check (smoke).
- [ ] A conflicted catch-up is never resolved by `jig`: the job stays in Sync (smoke).
- [ ] `rules-handoff.md` and `rules-workflow.md` state the one rule and say what it does not skip, replacing the cases it covers, and neither ends longer than it began (`rules-workflow.md` is already over `RULES_CAP`, which the trim work addresses).
- [ ] Where `interop-v1` exists, `open_jobs[]` carries `code_hunk_hash`, `worker_model` and `reviewer_model` as above (smoke, with the envelope present).
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `reviewed`, `handoff`, `catch-up` and `gate` smoke sections pass while building.

## Out of scope

- Resolving merge conflicts automatically, in any file.
- A generated delta-review brief, and the hub-side commit helper: each is left out.
- Changing what a review checks, the strikes rule, or the reviewer's fresh context.
- Skipping or caching the check on the merged tree: `check-records.md` owns when a check is owed.
- Computing the hash for another flavor's jobs: each flavor emits its own, or null.

## Touches

- `plugin/templates/jig/jig.py` (`cmd_reviewed`, `last_review` and its callers in `jig next`, `jig handoff`, `jig gate`; the `interop-v1` open-job entry where it exists)
- `plugin/templates/jig/process/rules/rules-handoff.md`, `rules-workflow.md`
- `marketing/FEATURES.md`, `docs/commands.md`
- `tests/smoke.sh` (`reviewed`, `handoff`, `catch-up`, `gate`)
- Shared with `check-records` and `handoff-review-flow`, which change the same commands: this builds after both.

## Alternatives considered

- `Interpreted:` **Key validity on the tree hash of the merged result.** Rejected: any trunk change alters the tree, so it would ask for a review after every catch-up, the cost this removes.
- `Interpreted:` **Skip the check too when the hash matches.** Rejected: an unchanged hunk can call code another job changed, so only the review can be skipped safely.
- `Interpreted:` **Resolve two-sided insertions automatically.** Rejected: it writes code no hook judged, and a wrong merge would keep a stale hash.
- `Interpreted:` **Keep the special cases and add none.** Rejected: each new kind of catch-up would need a rule of its own, and one invariant covers them.

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
