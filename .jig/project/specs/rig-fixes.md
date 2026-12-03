# rig-fixes: rig is fast, and lists every spec nobody has built

Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-rig-slow.md)

Source: the Windows hubnode, 2026-12-02 (staged as feedback-jig-2026-12-02-rig-slow-on-windows.md): "Rig is slow here. One run takes almost 2 minutes, and so does saving each judgment."

Source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it (staged as bug-rig-hides-unbuilt-spec.md)

Source: jig's hubnode session on Windows / 2026-12-02 / the owner asked for it (staged as feedback-jig-2026-12-02-rig-hides-unbuilt-released-spec.md): "Rig doesn't list `hubnode-guardrails`. It skips any spec that was in the last release, even an unbuilt one."
Scope: 1.0.0/jig-fixes-from-pc

Kept separate from small-fixes: the owner, 2026-12-03: "fix both rig bugs now, as one job; and fix the three small bugs now, as one job".
Kept separate from hubnode-guardrails: the 1.0.0/build scope orders it.

## Intent
`jig rig` reads every handoff note and spec once, so it stays fast as a repo grows. A spec nobody has built is still offered after a release. One that was built with no note is easy to spot, and deleting it ends the question.

## Build order
1. The speed change first, in its own commit, with its "same bytes" comparison.
2. Then the listing change. It removes the tag test from `waiting_specs`, so the release tag only decides the new label. Read the tag's specs once for that, through the speed change's reader (its part 6).

## Why
### From bug-rig-slow
1. Why is rig slow? It starts git 2,123 times, and 158 of its 159 seconds go to git.
2. Why so many? For each handoff note, jig starts git to read it, and often again to ask if its commit is on trunk.
3. Why again and again? Five places ask for the same list of finished work, and each one rereads every note.

### From bug-rig-hides-unbuilt-spec
1. Why isn't it listed? `waiting_specs` drops every spec the newest release tag holds.
2. Why drop those? When that was written (v0.14.0), built specs stayed in the tree, some with no note. The tag hid them.
3. Why does that fail now? Since v0.16.0 a merge removes a built spec, so what a release still holds is mostly unbuilt.

## Givens
### From bug-rig-slow
- [seen] `rig` on jig 0.19.0 on Windows, with 182 notes: 159 seconds and 2,123 git starts (1,246 `show`, 836 `merge-base`, 41 others). 1,744 of them repeat an earlier one exactly. `rig --json` starts the same number.
- [seen] `rig --store-put` took 2 min 35 s, because it builds the whole rig picture first. Another test was running at the time, so the true time is likely a little lower.
- [seen] `completing_notes` runs five times in one `rig`, at 347 git starts each: from `scope_takers`, `entry_states`, `complete_specs`, and twice from `finished_specs`. The report names only the first two.
- [seen] Two more places reread the notes: `partial_specs` (199 git starts) and `_scope_takers` (136).
- [seen] `roadmap` and `roadmap show` are slow for the same reason: 850 git starts and about 70 seconds each.
- [seen] `finished_specs` on the index, which `merge` runs, starts git 687 times.
- [seen] The count grows with the notes: 20 notes give 302 git starts in `rig`.
- [seen] Specs do the same on a smaller scale: each waiting spec adds five git starts to `rig`. With the notes fixed, 30 waiting specs took `rig` from 62 git starts to 212, and to 14 seconds.
- [seen] Starting git once takes about 0.05 s on Windows.
- [seen] The same slowness on a Mac, 2026-12-03, with 182 notes and nothing in the queue: `jig rig` took 37.6 s and `jig roadmap` 15.2 s.

