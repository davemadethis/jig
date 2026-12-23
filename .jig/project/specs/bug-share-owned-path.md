---
id: 01MA26XHVJ82H72A02RT234JSM
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-share-owned-path.md
source: a repo on jig, 2026-12-14, issue 1: "A path in one job's `owns` can never be shared with a second job"
joined-from: 01MA2X5F0ZM4B1EXWAN5AXM29E
---
# bug-share-owned-path: `jig share` on the job that owns a path moves it to that job's shares, so a second job can share it

Source: a repo on jig, 2026-12-14, issue 1: "A path in one job's `owns` can never be shared with a second job"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-share-effort-foldin.md)

## Why
1. Why can't job B share `x.ts`? `cmd_share` refuses any path that matches another open job's `owns`.
2. Why doesn't the advice in the refusal work? It says "that job shares them first", but `jig share A x.ts` only appends to A's `shares` and leaves `x.ts` in A's `owns`, so B is still refused.
3. Why is there no way out? No command takes a path out of `owns`; the board is the hubnode's to change only through jig, so the job waits for A to merge.

## Givens
- [seen] `plugin/templates/jig/jig.py` `cmd_share`: `taken` lists each path matching another job's `owns`; it adds to the named job's `shares` and never touches `owns`. Its refusal: "these are another job's to change; that job shares them first, or they wait".
- [seen] `rules-jobs.md`: "Owns is narrow on purpose", set at `jig open`; R4 refuses another open job's `owns`.
- [assumed] The reporting repo ran an older `jig.py` (`16ba75730c06`, not in this repo's history); trunk's `cmd_share` has the same code.

## One layer up
- `owns` is set once at `jig open`, from the spec's Touches; which files a job needs alone shows only as it builds. The board's vocabulary can widen a job (`share`) but never narrow one.
- The refusal names the fix ("that job shares them first"); the correction makes that fix do what it says.

## Correction
A correction: `jig share A <path>` for a path A owns moves it from A's `owns` to A's `shares` and says so. Then `jig share B <path>` succeeds. A glob in `owns` that covers the path is not split: the refusal names the glob and says to share the whole glob or wait.

## Intent
The hubnode can turn a path one job owns into one it shares, so a second job may share it, with the command the refusal names.

## Done when
- [ ] On a scratch board with job A owning `x.ts`: `jig share A x.ts` prints that A now shares `x.ts` instead of owning it, and `jobs.json` lists `x.ts` under A's `shares` only (smoke).
- [ ] `jig share B x.ts` then succeeds (smoke).
- [ ] With A owning `src/**`, `jig share B src/x.ts` is refused naming `src/**` and `jig share A src/**` (smoke).
- [ ] The refusal for another job's `owns` names the working command, `jig share <owner> <path>`.
- [ ] `rules-jobs.md` (The board) and `docs/commands.md` say `share` on the owning job moves a path from `owns` to `shares`.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke section pass while building.

## Out of scope
- Committing the board after `share`: it prints the line to commit, as today.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_share`)
- `plugin/templates/jig/process/rules/rules-jobs.md` (The board)
- `docs/commands.md`
- `tests/smoke.sh` (the board or rules section that covers `share`)

## Alternatives considered
- A separate `jig release <job> <path>` — rejected because `release` names a jig command already, and the refusal's own advice already points at `share` — this reason is [seen].
- Splitting a glob in `owns` around the path — rejected because it rewrites the owner-approved claim into many paths nobody asked for: `glob_re` in `jig.py` has no negation, so a split lists every other file under the glob as it stands now, and a file added later falls out of the job's owns — this reason is [seen].

## Decisions
- None beyond the correction.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
