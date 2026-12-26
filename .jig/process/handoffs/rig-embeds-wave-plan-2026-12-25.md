# Handoff: rig-embeds-wave-plan

Commit: 4ba609a438e464a7f7ec24f0c10263d552f172a1
Date: 2026-12-25
Spec: .jig/project/specs/rig-embeds-wave-plan.md
Id: 01MANGK1F820JP1VC8GZRQ8S78
Deferred: none
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-6 at high

## Built
`/jig:rig` plans the first wave it lists with `jig wave plan` and draws that wave's block as the launch
card; every other wave keeps a plain block that points to `/jig:wave`. `/jig:wave` draws the same card
without rig's triage and starts the wave on a yes. The card, the start step, the partial wave and the rule
for `/jig:rig auto` are written only in `plugin/skills/wave/SKILL.md`. `jig.py` is unchanged.

## Done-when evidence
At 4ba609a4. Lines marked (read) are skill text, checked by the reviews.

- First wave planned and drawn as the card, the others plain with a pointer: `rig/SKILL.md` § 3 block 4 (read); smoke `wave plan: planning the first of two waves plans that one alone, and leaves jig rig --json and the stored judgments byte for byte as they were`: PASS.
- `jig rig --json` and `.git/jig/rig.json` unchanged by a plan run: the same smoke case, by `cmp`: PASS.
- "Start only some of them" described once, in `wave/SKILL.md` (Start a wave); rig points there (read).
- "Start wave" runs the start step; a plan that changed is shown again before the start (read).
- `/jig:rig auto` starts a wave with no findings, and proposes one that has some, naming them (read).
- `/jig:wave` plans the first wave or the scope named, draws the card, and says in one line that triage was skipped (read).
- Written only in the wave skill, and no longer than before: `rig/SKILL.md` went from 209 lines and 2708 words to 203 and 2611, its auto section from 10 lines and 156 words to 10 and 145. `rules-workflow.md` is untouched.
- The FEATURES row: sent to the hubnode, which added it.
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: rc 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh rig wave decide help`: 88 PASS, no FAIL, rc 0.

Sections run: rig, wave, decide, help. The complete suite was not run.

## Review
Round 1, review-work 84a53633...c60ab493: 1 blocking (the auto section of `rig/SKILL.md` ended longer than it began); taken: 3 should-fix, 3 optional; deferred: 0
Round 2, review-change c60ab493..5129ce81: 1 blocking (a re-wrapped line in `decide/SKILL.md` split a phrase the `decide` smoke section greps); taken: 0 should-fix, 0 optional; deferred: 0
Round 3, review-change 5129ce81..4ba609a4: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 0

## Fold-in
- [x] docs/commands.md — updated   (4 files)
- [x] docs/workflows.md — updated   (2 files)

## Shared files changed
- `plugin/skills/rig/SKILL.md`, `plugin/skills/wave/SKILL.md`: the job itself.
- `plugin/skills/decide/SKILL.md`: not in the spec's Touches; shared by the hubnode. Its description and lead said a card is drawn only for `/jig:decide` or `/jig:rig`, which `/jig:wave`'s card would contradict. They now name it, on the owner's call only.
- `plugin/skills/help/SKILL.md`: not in the spec's Touches; shared by the hubnode. One bullet said `/jig:wave` only plans.
- `tests/smoke.sh`: one case added in the `wave` section; no existing case changed.
- `CHANGELOG.md`: one line added under Unreleased.
- `docs/commands.md`, `docs/workflows.md` (common): what the two skills now do.

## Test by hand
In a repo with two waves, run `/jig:rig`: the first wave's block carries its plan, the second names
`/jig:wave <phase>/<scope>`. Run `/jig:wave`: one card, and the line saying triage was skipped. Neither
was run in a live session here.

## Left
Nothing.