### From bug-rig-hides-unbuilt-spec
- [seen] On trunk at 7917a31, `jig rig` doesn't list `hubnode-guardrails`. No job is open, and no handoff note's `Spec:` line names it.
- [seen] v0.17.0, v0.17.1, v0.18.0 and v0.19.0 all hold that spec, at 0.17's path. `exists_at` reads that path too.
- [seen] Throwaway repo, the same spec before and after `git tag v0.1.0`: `jig rig` lists it before and not after.
- [seen] There, a new spec with the same Touches: `jig consolidate` says nothing overlaps, and `jig open` opens it. With the tag test removed, `consolidate` lists the pair and `open` refuses.
- [seen] v0.16.0 to v0.19.0 hold 10 different specs of this repo. At each tag no note named them. Two got a note later, `hubnode-guardrails` is still here, and the other seven were folded into the staged plan or dropped. The log shows none that was built and left with no note.
- [seen] Before that, this repo did have built specs with no note: 17, named by no note. On 2026-11-23 the owner had them checked and deleted ("Remove all 17").
- [seen] A plain spec's deletion commits with no refusal. A held one's is refused until `jig roadmap unhold`, and the hook says so.
- [seen] A finished spec whose note gives only its file name (`Spec: bare.md`) is listed both as ready to start and as finished. The tag hides that today; removing the tag test alone brings it back.
- [seen] The report says holding the spec in a scope wouldn't list it. It would: in a copy of this repo with the spec held in `1.0.0/build`, today's `jig rig` offers it as the next step. A No phase spec is offered too.
- [seen] The rule is written in `rules-jobs.md` (Overlapping specs), and the smoke asserts it (`sec_consolidate`: "a spec the newest release holds … isn't waiting").
- [assumed] How many built specs with no note other repos still hold. Not counted. The fix doesn't depend on it: each is shown once, labelled, and one deletion ends it.

## One layer up
### From bug-rig-slow
- [seen] `records_at` already does this job the fast way: `blobs_at` reads hundreds of records through one `git cat-file --batch`. The notes never got that treatment.
- [seen] `partial_specs`, `completing_notes` and `job_note` each read every note with their own copy of the same loop.
- [seen] `_TAKERS` and `_FULL` remember answers under the branch's name, not its commit. Copying that for the notes gives an old answer: after a commit made in the same command, a list that should have grown by one did not.
- [seen] `waiting_specs` and `note_carrying` read notes from disk, so the notes do not slow them.

### From bug-rig-hides-unbuilt-spec
- The roadmap (`entry_states`) asks whether a landed note finishes the spec, and never looks at the tag. So the same spec reads *waiting* there and is missing from `jig rig`.
- `finished_specs` uses the same test, through `note_for`, which takes a path or a bare file name. `waiting_specs` is the only reader that uses the tag, and the only one that takes the full path alone.
- Deleting is already how a built spec leaves: a merge and `jig rig --close` both do it. So an old built spec needs no new mark.

## Correction
### From bug-rig-slow
A correction: one reader of the notes replaces the three loops.

1. It reads every note through one `git cat-file --batch`, for a commit and for the index. Notes
   missing at today's path are read at their 0.17 path in a second batch. In "files" mode it
   keeps reading from disk.
2. It turns each note's `Commit:` into a full commit id with one `git cat-file --batch-check`,
   asking for `<commit>^{commit}`. Git then resolves short ids, capital letters, branch names and
   tags just as `merge-base` does today.
3. It asks git one question to learn which commits landed: `git rev-list --stdin` with those ids
   and `^<trunk>` (for the index, `^HEAD` and `^MERGE_HEAD`). An id the output lists has not landed.
4. It remembers the result for the length of one command, under the commit's full id and the
   checkout, never under the branch's name. It remembers nothing for the index or for files,
   which can change during a command.
5. `partial_specs`, `completing_notes`, `job_note` and `_scope_takers` all use it.
6. Specs get the same treatment: `_scope_takers` and `finished_specs` read them in one batch,
   remembered the same way, and `waiting_specs` asks once which specs the release tag holds,
   with the answer `exists_at` gives now.

The text must come out as `show_at` gives it now: bad bytes replaced, CRLF turned into LF, and
the ends trimmed. The calls pass `cwd_env(cwd)`, as `git()` does.

### From bug-rig-hides-unbuilt-spec
A correction: the tag test goes, because being in a release never showed that work was done. A spec waits until a note names it, a job takes it, or it is deleted. A spec the newest release holds says so where it is listed, so an old built one isn't started again by mistake.

