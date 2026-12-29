# Handoff: bug-optionals-at-retro

Commit: 0e1279e150ef08342cc223d9d3a259403894ea7c
Date: 2026-12-28
Spec: .jig/project/specs/bug-optionals-at-retro.md
Id: 01MAREYN1T3CFVKSJB7WKQV0T5
Deferred: none
Review: tier 2, effort 3
Ran: claude-opus-5-6 at medium

## Built

The rule and the retro skill now ask the owner in one message that names every deferred finding: a question per job for each should-fix still in the code, and any optional by which something private could get out, or work or data be lost; then one question for all the rest, answered by number, where one reason may let the others go.

## Done-when evidence

- `rules-release.md`, Retro: the last sentence is the spec's (`git diff main...0e1279e1`).
- The retro skill: steps 1 and 2 are the spec's text; step 4 lost its list of what the retro holds; the closing paragraph is unchanged (same diff).
- `grep -rn "group optionals\|optionals grouped" plugin docs`: prints nothing, exit 1.
- The symptom and the one reply: below.
- `python3 .jig/jig.py queue -- bash tests/smoke.sh decide`: every line PASS, "drafter, hubnode and retro ask once and draw no card on their own" among them.
- `CHANGELOG.md`: one line under Unreleased, Changed.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: exit 0.
- Sections run, on 0e1279e1: decide, rules, versioning (the ones whose cases read these two files), all PASS. The rest are the gate's.
- No existing test changed.

### Step 2's message, written for the two deferred files waiting now (unsent)

> Ten findings were left by the reviews of two jobs. Three questions.
>
> **links-report, still in the code**
> 1. `jig links` lists the roadmap scopes other repos wait on, but leaves one out while the scope has nothing in it. The wait itself is still printed and counted. I'd let it go. Stage a fix, or let it go?
>
> **moves-by-hand, where text could be lost**
> 2. When only part of a moved text lands in the other repo, the rules don't tell anyone there to cut the sender's deletion to match. The deletion is then free to start, and could remove text neither repo keeps; a second reader is the only catch. I'd stage a one-line fix to the rule. Stage it, or let it go?
>
> **Everything else: which do you want to keep, and why may the rest go?** I'd let all eight go.
>
> A small fix would settle these:
> 3. `jig open` crashes on an item split by a hand-written commit that names the item among its own pieces. Fix: skip an item already visited.
> 4. `jig rig` and `jig roadmap` show a wait on an item the other repo dropped like any other wait. Fix: print "cancelled" beside it, as `jig open` does.
> 5. The rules don't say that a wait written as a bare id clears when the item is cancelled in another repo of the family, while one naming the repo doesn't. Fix: one sentence.
> 6. The rules say an item split in another repo reads "under way" until its pieces end, not what it reads after. Fix: one clause.
> 7. No test covers `jig decision` on a replaced record whose successor moved to another repo; for a record already deleted, it doesn't name the new place, though the rules say it does. Fix: one test and one printed line.
>
> The rest, by job:
> - links-report
>   8. A repo whose checkout sits on an old branch can show one item in two repos, until it is back on trunk.
>   9. `jig links` starts git more often once one repo of a family waits on another: 51 to 66 times in one repo measured.
>   10. The spec of an earlier fix doesn't mention a phase whose checks are all ticked but which has an empty scope; the code handles it.

Ten numbered lines, ten rows: links-report 4 (1, 8, 9, 10), moves-by-hand 6 (2 to 7).
One question for the optionals (3 to 10), one per job for the rest (1; 2).
`small-fixes`' two rows on a password no longer wait: the v0.24.0 retro settled that file.

### One reply settles it

Example reply: "1 let it go, the wait is printed. 2 stage. Keep 3 and 7. The rest go: nobody has hit them."

The retro lines it yields (`<id>` is each staged file's):

- links-report, round 4, should-fix: a scope another repo waits on is missing from the list while it is empty — let go: the wait is printed
- moves-by-hand, round 4, optional: a half landed in part leaves the sender's deletion uncut — staged as <id>
- moves-by-hand, round 4, optional: `jig open` crashes on an item split into itself — staged as <id>
- moves-by-hand, round 3, optional: `jig decision` on a replaced record whose successor moved — staged as <id>
- moves-by-hand, round 2, optional: a wait on a dropped item shows like any other — let go: nobody has hit them
- moves-by-hand, round 2, optional: a bare id and a repo's id clear differently, unsaid — let go: nobody has hit them
- moves-by-hand, round 3, optional: what a split item reads after its pieces end — let go: nobody has hit them
- links-report, round 2, optional: an old branch shows one item in two repos — let go: nobody has hit them
- links-report, round 4, optional: `jig links` starts git more often — let go: nobody has hit them
- links-report, round 5, optional: a bug spec leaves out one phase shape — let go: nobody has hit them

Ten lines for ten findings; the two optionals kept by number, 3 and 7, are staged; nothing is left to ask.

## Review

Round 1, review-work main...0e1279e150ef: 0 blocking, 0 should-fix, 0 optional; taken: 0 should-fix, 0 optional; deferred: 0.

## Fold-in
- [x] docs/commands.md — no change because it says the retro settles the deferred findings with you, not how it asks   (1 file)
- [x] docs/records.md — no change because it says the retro settles each finding with you and deletes the file, which still holds   (2 files)

## Shared files changed

- `CHANGELOG.md`: the line the spec asks for.

## Test by hand

Nothing to click. Read the message above as the owner would: could you answer it in one reply?

## Left

Nothing.
