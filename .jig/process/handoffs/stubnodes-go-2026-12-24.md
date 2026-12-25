# Handoff: stubnodes-go

Commit: 2cbb946fe65c2a9d54babd6dec7e7bf877297a82
Date: 2026-12-24
Spec: .jig/project/specs/stubnodes-go.md
Id: 01MAK8DXS97CWG12PV08CV358C
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
The stubnode role goes: its skill, the `stubnodes` config key, scope hand-off (`jig open --scope --node`), `jig take`, `jig pause`, `jig done-elsewhere`, `jig node`, `jig watch --once`, the node push and board rules, the merged-scope cleanup and close-out, the done-elsewhere reader, and `jig send`'s second-machine needs (take, gate, share, open, check) with `--file`, `--run`, `--at`, `--exit` and `--output`. What stays: `jig send hubnode` writes into the trunk checkout's inbox and pushes nothing; `jig watch` watches the inbox; `jig inbox` is unchanged; pararepo end messages keep `jig/messages/<repo>`; `jig checkout check --at` stays. A config holding `stubnodes` is refused at commit, naming the key, and `jig update` lists it with the hand step. `jig.py`: 24163 lines before, 23223 after.

## Done-when evidence
- `jig take`, `jig pause`, `jig done-elsewhere` unknown, `jig open` takes no `--scope`/`--node`, no rows in docs/commands.md: `smoke.sh inbox` PASS "inbox: take, pause, done-elsewhere and node are unknown commands, and open takes no --scope or --node" (matches `invalid choice` and `unrecognized arguments`); `grep -nE '^\| \`(take|pause|done-elsewhere|node)\` \||^\| \`open\` \| \`--(scope|node)\`' docs/commands.md` prints nothing (exit 1).
- No "stubnode" in `jig.py`, the rules or the skills, and `plugin/skills/stubnode/` gone: `grep -rni stubnode plugin/templates/jig/jig.py plugin/templates/jig/process/rules plugin/skills` prints one line, `plugin/templates/jig/jig.py:151:GONE_BOARD_KEYS = {"stubnodes": …}`, the refusal of the gone key (the spec's Interpreted line under this item); `ls plugin/skills/stubnode`: No such file or directory.
- A commit to a config holding `stubnodes` is refused, naming the key: `smoke.sh inbox` PASS "inbox: a commit to a config holding stubnodes is refused, naming the key" and "inbox: update lists the key with its hand step".
- `jig send`, `jig watch`, `jig inbox` as before: every assertion the inbox section made before the job is unchanged (its diff only adds lines), and `smoke.sh inbox` passes.
- The `stubnode` section is gone, and what it asserted about messaging that stays is in `inbox` (watcher blocks through `nothing`, wakes on a need naming the job, `inbox.sh` counts and uncounts an owner question, wake limit, off/on, second watcher, killed watcher, inbox check of node messages). Its remote-branch assertions moved to `merge_after_sync` (clean merge, merge by hand plus pre-push, already in main, the lease).
- `jig.py` line count: 24163 before (f2c373c1), 23223 after (2cbb946f).
- Sections run while building, through `jig queue`: inbox next rules workflow help decide slash_names worktrees worktree_setup merge_derived merge_after_sync update holds roadmap staging release close waiting families export grant designer (865 PASS, 1 FAIL, then fixed and the inbox rerun passed); inbox merge_after_sync (68 PASS); family_items items holds close roadmap pararepo grant (409 PASS); after the sync, release versioning (29 PASS). `check.sh` exit 0 at each step.

## Review
Round 1, review-work f2c373c1..157f7f21: 0 blocking; taken: 4 should-fix, 2 optional; deferred: 0. #6 (CHANGELOG `jig take`) needed no change: the hubnode ruled that line describes 0.23.0, which has it.
Round 2, review-change 157f7f21..ced25abb: 0 blocking; taken: 0; deferred: 0.
Round 3, review-change ced25abb..2cbb946f: no review, docs-only change waived by the owner. Its sentences, each with what it states:
- docs/workflows.md, Messages: "Where the host can't carry a subnode's message to the hubnode's session, a subnode's question for you goes through the repo: `jig send hubnode --needs owner` writes it into the trunk checkout's inbox." States `cmd_send` (jig.py, node messages: writes into `inbox_dir()`, pushes nothing) and plugin/skills/subnode/SKILL.md ("Where your host can't message the hubnode's session …").
- docs/workflows.md, Messages: "There the hubnode's skill keeps `jig watch` running in the background." States plugin/skills/hubnode/SKILL.md, The watcher ("Where the host can't carry a subnode's message to this session, keep one `jig watch` running …").
- docs/workflows.md, Messages: the rest of the paragraph (no model, exits on a need, five wakes) is unchanged and states `cmd_watch` and `--limit` default 5.
- README.md: the "Two machines" bullet is deleted; it described the removed role and linked the removed glossary entry and the removed docs/workflows.md section.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: the stubnode skill, `jig node`, `take`, `pause`, `done-elsewhere`, `open --scope/--node`, `watch --once` and send's check/open flags removed; send and watch rows say inbox   (7 files)
- [x] docs/data.md — no change because jig.py's data code is untouched (`node_dir`, which it reads, stays)   (1 file)
- [x] docs/hooks.md — updated: pre-push node rules, the stubnode clone line and `watch --once` at session start removed; the prompt hook runs `watch --owner` where a watcher has run   (3 files)
- [x] docs/jobs.md — updated: the `scope`/`node` and `paused`/`done_elsewhere` board rows removed   (4 files)
- [x] docs/metarepos.md — no change because its messaging text is the pararepo end messages on `jig/messages/<repo>`, which stay as they were   (2 files)
- [x] docs/records.md — no change because it names the inbox only as a folder, which is unchanged   (2 files)
- [x] docs/workflows.md — updated: the stubnode node row and Two machines section removed; Messages says where `jig send hubnode` and the watcher run   (6 files)

## Shared files changed
- plugin/templates/jig/jig.py: the cut itself.
- tests/smoke.sh: the stubnode section removed, its messaging assertions moved to inbox, its remote-branch ones to merge_after_sync.
- docs/commands.md: the removed commands' and flags' rows.
- CHANGELOG.md: one Breaking line under Unreleased, Removed.
- plugin/templates/jig/process/rules/rules-jobs.md, rules-handoff.md, rules-workflow.md: their stubnode text.
- plugin/skills/help, decide, checker: their stubnode lines.
- plugin/scripts/inbox.sh, session-start.sh: the stubnode branches.
- docs/workflows.md, glossary.md, jobs.md, hooks.md, README.md: their stubnode text.
- marketing/FEATURES.md: not touched; it doesn't exist in the repo.

## Test by hand
In a jig repo's job worktree, `python3 .jig/jig.py send hubnode --job <job> --needs owner "a question"`, with `jig watch` running in the trunk checkout: the watcher exits naming the job, and `jig inbox` shows the question. `jig take` prints argparse's invalid choice.

## Left
Nothing. The installed `.jig/` copy meets this at the next `/jig:update`.
