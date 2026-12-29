---
id: 01MARFJDQMN5F575VC8P26S1CZ
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-rig-keys.md
source: /jig:fix, 2026-12-25, from section 2 of a report by a repo on jig
split-from: 01MARJ6XB9T7C7MZQF73KT9855
---
# bug-rig-keys: a stored rig judgment lasts until something it was made from changes

Source: a repo on jig, 2026-12-25: "Every board change voids every stored rig judgment"
Rests on: none

## Why
1. Why did a rig run judge 59 items again when no staged file had changed? Each stored judgment's key held the whole board, and the board had moved.
2. Why the whole board? `rig_key` hashes all of `board.jobs`, so a job's shares, state, `owns` and reserved numbers count.
3. Why was it keyed so? The board stood in for everything else a judgment might read. No spec or rule lists what each kind reads.

## Givens
`jig.py`, `rules-workflow.md` and the rig skill are the ones in `plugin/`, at 237162b7. "Tried" means in a throwaway repo with one staged file, one roadmap step and one No phase entry, each judged.
- [seen] `rig_key` (`jig.py:18896`) hashes the item's content and `json.dumps(board.jobs)`. Feedback reports alone are keyed on their text. `rules-workflow.md:242` and the rig skill (lines 18 and 185) promise the board key.
- [seen] Tried: `jig share`, then `jig mark <job> ready`, each turned all three judgments null.
- [seen] What each judgment reads, by the rig skill's step 1:
  - A staged file's call reads the file, the owner's words and the repo's facts. It reads no job. What carries the file or what it waits on (`taken`, `built`, `noted`, `waits_on`, `opens`) is computed on every run.
  - The next step's call reads its scope, the entry it names and the work in progress. This repo's stored one says "four jobs it builds after are still open".
  - A No phase entry's call reads "the doc or spec it names and the roadmap's scopes and phases".
  - `fixing` and `concluded` read the report, and are keyed so already.
- [seen] A second fault, the other way: the roadmap and the entry's text are in no key. Tried: the No phase doc was rewritten, then a scope it fits was added to the roadmap, and the old judgment replayed both times. Today the next share hides this.
- [seen] Tried with the report's own key, the item plus the open jobs' names and specs: a share and a mark kept all three judgments, and opening an unrelated job voided all three. The report says its board changed "only by shares, one merge and one ready mark", so that key would have voided its judgments too.
- [seen] Tried with the correction below: the share and the mark kept all three; an unrelated job opening voided only the next step's; the new scope voided the next step's and the No phase entry's; the rewritten doc voided only its own entry's.
- [seen] This repo's store holds an `open` call with no question, on a file that waits for another spec's report. Keyed on its text, it would replay after that report lands.
- [seen] Between 2026-12-15 and 2026-12-25, 140 of this repo's 205 board commits opened or closed no job; in the reporting repo, 196 of 268. The rest, several on most days, would still void everything under that key.
- [seen] One rig run on this repo took 17.6 s at load 43 (5.4 s of processor time), and `--store-put` computes the same picture.

## One layer up
Feedback reports met this first: `rig_key` drops the board for them, "or rig would start a second fix". A staged file is the same shape: its text is what was read, and the rest is computed.

## Correction
A judgment is keyed on what it was made from:
- **A staged file or a report:** its own text.
- **A No phase entry:** the entry, its file's text, and the roadmap this repo plans from.
- **The next step:** the same, and the open jobs' names and specs.

A staged file's call also reads the owner's words and the repo, which no key holds: an answer can land in a decision record another job merges. So a stored call, `open` or `ready`, is checked again when its question is about to be drawn or its spec written, not by judging every file after every merge.

## Intent
A rig run judges only items that are new or whose keyed sources changed, and asks or writes nothing from a stored call without checking that it still holds.

