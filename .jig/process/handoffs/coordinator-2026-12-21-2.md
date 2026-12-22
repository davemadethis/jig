# Handoff: coordinator

Commit: 5f7e8e9e2326440a5638cbc349fa9959de9409bf
Date: 2026-12-21
Spec: .jig/project/specs/coordinator.md
Id: 01MA26XHVMQZ9CSRXCTAJH7CEB
Replaces: .jig/process/handoffs/coordinator-2026-12-21.md
Deferred: .jig/process/deferred/coordinator.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
A family's coordinator as a jig role.

- `/jig:coordinator` (new) runs at two levels in one coordinator repo. Its hubnode coordinates the coordinators and takes a change that crosses families; each subnode is one family's coordinator. It settles by the family's type: mono, a staged decisions item in the metarepo; poly, one-on-one with each member's hubnode; meso, the private head's hubnode alone. It then carries the settlement out, in one numbered sequence from each member's steps to a closing report.
- Each coordinator keeps only its last snapshot, `families/<family>/snapshot.md` (the hubnode's own: `families/snapshot.md`), rewritten before each message that sends a ruling, a request or a correction and at each stop, and reread after a compaction.
- `/jig:introduce` (new, owner-only) connects the sessions the owner tags. In the coordinator repo's hubnode it introduces a member's hubnode to its family's coordinator, starting that coordinator where none runs. Each side keeps the other's session id in `introductions.json` beside the repos list, and `jig repos` prints that path.
- The hubnode skill sends a change crossing a family's repos to its coordinator. The subnode skill, `rules-jobs.md` and `rules-workflow.md` state the coordinator as a subnode with no job that works in the trunk checkout, in its own folder.

Since the 2026-12-18 note: the spec's additions of 2026-12-21 (e0b2670d) at cbb26e17 and b471d6e1, the ten findings of round 5 at 9f16ca83, and a clean sync at 2d630c5a. Since the note this replaces (ed190a51): the sync with main at 5f7e8e9e, bringing homes, families, meta-para-shape, lighter-pinning and grant. Its hunks, each resolved keeping both sides:
- `docs/commands.md`, the `jig repos` line: main's (`head`, `members` or `publics`), with this job's clause on where `/jig:introduce` keeps introductions.
- `docs/workflows.md`, the Roles line: main's publisher (a private repo that exports, [Exports](#exports)), with this job's coordinator.
- `plugin/skills/hubnode/SKILL.md`: this job's "A family change", then main's "A grant".
- `plugin/skills/subnode/SKILL.md`: main's publisher wording in the role line, with this job's `/jig:coordinator`; this job's "The coordinator", then main's "A grant".
- `tests/smoke.sh`, in `staging` and `help`: the owner-only skill lists hold both `grant` and `introduce`; `help`'s message says twelve skills.

Beyond the hunks, the coordinator skill's "Under a grant" was rewritten to one statement at grant's homes: it points at `rules-workflow.md` (Grant) and `/jig:hubnode` (A grant) for the run card, acting on a grant, what is written on it and the return summary, and keeps only what is the coordinator's: its holder name is its place, `jig grant --status` runs in each member's checkout and `--review` in each covered repo, and it rules and merges through each member's hubnode. Its "never push" lives in Never alone. The stale ignored `plugin/templates/jig/__pycache__` was deleted.

## Done-when evidence
Sections named without a file are `plugin/skills/coordinator/SKILL.md`'s.

- What worked is kept (blind positions, one package, facts first, one reply each and two rounds, points tagged by what they rest on, product/project/process, the owner's words quoted and dated): Settling a change, steps 2-6.
- What was missing (each hubnode's rehearsal with hooks on, its questions to the owner in one turn, a point resting on an owner's question placed and left): Carrying it out, steps 4 and 5; Settling a change, step 6.
- Two levels, one role; finds its family through `jig repos` and `jig family`; never writes code, edits a member or owns a roadmap: the opening list, Your family, Never.
- By type, mono/poly/meso: How you work, by the family's type; docs/metarepos.md, Settlements.
- The folder holds only the snapshot, with the six things the spec lists, rewritten in place before each such message and at each stop, reread when the context opens with a summary, no repo state copied: Your folder, Your family.
- Carrying it out, not bounded by two rounds (steps and order, proposals checked against what was agreed, own instructions rehearsed, the rule cited for a line's form, what every request says, corrections, the closing report to the owner): Carrying it out, steps 1-8 and its last paragraph; a correction's snapshot-first is Your folder's rewrite rule.
- The hubnode's own snapshot, the commit a coordinator's stop message triggers, and one list when the owner asks what is open: the opening list, Your folder.
- Where standing instructions go: Your folder (`AGENTS.md` for every family, the snapshot for a topic on hold).
- Messages only introduced sessions and its own hubnode, no record, no `jig send`, never the owner's word but under a grant, one card per session it needs started: Messages.
- `/jig:introduce` exists, owner-only, tags not searched, ids per machine beside the repos list, one command tags every hubnode, starts a family's coordinator where none runs, an archived session ends it, no host tag named: `plugin/skills/introduce/SKILL.md`. The path: smoke `PASS  repos: the list says where introductions are kept, beside it`.
- Under a grant (`jig grant --status` in each member, the owner's line quoted, rules and merges through each hubnode, never pushes, the return summary): Under a grant, by its pointers to `rules-workflow.md` (Grant) and `/jig:hubnode` (A grant) for what is common to every holder; Never.
- The hubnode sends a cross-repo change to the coordinator, asks for `/jig:introduce`, or offers a card: `plugin/skills/hubnode/SKILL.md`, A family change.
- `docs/workflows.md`, Coordinators, describes the role; both FEATURES rows are in the trunk checkout's `marketing/FEATURES.md`, the hubnode's from this job's wording.
- `python3 .jig/jig.py queue -- sh -c '.jig/process/scripts/check.sh; bash tests/smoke.sh staging help repos grant'` on the staged resolution that 5f7e8e9e commits, unchanged: check exit 0; smoke exit 0, 200 PASS, 0 FAIL.
- Earlier: check exit 0 and `smoke staging help repos` 172 PASS, 0 FAIL at 9f16ca83.
- At 5f7e8e9e every section this spec names was run (staging, help, repos), and grant, which the resolution touched; none is left unrun. Not rerun: the sections main's five jobs changed, which their own gates ran and the gate's complete suite runs.
- Test sections run: staging, help, repos, grant. The skill text itself has no smoke case; the review rounds read it against the spec.

## Review
Round 1, review-work at 9ad21244: 2 blocking (B1 introduce not among the owner-only skills; B2 the FEATURES rows, the hubnode's) … taken: 4 should-fix (S3-S6), 2 optional (O7, O8); deferred: 1 (O9).
Round 2, review-change 9ad21244..ebe03f11: 0 blocking; earlier findings confirmed fixed … taken: 1 should-fix (S1, at 420b29df); deferred: 0.
Round 3, review-change ebe03f11..420b29df: 0 findings.
Round 4, review-change 420b29df..c2e77f5d, waived (docs-only, the hubnode read each line against the skill): docs/jobs.md, a family's coordinator as the one subnode with no job, working in the trunk checkout in its family's folder (plugin/skills/subnode/SKILL.md, The coordinator); docs/commands.md, `/jig:coordinator` beside `/jig:subnode` (plugin/skills/coordinator/SKILL.md, the opening list), and `jig repos` saying where `/jig:introduce` keeps introductions (jig.py `cmd_repos`'s `introductions:` line); plugin/skills/coordinator/SKILL.md, `/jig:decision-cards` → `/jig:decide` (the skill's new name on trunk). 0 blocking; deferred: 0.
Round 5, review-change c2e77f5d..b471d6e1: 0 blocking; taken: 7 should-fix (S1-S7), 3 optional (O1-O3), all at 9f16ca83; deferred: 0.
Round 6, review-change b471d6e1..2d630c5a: 0 blocking, 0 should-fix; round 5's ten confirmed fixed; taken: 0; deferred: 2 optional.
Round 7, review-change 2d630c5a..5f7e8e9e (the sync with main and its hand-resolved hunks): 0 blocking, 0 should-fix, 0 optional; taken: 0; deferred: 0. The deferred file stands at three rows: O9 (round 1) and the two round-6 optionals.

## Fold-in
- [x] docs/commands.md — updated: `/jig:introduce` under Across chats, `/jig:coordinator` beside `/jig:subnode`, and `jig repos` saying where introductions are kept   (6 files)
- [x] docs/data.md — no change because the one jig.py line prints a path in `jig repos` and touches no data format   (1 file)
- [x] docs/hooks.md — no change because no hook reads or writes the introductions file   (1 file)
- [x] docs/jobs.md — updated: a family's coordinator as the one subnode that works in the trunk checkout, in its folder   (3 files)
- [x] docs/metarepos.md — updated: Settlements, a mono family's settlement as a staged decisions item   (1 file)
- [x] docs/records.md — no change because no record, ledger or staged format changed   (1 file)
- [x] docs/workflows.md — updated: Coordinators (the role, carrying a settlement out, the snapshots, `/jig:introduce`), and the Roles line names the coordinator   (4 files)

## Shared files changed
- plugin/templates/jig/jig.py: `cmd_repos` prints `introductions: <dir>/introductions.json`, which the spec has `jig repos` print (Interpreted, accepted by the hubnode).
- tests/smoke.sh: the repos check for that line; `introduce` in the owner-only skill lists of `staging` and `help`.
- plugin/skills/hubnode/SKILL.md, plugin/skills/subnode/SKILL.md, plugin/skills/help/SKILL.md: the coordinator and /jig:introduce where the spec names them, and review findings S5 and B1.
- plugin/templates/jig/process/rules/rules-jobs.md, rules-workflow.md: one sentence each, the coordinator subnode exception (review S5).
- docs/workflows.md, docs/metarepos.md, docs/commands.md, docs/jobs.md: the role described, and the fold-in.
- plugin/templates/jig/process/rules/rules-docs.md is in the shares but untouched.

## Test by hand
In a scratch config, run `python3 .jig/jig.py repos` and see the `introductions:` line. In the Claude app, type `/jig:` and see `introduce` offered as a typed command; `/jig:coordinator` is a skill the model loads.

## Left
Nothing on this job: grant, which it builds after, has merged. The coordinator skill cites `rules-repos.md` and `rules-export.md`, which families brings, which are on trunk since families merged, and are cited as they stand.
