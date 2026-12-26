---
id: 01MAREYN1T3CFVKSJB7WKQV0T5
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-optionals-at-retro.md
source: /jig:fix, 2026-12-25, from a report by a repo on jig
joined-from: 01MARJ6XB8JVS8V58PBGJKNTYH
---
# bug-optionals-at-retro: the retro asks one question for the optional findings, naming each

Source: a repo on jig, 2026-12-25: "The owner is asked about every optional finding before a release, and lets almost all of them go"
Rests on: none

## Why
1. Why is the owner asked so much before a release? The rule has the retro ask in batches, one per job, and settle each finding by itself.
2. Why per job? Grouping the optionals is only allowed, only by job, and only before 1.0.0, so each retro picks its own form.
3. Why does that matter if most go? The form decides what the owner sees. A finding shown by name with a fix is mostly kept; one inside a count is let go.

## Givens
- [seen] The rule is `rules-release.md:81-82` ("The retro asks the owner in batches, and before 1.0.0 it may group optionals by job"); the retro skill's step 2 repeats it.
- [seen] The retros of 0.20.0 to 0.23.0 hold 98 lines on optionals not grouped by job (7, 12, 30 and 49), 92 let go and 6 staged (0, 0, 5 and 1), as reported. Six of the 92, all in 0.20.0, read "let go: fixed in fixes-0-20-0": the owner had them fixed. So the owner kept 12: 6 fixed and 6 staged.
- [seen] 0.20.0 also let go 367 optionals grouped by job. One ruling, "let every open optional go", settled the 226 still open.
- [seen] How each was asked, from the questions as put to the owner:
  - 0.20.0: six findings in one numbered list, "I'd let all six go". The owner answered by number: four to fix, and a question on two, then fixed as well. A later list of six: "Let all six go".
  - 0.21.0: twelve, all let go in one reply, two of them because a planned spec covered them. None kept.
  - 0.22.0: twelve blocks, one per job, "let go" recommended on every one. Six also offered a fix; the owner staged five of the six.
  - 0.23.0: seven blocks for sixteen jobs. One read "21 optionals, wording or by design", with most of the findings not named. Two offered to stage an optional; the owner staged one, as recommended.
