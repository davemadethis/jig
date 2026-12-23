---
id: 01MA26XHVJDM356ZFFD7SB21ZM
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-mark-gated-board.md
source: a repo on jig, 2026-12-14 (01MA26XHW35H986V4AC3JPFV8M), issue 2: "`jig mark <job> gated` leaves the board uncommitted, and `jig merge` refuses it". The owner, 2026-12-14, there: "that's a problem"
joined-from: 01MA26XHW35H986V4AC3JPFV8M
---
# bug-mark-gated-board: `jig mark <job> gated` commits its board change, so `jig merge` runs next with no hand step

Source: a repo on jig, 2026-12-14 (01MA26XHW35H986V4AC3JPFV8M), issue 2: "`jig mark <job> gated` leaves the board uncommitted, and `jig merge` refuses it". The owner, 2026-12-14, there: "that's a problem"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-trunk-records-gated-board-wrapped-invariants.md)

## Why
1. Why does `jig merge` refuse after `jig mark <job> gated`? `cmd_merge` dies on any tracked change: "commit or stash first". `mark` left `jobs.json` changed.
2. Why changed? `cmd_mark` ends in `board.save()`, which writes `jobs.json` and commits nothing.
3. Why did the hubnode miss it? Only the hubnode skill's Gating step 5 says "and commit `jobs.json`". `mark`'s output says only `<job>: gated`, while `jig share`, which also writes the board, prints "Commit jobs.json on main".

## Givens
- [seen] `plugin/templates/jig/jig.py` `cmd_mark` ends `board.jobs[name]["state"] = state; board.save(); print(f"{name}: {state}")`. `Board.save` writes `jobs.json` only, unstaged.
- [seen] `cmd_merge` refuses on `git status --porcelain --untracked-files=no`, after reading the working tree's board (`Board.load(root, working_tree=True)`), so it sees the gated state and then refuses the change that holds it.
- [seen] `plugin/skills/hubnode/SKILL.md`, Gating step 5: "`jig mark <name> gated` (…) and commit `jobs.json`". `rules-workflow.md` and `rules-handoff.md` say nothing of the commit.
- [seen] `jig staging resolve` commits on trunk itself ("committed as <sha>"), so a jig command committing its own board or staging change on trunk is an existing pattern.
- [assumed] The reporting repo ran 0.21.0's `jig.py` (`b4b470a4e01a` is v0.21.0's, and trunk's today), and its sessions skipped the skill's commit line four merges in a row.

## One layer up
- Sibling: `jig share` writes the board and prints the commit to make. `jig mark` to any state (`ready`, `parked`, `building`) has the same gap: the board is left changed with no word.
- Same shape, solved: `jig staging resolve` commits what it wrote on trunk, so nothing waits on a hand step.

## Correction
A correction: `jig mark`, run in the trunk checkout, commits `jobs.json` alone (`board: <job> <state>`), leaving any other change in the tree as it was. The skill's "and commit `jobs.json`" goes.

## Intent
After `jig mark <job> <state>` on trunk the board change is committed, so `jig merge <job>` runs next with nothing in between.

## Done when
- [ ] In a throwaway repo: open a job, hand it off, `jig gate`, the check, `jig checked` in the gate checkout, `jig mark <job> gated`, then `jig merge <job>`: it merges with no command in between (smoke).
- [ ] `jig mark <job> gated` makes one commit, `board: <job> gated`, holding only `jobs.json`; a file staged before it stays staged and out of that commit (smoke).
- [ ] `jig mark <job> ready` and `--batch` commit the same way (smoke).
- [ ] Off trunk's branch `jig mark` refuses, naming trunk, and writes nothing, as `jig share` does (smoke).
- [ ] The hubnode skill's Gating step 5 drops "and commit `jobs.json`"; `docs/commands.md` says `mark` commits.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.

## Out of scope
- `jig merge` accepting a dirty `jobs.json`: rejected below.
- `jig share`'s own commit: it prints the line to commit, and works; `bug-share-owned-path` changes what it does.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_mark`)
- `plugin/skills/hubnode/SKILL.md` (Gating)
- `docs/commands.md`
- `tests/smoke.sh` (the gate and merge sections)

## Alternatives considered
- `jig merge` accepts a tree whose only change is that job's entry in `jobs.json` — rejected because merge would then carry a board edit nobody committed into the merge commit, and any other `mark` still leaves the board dirty — this reason is [seen].
- Print "commit jobs.json" after `mark`, as `share` does — rejected because it keeps a hand step that four merges in a row missed, and the skill already says it — this reason is [seen].

## Decisions
- Interpreted: in a metarepo the subject is led by `BOARD: ` (`BOARD: board: <job> <state>`), through `item_subject` as jig's other trunk commits are, since M6 refuses `board: …` there. The hubnode accepted it at review.
- Interpreted: `mark` commits only `jobs.json`, with `git commit -- <jobs.json>`, so the hubnode's other work in the tree is never swept in.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