## Done when
- [ ] With a staged file judged, `jig share`, `jig mark <job> ready`, `jig open` of an unrelated job and that job leaving the board, each committed, leave its judgment readable by `--store-get` (smoke; replaces "a changed board voids a stored judgment"). Source: the report's symptom
- [ ] A share and a mark leave the next step's and a No phase entry's judgments set. A job opening voids the next step's alone (smoke). Source: Correction
- [ ] Adding a scope to the roadmap voids both. Changing a No phase doc's text voids that entry's judgment and leaves the next step's (smoke). Source: Givens, the second fault
- [ ] A changed staged file, and a changed report, still void their own judgment: the smoke cases that say so pass unchanged. Source: the owner, 2026-11-16, below
- [ ] `rules-workflow.md` (Workflow) gives the three keys above in place of "the item's content and the board", and "(keyed on the report alone, so opening a job doesn't start a second fix)" goes. Source: Correction
- [ ] The rig skill has no more words than before (`wc -w`), and says:
  - step 1: `judged` is null when there is none "or what it was made from changed since"
  - step 1, in place of "never judge it again in this run": before a stored call's question is drawn or its spec written, `/jig:rig auto` included, check that it still holds, and judge it again if not
  - step 1: a file that needs no answer from the owner is `ready`; one that only waits on an item its own text names (a staged file, a spec, `<repo>:<item id>`) gets that item, by its id, in its `after:` header before its call is stored, the run saying which file it changed and committing a tracked one on trunk, and its spec is neither offered nor written until that lands; a wait on anything else is a question to the owner, so the file is `open`
  - `/jig:rig auto` writes specs only from ready staged files whose `opens` is `now`, and Never names the added wait beside the cycle's edit
  - § 4: "Opening a job changes the board, and a changed board voids every stored judgment" and "The file changed, so the next run judges it again" go, with the closing words about seeing items move

  Source: Correction
- [ ] `python3 .jig/jig.py queue -- bash tests/smoke.sh rig` and `check` pass. Source: AGENTS.md

## Open questions
Answered. The owner, 2026-12-26: "rig: re-read a staged file only when the file changes". The first option, which this spec builds; it narrows the ruling of 2026-11-16.

**What should make rig read a staged file again?** The owner's to confirm, since it narrows a ruling. The first rig spec, since removed, has two lines from 2026-11-16. In the drafter's words: "rig stores its open/ready calls and recommendations and replays them until the item or board changes". As the owner's quote, turning down a marker in the file: "rig lets the model judge open vs ready each run". It settles who judges. Its "each run", read alone, asks for more judging than either option; the line above, of the same day, is what limits it.
- **Only a change to the file (recommended, and what this spec builds).** A run after a busy day reads only new and edited files. The cost: the picture can show a file as open or ready after an answer landed elsewhere, until its question is about to be asked or its spec written.
- **Also any job opening or closing** (the report's proposal). Each merge prompts a fresh look at every file. The cost: most days still void everything, and a rig run that starts one job judges every file twice. What would change: Correction's first line gives a staged file the open jobs' names and specs, and its last paragraph goes; the first Done when line keeps only the share and the mark; the rules line gives a staged file that key, and keeps the words about a report; the skill keeps § 4's sentence about opening a job and gains no check before asking or writing.

## Decisions
- The owner, 2026-12-26: "rig: re-read a staged file only when the file changes".
- Interpreted: a file that only waits on an item its own text names is `ready`, that item in its `after:` header, where jig computes the wait, and its judgment stored after that one edit; a wait on anything else is a question to the owner, so the file is `open`. Nothing re-reads an unchanged file (the hubnode, 2026-12-28).

## Out of scope
- Storing several judgments in one call, or a cheaper `--store-put`: after this, a run stores only what changed, so the cost is a few calls, not one per item.
- Keeping judgments across the update that brings this: every key changes once, so the first run after it judges everything.

## Touches
- `plugin/templates/jig/jig.py`: `rig_key` and its one caller, `rig_state`
- `plugin/templates/jig/process/rules/rules-workflow.md` (Workflow, the `jig rig` paragraph)
- `plugin/skills/rig/SKILL.md` (§ 1, § 4)
- `tests/smoke.sh`, `sec_rig`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- The item plus the open jobs' names and specs, for every kind (the report's): rejected because one unrelated job opening or merging still voids every staged file's judgment, as in the report's own case. This reason is [seen].
- The item alone, for every kind: rejected because a roadmap step is weighed against the roadmap and the open jobs, and its own text moves with neither. This reason is [seen].
- Add the decision records, or the specs a file names, to a staged file's key: rejected because the records change with most merges, and finding what a file names needs a parser. This reason is [assumed].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
