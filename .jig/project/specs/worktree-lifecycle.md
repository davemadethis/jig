---
id: 01MA26XHW5T1HXE4G4W4HC8C3K
kind: spec
target: this
change: new
destination: .jig/project/specs/worktree-lifecycle.md
source: jig's hubnode session / 2026-12-14 (staged as worktree-lifecycle.md)
---
# Every worktree jig uses is made by a jig command, and the command that records its work removes it

Source: the owner, 2026-12-14, in jig's hubnode session: "why is it possible to skip the last step? if it were not possible, the problem wouldn't be there, that would be ideal. also if archiving required removing the worktree (and checking that its safe to remove) then that would've resolved it also, but it wouldn't have been the ideal solution."
Source: the owner, 2026-12-14, on the staged proposal (one rule for every worktree: review checkouts, batch and release checks, roles that commit nothing run as jobs, a safe removal, `jig status` listing the rest): "Yes, stage it".

## Intent
Every worktree jig uses is made by a jig command and removed by the command that records what was done in it, after checking that nothing in it is unlanded, so finishing a step and keeping its worktree is not possible, and `jig status` names any worktree under jig's folder that nothing owns.

Seen on trunk: a job's worktree (`jig open`, removed by `jig merge`'s `clean_up_job`) and a gate's checkout (`jig gate`, removed by `jig mark gated`'s `remove_gate_scratch`) already work this way. The hubnode makes every other worktree by hand, `git worktree add --detach .git/jig/worktrees/<role>-<name>`, as its skill's Every subnode paragraph, A batch, Release and Two machines say; nothing records them and nothing removes them.