## Done when
### From bug-rig-slow
- [ ] The original symptom is gone. On the jig repo on Windows, with nothing else running, `rig` and `rig --store-put` each finish within 10 seconds. The handoff note shows both times.
- [ ] A new smoke section `rig_speed` shows the fix firing. It counts `"event":"start"` lines in a `GIT_TRACE2_EVENT` file: `rig`, `rig --json`, `rig --store-put` and `roadmap` each start git no more times with 200 notes than with 20. The section fails on the code before the fix.
- [ ] The same section runs `rig` with 3 waiting specs and with 30: git starts no more times with 30.
- [ ] The same section counts git starts inside `merge`: no more with 200 notes than with 20.
- [ ] `rig`, `rig --json` and `roadmap` print the same bytes before and after the fix on the jig repo. The handoff note shows the comparison. Run this on the speed commit alone, before the listing change: the listing change alters `rig`'s output on purpose.
- [ ] Smoke covers notes of these kinds, each read as before: partial; not landed; a short commit id; a short id in capitals; a branch name; a plain tag and an annotated tag; a commit that doesn't exist; CRLF line ends; a byte that isn't UTF-8; a file name with a space; an empty note; a note at the 0.17 path; a spec named by file name alone; and a spec no longer in the tree.
- [ ] Smoke: a note committed partway through one process is in the next answer that process gives.
- [ ] The same fix shows on a Mac: the handoff note shows `jig rig` and `jig roadmap` before and after, beside 37.6 s and 15.2 s.

### From bug-rig-hides-unbuilt-spec
- [ ] Smoke: a spec with no note, then a release tag. `jig rig` lists it under Can start now, and `jig rig --json` has it as an item.
- [ ] Smoke: that spec and a new one with the same Touches: `jig consolidate` lists the pair, and `jig open` refuses the new one.
- [ ] Smoke: that spec's line in `jig rig` ends `in v0.1.0, and no handoff note names it: if it was built, delete it`. A spec newer than the release has no such words.
- [ ] Smoke: `group_refusal`'s text names the third answer, deleting a spec that was already built. After that deletion is committed, `jig open` opens the other spec.
- [ ] Smoke: a spec a landed note names, by path or by bare file name, isn't waiting, before and after a release. Nothing is both ready and finished.
- [ ] Smoke: a spec of an open job, a `Bug-for:` spec and a claim's or withdrawn move's spec still aren't listed after a release.
- [ ] The smoke case that asserts the old rule now asserts the new one. Later cases in its section don't count specs left from before the tag.
- [ ] The original symptom is gone: on the jig repo `jig rig` lists `hubnode-guardrails`, unless a job has taken it or it has closed.
- [ ] `rules-jobs.md` (Overlapping specs), `rules-workflow.md` (the ready spec) and the `waiting_specs` docstring say the new rule, with no mention of a release in what makes a spec wait.
- [ ] `plugin/skills/rig/SKILL.md` says the label is shown with the item, and the owner is asked whether it was built before it is opened.
- [ ] `jig rig` makes no more git calls per spec than before.
- [ ] `CHANGELOG.md` has a line under Unreleased, saying the first `jig rig` after the update may list old specs.

### From both
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass.

## Out of scope
### From bug-rig-slow
- Keeping an answer between two commands. It could go stale, and one command is fast enough once the rereading stops.
- The git starts that don't grow with the notes or specs, such as repeated `rev-parse`. They are most of the last 5 seconds, but the 10 second target is met without touching them.
- Changing how `_TAKERS` and `_FULL` remember. No wrong answer from them was seen in a real command.

### From bug-rig-hides-unbuilt-spec
- A mark that says "this old spec was built": deleting it already says so, and git keeps the text.
- A step in `jig update` that lists old specs: `jig rig` and `jig open` already name each one, when it matters.
- Holding `hubnode-guardrails` in `1.0.0/build`, or giving it a `Build after` line: this repo's plan, so the owner's word, and not needed for this fix.
- A spec whose only notes are partial and whose job has merged: `jig rig` doesn't list it, before or after this fix. `rules-workflow.md` calls it in flight on purpose, so changing it is the owner's question, not this bug.

