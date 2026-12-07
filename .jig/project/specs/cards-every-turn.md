# cards-every-turn

Source: the owner, 2026-12-07, in jig's hubnode session: "When the model finishes a turn and proposes paths forward or asks questions, I want that to happen through a visual button-based UI via jig when jig is installed. It should show all options in one panel, and each item should have an "elaborate", "hold", and "other" option such that the next turn shows each "elaborate" item with more context and background and shows a list of "held" items. The "other" option should allow the user to input a response into their own text box for that item. Each turn should show all three options even on previously elaborated or held items. An item that selects an answer or "other" is answered and can be left out of the next turn and instead can be acted on right away."

## Intent
In a repo on jig, every turn that ends by proposing paths forward or asking the owner anything ends with one decision card. Each item on it carries Elaborate, Hold and Other. Items answered are acted on at once, and items elaborated or held come back on the next card until the owner answers them.

## Done when
**When a card is drawn.**
- [ ] `/jig:decision-cards` covers any turn in a session talking to the owner that ends with paths forward or questions, not only the hubnode's decisions. Its description says so. A subnode's questions still go to the hubnode, never onto a card (smoke: the description and the skill's opening say it).
- [ ] `plugin/templates/AGENTS.md` has one Workflow line: a turn that ends with options or questions for the owner puts them as `/jig:decision-cards` says. `/jig:init` writes it, and `/jig:update` offers it to a repo whose AGENTS.md lacks it, as it offers the template's other lines (smoke: init writes the line; update's dry run in a repo without it lists it).

**The card.**
- [ ] All open items sit in one panel. Each item has its options as buttons, with one recommended, and three standing buttons: Elaborate, Hold and Other (smoke: the skill's card has the three on every block).
- [ ] Other opens a text box on that item. What the owner types there is the item's answer, `on <item>: <text>`, in the combined reply. Clicking Other again closes the box and clears its answer (smoke: the card's script holds a text input per block and builds that reply).
- [ ] An item answered by an option or by Other is left off the next card, and the session acts on it in that turn (smoke: the skill says so).
- [ ] An item the owner elaborated comes back on the next card first, with more context and background: what each option changes, what it costs, and what the owner's words already say. It keeps its options and all three standing buttons (smoke: the skill says so).
- [ ] Held items come back on every later card, under a `Held` heading. Each keeps its options and all three standing buttons, until the owner answers it (smoke: the skill says so).
- [ ] The card keeps today's rules: Is it open?, fill and never send, one Fill reply, and answers joined with `; and`.
- [ ] Where the host draws no card, the text form gives each item the same three standing answers, Other as `<n>: <your words>`, and the same Held list (smoke: the skill's text example shows them).
- [ ] The card's script parses: `node --check` on the script in the skill passes where node is installed, and the case says it skipped where node isn't (smoke).

**Every part.**
- [ ] `docs/commands.md`'s decision-cards line, `CHANGELOG.md` under Unreleased, and a `marketing/FEATURES.md` row (in the trunk checkout) say what changed.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.
- [ ] By hand, the owner's: in a jig repo in the Claude desktop app, a turn with three questions ends in one card. Elaborating one, holding one and answering one by Other gives a next card with the elaborated item first and the held one under Held. The Other answer has been acted on.

## Out of scope
- A file or command that stores held items: the conversation keeps them, and compaction keeps them as the AGENTS.md line on compacting says ("open decisions"). No new ledger.
- Cards in subnodes' conversations: a subnode's questions go to the hubnode, which carries them to the owner.
- Sending the reply for the owner: the card fills the reply box, and the owner sends it.

## Touches
- `plugin/skills/decision-cards/SKILL.md`
- `plugin/templates/AGENTS.md`
- `plugin/templates/jig/jig.py` (only if `update`'s AGENTS.md line offer needs the new line named)
- `tests/smoke.sh`
- `docs/commands.md`, `CHANGELOG.md`, `marketing/FEATURES.md`

## Alternatives considered
- A SessionStart hook line instead of an AGENTS.md line — rejected because the hook prints only where there is hubnode or subnode work, while AGENTS.md is loaded on every turn of every session in the repo [seen: `plugin/scripts/session-start.sh`'s header].
- A ledger of held items in `.git/jig/` — rejected because a need jig already handles uses that path as-is, and the conversation plus the compaction line keep them [seen: the owner's rule against new gates or ledgers].

## Decisions
- Interpreted: "when jig is installed" means a repo set up with jig: its AGENTS.md carries the line, so a session there follows the skill.
- Interpreted: Other's answer reads `on <item>: <text>`, like Elaborate's and Hold's, so the combined reply stays one line per item.
- Interpreted: an elaborated item leads the next card and held items close it, so the new context is read first.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
