---
staged: true
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-rig-slow.md
source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it
status: staged
---
# bug-rig-slow: rig reads every handoff note and spec once, in one go

Source: the Windows hubnode, 2026-12-02 (staged as feedback-jig-2026-12-02-rig-slow-on-windows.md): "Rig is slow here. One run takes almost 2 minutes, and so does saving each judgment."

## Why
1. Why is rig slow? It starts git 2,123 times, and 158 of its 159 seconds go to git.
2. Why so many? For each handoff note, jig starts git to read it, and often again to ask if its commit is on trunk.
3. Why again and again? Five places ask for the same list of finished work, and each one rereads every note.

## Givens
- [seen] `rig` on jig 0.19.0 on Windows, with 182 notes: 159 seconds and 2,123 git starts (1,246 `show`, 836 `merge-base`, 41 others). 1,744 of them repeat an earlier one exactly. `rig --json` starts the same number.
- [seen] `rig --store-put` took 2 min 35 s, because it builds the whole rig picture first. Another test was running at the time, so the true time is likely a little lower.
- [seen] `completing_notes` runs five times in one `rig`, at 347 git starts each: from `scope_takers`, `entry_states`, `complete_specs`, and twice from `finished_specs`. The report names only the first two.
- [seen] Two more places reread the notes: `partial_specs` (199 git starts) and `_scope_takers` (136).
- [seen] `roadmap` and `roadmap show` are slow for the same reason: 850 git starts and about 70 seconds each.
- [seen] `finished_specs` on the index, which `merge` runs, starts git 687 times.
- [seen] The count grows with the notes: 20 notes give 302 git starts in `rig`.
- [seen] Specs do the same on a smaller scale: each waiting spec adds five git starts to `rig`. With the notes fixed, 30 waiting specs took `rig` from 62 git starts to 212, and to 14 seconds.
- [seen] Starting git once takes about 0.05 s on Windows.
- [assumed] A Mac makes the same calls, but each git starts faster. The fix doesn't depend on it.

## One layer up
- [seen] `records_at` already does this job the fast way: `blobs_at` reads hundreds of records through one `git cat-file --batch`. The notes never got that treatment.
- [seen] `partial_specs`, `completing_notes` and `job_note` each read every note with their own copy of the same loop.
- [seen] `_TAKERS` and `_FULL` remember answers under the branch's name, not its commit. Copying that for the notes gives an old answer: after a commit made in the same command, a list that should have grown by one did not.
- [seen] `waiting_specs` and `note_carrying` read notes from disk, so the notes do not slow them.

## Correction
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

## Done when
- [ ] The original symptom is gone. On the jig repo on Windows, with nothing else running, `rig` and `rig --store-put` each finish within 10 seconds. The handoff note shows both times.
- [ ] A new smoke section `rig_speed` shows the fix firing. It counts `"event":"start"` lines in a `GIT_TRACE2_EVENT` file: `rig`, `rig --json`, `rig --store-put` and `roadmap` each start git no more times with 200 notes than with 20. The section fails on the code before the fix.
- [ ] The same section runs `rig` with 3 waiting specs and with 30: git starts no more times with 30.
- [ ] The same section counts git starts inside `merge`: no more with 200 notes than with 20.
- [ ] `rig`, `rig --json` and `roadmap` print the same bytes before and after the fix on the jig repo. The handoff note shows the comparison.
- [ ] Smoke covers notes of these kinds, each read as before: partial; not landed; a short commit id; a short id in capitals; a branch name; a plain tag and an annotated tag; a commit that doesn't exist; CRLF line ends; a byte that isn't UTF-8; a file name with a space; an empty note; a note at the 0.17 path; a spec named by file name alone; and a spec no longer in the tree.
- [ ] Smoke: a note committed partway through one process is in the next answer that process gives.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass.

## Out of scope
- Keeping an answer between two commands. It could go stale, and one command is fast enough once the rereading stops.
- The git starts that don't grow with the notes or specs, such as repeated `rev-parse`. They are most of the last 5 seconds, but the 10 second target is met without touching them.
- Changing how `_TAKERS` and `_FULL` remember. No wrong answer from them was seen in a real command.

## Touches
- `plugin/templates/jig/jig.py`
- `tests/smoke.sh`

## Alternatives considered
- Remember `completing_notes`' answer and change nothing else. Rejected because 731 git starts remain and `rig` still takes 59 seconds. This reason is [seen]. The report expected about 380.
- Remember it under the branch's name, as `_TAKERS` does. Rejected because a commit made in the same command is missed. This reason is [seen].
- Match each note's commit against the start of every id in trunk's history, as the report suggests. Rejected because a branch name, a tag or an id in capitals would stop matching. This reason is [assumed], from reading the code.
- Call `git cat-file --batch-check` without `^{commit}`. Rejected because a note naming an annotated tag then reads as not landed. This reason is [seen].
- Make `--store-put` skip the rig picture. Rejected because it needs the item's state to refuse a bad judgment, and `rig` itself would stay slow. This reason is [seen].
- Save rig's state in a file between runs. Rejected because the file can go stale. This reason is [assumed].

## Decisions
- The owner, 2026-12-03: "build the two rig fixes as one job, then the update fix as its own".
- General? Yes. Every merged job leaves a note, notes are never deleted, and every repo's rig rereads all of them. So each repo gets slower as it grows, on any system; Windows only shows it first.
- A trial of this correction on a throwaway copy of the jig repo: `rig` went from 159 to 5 seconds and from 2,123 git starts to 62, and `--store-put` from 155 to 5 seconds. `roadmap` went from 76 to 3 seconds. `rig`, `rig --json` and `roadmap` printed the same bytes. 20 notes and 200 notes both gave 62 starts. `finished_specs` on the index went from 687 starts to 18. The trial's answers also matched on today's trunk, on the 0.18 and 0.15 releases (both with 0.17 paths) and on the index, with notes of most kinds listed under Done when. The trial did not include part 6, the specs.
- Interpreted: the 10 second target is the report's, not the owner's.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