## Touches
Systems: workflows (`rig`, `rig_speed`), jobs (`consolidate`, `open`, `merge`), records (`roadmap`). No system page states the old rule.
`rig_speed` is a new smoke section. The hubnode adds it to the workflows system's tests in `systems.json`, on trunk.
- `plugin/templates/jig/jig.py`: the notes' and specs' readers, `waiting_specs`, `group_refusal`, `rig_items` and rig's printed line
- `plugin/templates/jig/process/rules/rules-jobs.md`
- `plugin/templates/jig/process/rules/rules-workflow.md`
- `plugin/skills/rig/SKILL.md`
- `tests/smoke.sh`
- `CHANGELOG.md`

## Alternatives considered
### From bug-rig-slow
- Remember `completing_notes`' answer and change nothing else. Rejected because 731 git starts remain and `rig` still takes 59 seconds. This reason is [seen]. The report expected about 380.
- Remember it under the branch's name, as `_TAKERS` does. Rejected because a commit made in the same command is missed. This reason is [seen].
- Match each note's commit against the start of every id in trunk's history, as the report suggests. Rejected because a branch name, a tag or an id in capitals would stop matching. This reason is [assumed], from reading the code.
- Call `git cat-file --batch-check` without `^{commit}`. Rejected because a note naming an annotated tag then reads as not landed. This reason is [seen].
- Make `--store-put` skip the rig picture. Rejected because it needs the item's state to refuse a bad judgment, and `rig` itself would stay slow. This reason is [seen].
- Save rig's state in a file between runs. Rejected because the file can go stale. This reason is [assumed].

### From bug-rig-hides-unbuilt-spec
- The report's fix, a "built" mark plus a `jig update` step: rejected because deleting the spec does the same with nothing new to keep — this reason is [seen].
- Remove the tag test and nothing else: rejected because a finished spec named by its bare file name is then both ready and finished, and an old built spec looks like new work — this reason is [seen].
- Keep the tag test and exempt specs the roadmap holds: rejected because a spec no scope holds stays hidden, and `jig open` still misses its overlaps — this reason is [seen].
- List such specs as open questions, outside Can start now: rejected because most are plain unbuilt specs that can start, and `jig open` would need a second list — this reason is [seen] for the count, [assumed] for the second list.

## Decisions
### From bug-rig-slow
- The owner, 2026-12-03: "build the two rig fixes as one job, then the update fix as its own".
- General? Yes. Every merged job leaves a note, notes are never deleted, and every repo's rig rereads all of them. So each repo gets slower as it grows, on any system; Windows only shows it first.
- A trial of this correction on a throwaway copy of the jig repo: `rig` went from 159 to 5 seconds and from 2,123 git starts to 62, and `--store-put` from 155 to 5 seconds. `roadmap` went from 76 to 3 seconds. `rig`, `rig --json` and `roadmap` printed the same bytes. 20 notes and 200 notes both gave 62 starts. `finished_specs` on the index went from 687 starts to 18. The trial's answers also matched on today's trunk, on the 0.18 and 0.15 releases (both with 0.17 paths) and on the index, with notes of most kinds listed under Done when. The trial did not include part 6, the specs.
- Interpreted: the 10 second target is the report's, not the owner's.
- The owner, 2026-12-03: "fix both rig bugs now, as one job".

### From bug-rig-hides-unbuilt-spec
- The owner, 2026-12-03: "delete old built plans in every repo, as they show up".
- The owner, 2026-12-03: "build the two rig fixes as one job, then the update fix as its own".
- A built spec with no note is deleted, as the owner chose for this repo's 17 on 2026-11-23. Whether that is the rule for every repo is the owner's yes when this is proposed.
- The question just above is answered: "delete old built plans in every repo, as they show up" is the owner's yes.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