- [seen] So of the 12 kept, 11 had first been recommended to go (6 in 0.20.0, 5 in 0.22.0), and each had been named to the owner. [assumed] One bare "let them all go?" would have lost them.
- [seen] Of the six staged, two are ways something private gets out (a database's address in an error, a private phrase split across lines). The other four are not: a config rewrite, a message, a skill's wording, a timed test. Better ranking would have caught two of six.
- [seen] Should-fix is another cause. The 60 are 49 let go and 11 staged (the report says 50 and 10). Of the 49, 32 were already fixed, or their code was gone or going. Of the 28 still live, 11 were staged.
- [seen] `jig release` needs no change: `retro_problems` checks that the retro names each deferred file, and nothing about a row. v0.23.0 was released with one reason repeated over many rows, each finding named.
- [seen] 20 deferred files wait, with 55 optionals in 19 of them and 17 should-fixes in 7.
- [seen] The owner, 2026-11-30, on staging a deferred should-fix by default: "I'd rather keep jobs moving and have fewer decisions at that time, leaving them batched for retro."

## One layer up
- Sibling: the milestone's workaround records, each asked by itself. They are few, and each is code that stays, so they stay as they are.
- The pattern exists: 0.20.0's numbered list, answered by number in one reply.

## Correction
A correction, in text: the rule and the skill's step say one question, and that it names every finding.

## Intent
Before a release the owner answers one question about the optional findings, from a list that names each, and no finding is let go that they weren't shown.

## Done when
- [ ] `rules-release.md`, Retro: its last sentence, "The retro asks the owner in batches, …", becomes: "It asks by job about each should-fix finding still in the code, and any optional by which something private could get out, or work or data be lost. All the rest go in one question that names each: the owner says which to stage, and one reason may let the others go."
- [ ] The retro skill's steps 1 and 2 become:
  > 1. Read each deferred file. An `[assumed]` reason you can convert now, convert before asking.
  > 2. Put every finding to the owner in one message, numbered, each in one plain line, asked once as `/jig:decide` says (Is it open?, Once asked), on a card only when the owner calls `/jig:decide`:
  >    - **Should-fix**: a question per job. An optional by which something private could get out, or work or data be lost, is asked here too.
  >    - **Optional**: one question for them all. First the ones a small fix would settle, each with that fix, whatever you recommend; then the rest, by job. A should-fix already fixed, or whose code is gone, goes here, with the commit. The owner answers by number which to keep, and why the rest go.
  >
  >    Each is **let go**, with the owner's reason, or **staged**, a file the owner places on the roadmap (`/jig:stage`). A finding the message didn't name is still open.
- [ ] To make room, step 4 loses its list of what the retro holds, which the template shows ("the files read, each finding's outcome, …"). The skill's closing paragraph, "never let a finding go, or keep a workaround, on your own reading", stays word for word.
- [ ] `grep -rn "group optionals\|optionals grouped" plugin docs` finds nothing.
- [ ] The symptom: the worker writes step 2's message for the deferred files waiting then, unsent, in the handoff's evidence. It holds one question for the optionals and at most one per job for the rest, its numbered lines equal the files' rows, and `small-fixes`' two rows on a password printed in an error, if they still wait, are among the should-fixes.
- [ ] One reply settles the list: under that message the worker writes an example reply that keeps two optionals by number and gives one reason for the rest, and the retro lines it yields: those two staged, every other let go with that reason, and nothing left to ask.
- [ ] The smoke section `decide` passes: it counts "on a card only when the owner calls `/jig:decide`" in this skill.
- [ ] `CHANGELOG.md`, Unreleased, Changed: one line.

## Out of scope
- How many optionals are recorded, or taken in a fix round: `handoff-review-flow` holds the owner's cap (2026-11-25: "you can take from zero up to as many optionals as there are should-fix"), and what it leaves still needs the owner's word.
- `jig release`, `retro_problems` and the retro template: they already take one reason over many rows.

## Touches
- `plugin/templates/jig/process/rules/rules-release.md`, Retro
- `plugin/skills/retro/SKILL.md`, Before a release
- `CHANGELOG.md`

## Open questions
Both answered. The owner, 2026-12-26: "release question: live should-fixes by job, everything else in one named list", and "no ban: ask me about possible leaks or losses at release". The first option of each, which this spec builds.

**1. What form does the retro's message take?** The owner's "leaving them batched for retro" doesn't say how many questions.
- **Two parts (recommended, as written above).** By job, the should-fixes still in the code; then one list of the rest, which also takes each should-fix since fixed or gone. It asks least while naming every finding. It costs one long list: 55 optionals wait now.
- **The list for optionals alone.** Every should-fix is asked by job, fixed or not. It asks more: 32 of the 49 let go were fixed, gone or going. The rule then says "each should-fix finding", and step 2 loses its sentence on those.
- **By job, as now.** Nothing here is built.

**2. Should the reviewer also be told never to rank a leak or a loss as optional, as the report asks?**
- **No (recommended, as written above).** The retro asks such a finding beside the should-fixes, whatever its rank. It costs no fix round. The skill already forbids both misrankings the report cites: a finding that "misses the spec" is blocking (the address row quotes the Done when line it breaks), and one touching "the property the diff exists to hold is never optional". The address row was deferred because "the fix round is spent", which a should-fix would have been too. Its cost: such a finding stays in the code until the retro, and is caught there only if the session writing the retro spots it among the optionals.
- **Yes.** One line in the reviewer skill's What counts, "A finding by which something private could get out, or work or data be lost, is at least should-fix, however unlikely", and a Done when item for it; the spec then builds after `moves-by-hand`, which shares that file. It gains a fix while the code is still open, when the round isn't spent. It would have raised six of the 98 (up to eleven on a loose reading) and two of the 55 waiting, each a possible fix round and review-change. The owner let four of those six go.

## Alternatives considered
- One question with counts by job, or "let them all go?" alone — rejected because the owner kept what was named and offered, against the recommendation — reason is [seen: 0.22.0's five]
- Ask nothing about optionals, or write no row for them — rejected because the owner kept 12 of the 98, and a finding goes only on their word — reason is [seen]
- Rank better and leave the asking — rejected because it reaches two of the six staged and none of the six fixed — reason is [seen]
- Ask the should-fixes in the one question too — rejected because the owner staged 11 of the 28 still live — reason is [seen]
- Have `jig release` count the retro's rows against the deferred files — rejected because it adds code for a slip that hasn't happened: the four retros settled all 530 rows of the files they deleted — reason is [seen]

## Decisions
- The owner's two answers are under Open questions.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