## Done when
- [ ] **One maker.** `jig checkout review <job> [--at <commit>]` makes `.git/jig/worktrees/review-<job>`, detached at the job branch's tip or `--at`; `jig checkout check [<name>] [--at <ref>]` makes `check-<name>` (default name trunk, at trunk's tip; a scope's commit is fetched first, as the hubnode's Two machines step does by hand today); `jig checkout publish <tag>` makes `publisher-<tag>` at the tag. Each prints the path for the brief and replaces a clean checkout of the same name, refusing one that isn't clean as below (smoke `worktrees`).
- [ ] **Review.** `jig reviewed`, run in the job's worktree as today, records the commit the job's review checkout holds, not the worktree's HEAD, and removes the checkout. With no review checkout (working alone), it records HEAD as today (smoke `worktrees`, `workflow`).
- [ ] **Check.** `jig checked` run in a `check-<name>` checkout records its HEAD, then removes it, running git from the primary checkout. `--trace` records nothing and removes nothing. A `--needs check` answer (`jig send … --answers <id>`) removes the `check-<job>` checkout it was run in (smoke `worktrees`, `check_levels`, `inbox`).
- [ ] **Publish.** `jig pair check <tag>`, the publisher's last step, removes `publisher-<tag>` when it exits 0 (smoke `pairs`).
- [ ] **Draft jobs.** `jig open <name> --draft [--spec <input>] [--owns <input>…]` opens a job for a role that writes a spec and builds nothing: a spec from files, a merge of specs, `/jig:fix`'s grouping, a feedback group's investigator. Its session commits on the job's branch. `jig flows` prints a Draft flow, `spec | group | bug → read → merge`, merge on the owner's word, and `jig next` names it. `jig merge <name>` lands a draft job with no handoff note, gate or check, refusing one whose read `jig reviewed` hasn't recorded at its tip, and removes its worktree and branch as for any job. It refuses a draft branch that changes anything outside `.jig/project/specs/`, `.jig/project/staging/` and the job's `owns`, naming each path (smoke `worktrees`, `next`).
- [ ] **A draft's read.** Every spec drafted, from files in a draft job or from the owner's conversation on trunk, is read before it lands by a fresh session that has not seen the drafting: the reviewer, briefed for a draft. It gets the draft and its sources (the owner's messages verbatim and in order, the staged files or reports it came from) and reports, editing nothing: what the sources raise that the draft leaves out or understates; what the draft calls the owner's that the owner did not say, a quote not word for word included; what it adds or overstates, unmarked; what a cold reader could not act on; where it contradicts itself. The drafter fixes what it reports, the hubnode shows the owner its findings and the fixes, and `jig reviewed` records the read. The questions live once, in `/jig:reviewer` (A draft), and `/jig:stage`'s Second reader points there. A spec from the conversation is committed on trunk only once its read is shown (smoke `worktrees`, `next`).
- [ ] **Safety, one check.** Every removal above, and the gate's, goes through one check that refuses a checkout with a branch checked out, a merge in progress, a tracked change or an untracked file that isn't ignored, naming each file; ignored files go with it and are named, as `jig merge` names them for a job's worktree. Nothing calls `git worktree remove --force` without that check passing (smoke `worktrees`).
- [ ] **Names.** `jig open` refuses a job named `review-…`, `check-…` or `publisher-…`, as it refuses `gate-…` today (smoke `worktrees`).
- [ ] **Visibility.** `jig status` lists each worktree under `.git/jig/worktrees/` that isn't an open job's own: what it is for (a gate or review of an open job, a check, a publish) or `nobody's`, with what `git status --porcelain` shows in it. A gate or review checkout of a job no longer open counts as nobody's (smoke `worktrees`).
- [ ] **Update.** `jig update` treats `review-`, `check-` and `publisher-` checkouts as it treats a gate's: listed as scratch, removed by `--apply` when the check above passes, a refusal otherwise (smoke `update`).
- [ ] **Text.** The hubnode, subnode, drafter, investigator, reviewer, checker, fix, publisher, release and update skills, `rules-jobs.md` (Nodes), `rules-workflow.md` (Workflow's tables, The queue), `rules-inbox.md`, `rules-pairs.md`, `rules-metarepo.md` (M5) and `docs/jobs.md`, `docs/workflows.md`, `docs/commands.md` name the jig command in place of every hand `git worktree add`, and no text tells a session to remove a worktree by hand: `grep -rn "worktree add\|worktree remove" plugin/skills plugin/templates/jig/process docs` prints only lines that describe what jig runs or what a refusal says.
- [ ] `marketing/FEATURES.md` has the row; `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, and so do the smoke sections named above.

## Out of scope
- A host archiving a session removes nothing of jig's: the owner ruled it "not the ideal solution", and it ties jig to one host's feature.
- The coordinator: `coordinator` puts each family coordinator in its coordinator repo's trunk checkout, in its own folder, so it makes no worktree.
- The worktrees left on jig's trunk on 2026-12-14: removed by hand then, and any left now is listed by `jig status`, for the owner to remove by hand (no conversion code).
- Who records a review, a check or a merge, and when: `handoff-review-flow` and `check-records` change those steps later in 1.0.0; this spec moves only where the worktree is made and removed.

## Touches
Systems: the board and jobs (`jig open`, `jig merge`, `jig status`), review, check and gate, the inbox, pairs, update, and the rules and skills that brief each role. Process homes (`rules-docs.md`, Homes): the rule that a jig command makes and removes each worktree is enforced, so it lives in `jig.py` and the rules; how the hubnode briefs a role lives in the skills.
- `plugin/templates/jig/jig.py`: a new `cmd_checkout`; `cmd_open` (`--draft`, the reserved prefixes); `cmd_merge` and `clean_up_job` (the draft path); `cmd_reviewed`; `cmd_checked`; `cmd_send`'s `--answers`; `pair_check`; `gate_scratch_problem` and `remove_checkout` (one check for every checkout); `remove_gate_scratch`; `cmd_status`; `FLOWS` and `next_step`; M5; `worktree_refusals`; the argument parser.
- `plugin/templates/jig/process/rules/rules-jobs.md`, `rules-workflow.md`, `rules-inbox.md`, `rules-pairs.md`, `rules-metarepo.md`.
- `plugin/skills/hubnode/SKILL.md`, `subnode`, `drafter`, `investigator`, `reviewer`, `checker`, `fix`, `publisher`, `release`, `update`, `stage` (their `SKILL.md`; `reviewer`'s gains A draft, `stage`'s Second reader points to it).
- `tests/smoke.sh`: a new `worktrees` section; `workflow`, `next`, `check_levels`, `inbox`, `pairs`, `metarepo`, `update`.
- `docs/jobs.md`, `docs/workflows.md`, `docs/commands.md`, `marketing/FEATURES.md`.

Shared in its wave (1.0.0/quality-of-life): `jig.py` and `tests/smoke.sh` with `homes`, `bug-declared-not-guessed`, `bug-items-by-name` and `families`; `plugin/skills/hubnode/SKILL.md` and `drafter/SKILL.md` with `cards-every-turn` and `homes`; `subnode/SKILL.md` and `docs/commands.md` with `cards-every-turn`; `reviewer/SKILL.md`, `update/SKILL.md` and `rules-metarepo.md` with `homes`; `update/SKILL.md` with `bug-declared-not-guessed`; `marketing/FEATURES.md` with all of them. Later in 1.0.0 `handoff-review-flow`, `check-records` and `worker-chain` change `cmd_reviewed`, `cmd_checked`, `cmd_merge`, `jig next` and the same skills, and build on this.

## Alternatives considered
- Require removal when a host archives a session: rejected by the owner (Source) [seen].
- Keep hand-made worktrees and have `jig status` list them: it names the leftovers but leaves the step skippable, which the owner asked to make impossible [seen].
- `jig check` as the maker's name: taken, the old name of `jig rules` (`add_parser("check")`) [seen].
- Draft jobs through the whole Job flow (review, handoff, gate, check): a spec builds nothing for a code review or a test to judge; what it needs checked is the draft against its sources, which the read does [seen].
- Draft jobs with no check but the hubnode's read and the owner's word: rejected by the owner, 2026-12-18 (Decisions) [seen].

## Decisions
- Answered: every review runs in a review checkout `jig checkout review` makes, so the reviewer reads a commit that can't move while the worker goes on, and the review is recorded at the commit it read. The owner, 2026-12-18: "always in their own checkout".
- "Run as jobs" is a job with a lighter flow than Job's, and drafting checks itself. The owner, 2026-12-18, asked of the lighter flow: "does drafting already check itself? It should, whether thats called a review or not, it should specifically to double check what was drafted: check that the drafter didn't over or understate, quoted the owner correctly, etc". It did not: only `/jig:stage` had a second reader, for staged files.
- Interpreted: the check is `/jig:stage`'s second reader, reused for every draft: the reviewer role in a fresh session, its five questions moved to one home in `/jig:reviewer` and recorded with `jig reviewed`, so M5 and the one-review-per-session rule hold with no new record. The flow keeps no note, gate or check, since a spec builds nothing for a test to judge.
- Answered: "drafting" covers a spec the hubnode drafts from its own conversation too, read with the conversation's record as `/jig:stage` reads a batch, before its commit on trunk. The owner, 2026-12-18, on the added session per spec: "yes it is, but thats correct".
- Answered: "anything not landed" is what `git status --porcelain` shows, so the one check now refuses an untracked file that isn't ignored in a gate's checkout too, where today it goes as setup's. A setup that leaves such files is fixed by ignoring them; the refusal names each. The owner, 2026-12-18: "good".
- Interpreted: the publisher's checkout counts as a jig worktree under "one rule for every worktree", though the request's list doesn't name it, and `jig pair check` passing is the record that ends it.
- Interpreted: a stubnode's `--needs check` checkout is ended by the answer, `jig send --answers`, which is that check's record.
- Interpreted: a merge of specs still runs `jig item join` on trunk after `jig merge`, as the hubnode runs it after its copy today, since the roadmap is written on trunk only (R5).
- Interpreted: a merge finished by hand after conflicts ends with `jig merge --done`, right after its `git commit` and before anything else (a later commit makes it refuse): it removes the job's worktree and branch as a clean `jig merge` does, refusing a branch whose tip the merge doesn't hold, and `jig merge --number` and the conflict's refusal name it (smoke `worktrees`). The hubnode, 2026-12-18, at review: the hand-finished merge left them with no jig step to remove them.
- Interpreted: a draft merges only when the newest read at its tip records no blocking findings (smoke `worktrees`). The hubnode, 2026-12-18, at review.
- Interpreted: the Draft flow is `spec | group | bug ⇢ read → merge`: the read is always a fresh session, and ⇢ is the rules' mark for a new one. The hubnode, 2026-12-18: the reading stands.
- Interpreted: a draft's read is recorded at the branch's tip, once the drafter has fixed what it reported, not at the commit its review checkout holds, so `jig merge`'s read at the tip can pass after the fixes. The hubnode, 2026-12-18: the reading stands.
- Interpreted: the `--needs check` answer's removal is proved in smoke `stubnode`, where that flow is already tested, not `inbox`. The hubnode, 2026-12-18: the reading stands.
- Interpreted: `/jig:adopt`'s pruning of a predecessor tool's leftover worktrees stays a hand step: those worktrees aren't jig's, and adopt is outside Touches. The hubnode, 2026-12-18: the reading stands.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
