---
id: 01MA26XHVKQK2CNF34QY0XMZFX
kind: spec
target: this
change: new
destination: .jig/project/specs/cards-every-turn.md
source: the owner, 2026-12-07, in jig's hubnode session: "When the model finishes a turn and proposes paths forward or asks questions, I want that to happen through a visual button-based UI via jig when jig is installed. It should show all options in one panel, and each item should have an "elaborate", "hold", and "other" option such that the next turn shows each "elaborate" item with more context and background and shows a list of "held" items. The "other" option should allow the user to input a response into their own text box for that item. Each turn should show all three options even on previously elaborated or held items. An item that selects an answer or "other" is answered and can be left out of the next turn and instead can be acted on right away."
joined-from: 01MA2X4XJN7GF5X0JY1SX137JD
---
# cards-every-turn: decision cards as `/jig:decide`, drawn when the owner calls it

Source: the owner, 2026-12-07, in jig's hubnode session: "When the model finishes a turn and proposes paths forward or asks questions, I want that to happen through a visual button-based UI via jig when jig is installed. It should show all options in one panel, and each item should have an "elaborate", "hold", and "other" option such that the next turn shows each "elaborate" item with more context and background and shows a list of "held" items. The "other" option should allow the user to input a response into their own text box for that item. Each turn should show all three options even on previously elaborated or held items. An item that selects an answer or "other" is answered and can be left out of the next turn and instead can be acted on right away."

Source: the owner, 2026-12-09, in jig's hubnode session: "group decision cards when possible by scope, feature, etc as you see fit; order decision cards by what you think could start first to last; update the command from `/decision-cards` to `/decide`"

Source: the owner, 2026-12-09, in jig's hubnode session (jig-?feedback-2026-12-09-options-miss-named-choice): "decisions in claude's ui or decision cards often are poorly constructed, in this example the text basically says a or b and then offers a or c, it never offered c (it didn't have to, it's basically "none of the above" or "neither') but if it offered b then there should be a button for b. use decision cards and fix this problem within them"
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-options-miss-named-choice.md)

Source: the owner, 2026-12-10, in jig's hubnode session, on a card whose blocks each said What, Why it matters and Trade-offs, with the recommended option first and the realistic others beside it: "Great format on the review. I think there's a spec about updating decision cards, we should add this into it."

## Intent
A decision card is drawn only when the owner calls `/jig:decide`: it gathers every decision open for the owner, and the held ones, into one card. Between calls the hubnode asks as it does now. Each item on it carries Elaborate, Hold and Other. Items answered are acted on at once, and items elaborated or held come back on the next card until the owner answers them. Items are grouped by what they belong to and ordered by what could start first, and the skill is `/jig:decide`.

## Done when
**When a card is drawn.**
- [ ] `/jig:decide` draws a card only when the owner calls it, holding every decision open for the owner and every held item; no skill draws one on its own. Its description says so. A subnode's questions still go to the hubnode, never onto a card (smoke: the description and the skill's opening say it).

**The card.**
- [ ] All open items sit in one panel. Each item has its options as buttons, with one recommended, and three standing buttons: Elaborate, Hold and Other (smoke: the skill's card has the three on every block).
- [ ] Each block's context is three labelled parts: **What** (the choice, in the owner's quoted words where they exist), **Why it matters** (what it changes or blocks), and **Trade-offs** (what each option gains and costs). The recommended option comes first, and the others are the realistic alternatives, each a reply that reads on its own (smoke: the skill's card renders the three labels on every block).
- [ ] Other opens a text box on that item. What the owner types there is the item's answer, `on <item>: <text>`, in the combined reply. Clicking Other again closes the box and clears its answer (smoke: the card's script holds a text input per block and builds that reply).
- [ ] An item answered by an option or by Other is left off the next card, and the session acts on it in that turn (smoke: the skill says so).
- [ ] An item the owner elaborated comes back on the next card first, with more context and background: what each option changes, what it costs, and what the owner's words already say. It keeps its options and all three standing buttons (smoke: the skill says so).
- [ ] Held items come back on every later card, under a `Held` heading. Each keeps its options and all three standing buttons, until the owner answers it (smoke: the skill says so).
- [ ] The card keeps today's rules: Is it open?, fill and never send, one Fill reply, and answers joined with `; and`.
- [ ] Every choice a block's name or context names gets an option of its own, and a block names no choice it doesn't offer (smoke: the skill says so, with the item-ids example as before and after).
- [ ] "Not now" and "neither" get no option of their own, since Hold and Other answer them (smoke: the skill says so).
- [ ] A decision put on a card is not asked again in the host's own end-of-turn question box; a turn that draws a card ends with it (smoke: the skill and the hubnode skill say so).
- [ ] Where the host draws no card, the text form gives each item the same three standing answers, Other as `<n>: <your words>`, and the same Held list (smoke: the skill's text example shows them).

**Grouped and ordered.**
- [ ] When a card holds items from more than one roadmap scope, feature, job or repo, it groups them under a heading per group, and the skill names what it groups by: the roadmap scope first, then the glossary feature, then the job, then the repo. An item that belongs to none goes in a last `Other` group. A card whose items all share one group, or that holds a single item, draws no headings (smoke: the skill says so, and the card's script draws a heading per group).
- [ ] Groups, and the items inside each group, are ordered by what could start first: an item that nothing waits on, or that unblocks others, comes before one that waits on another item, a job's `after`, or a roadmap `after`. Ties keep the order the session listed them in. The skill says how to read that order (`jig next`, `jig status`, the roadmap) and the card's script keeps the order it is given (smoke: the skill says so).
- [ ] Elaborated items still lead their own group, and the Held heading still closes the card, its items grouped and ordered the same way (smoke: the skill says so).
- [ ] The text form numbers items across the whole card, in the same groups and order (smoke: the skill's text example shows two groups).

**The command.**
- [ ] The skill is `/jig:decide`: `plugin/skills/decision-cards/` moves to `plugin/skills/decide/`, its `name:` is `decide`, and every `/jig:decision-cards` in `plugin/`, `docs/`, `tests/smoke.sh`, `CHANGELOG.md`, `marketing/FEATURES.md` and `.jig/process/systems.json` reads `/jig:decide`. Old handoffs and retros keep their words (smoke: `grep -r 'decision-cards' plugin docs` finds nothing, and `claude plugin validate ./plugin` passes).
- [ ] The cards themselves are still called decision cards in prose; only the command changes.

**Every part.**
- [ ] `docs/commands.md`'s decision-cards line, `CHANGELOG.md` under Unreleased, and a `marketing/FEATURES.md` row (in the trunk checkout) say what changed.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass while building.
- [ ] By hand, the owner's: in a jig repo in the Claude desktop app, `/jig:decide` called with three questions draws one card. Elaborating one, holding one and answering one by Other gives a next card with the elaborated item first and the held one under Held. The Other answer has been acted on.

## Out of scope
- A file or command that stores held items: the conversation keeps them, and compaction keeps them as the AGENTS.md line on compacting says ("open decisions"). No new ledger.
- Cards in subnodes' conversations: a subnode's questions go to the hubnode, which carries them to the owner.
- Sending the reply for the owner: the card fills the reply box, and the owner sends it.
- A card drawn on its own at the end of every turn, and an `AGENTS.md` line asking for one: the owner, 2026-12-11, "dont do them automatically every turn".

## Touches
- `plugin/skills/decision-cards/SKILL.md`, moved to `plugin/skills/decide/SKILL.md`
- every skill that names `/jig:decision-cards`: `plugin/skills/drafter/SKILL.md`, `hubnode`, `release`, `retro`, `rig`, `send`, `stage`, `stubnode`
- `.jig/process/systems.json` (the skill's path)
- `plugin/skills/hubnode/SKILL.md` (no question box after a card)
- `tests/smoke.sh`
- `docs/commands.md`, `CHANGELOG.md`, `marketing/FEATURES.md`

## Alternatives considered
- A ledger of held items in `.git/jig/` — rejected because a need jig already handles uses that path as-is, and the conversation plus the compaction line keep them [seen: the owner's rule against new gates or ledgers].

## Decisions
- The owner, 2026-12-15: "I dont want it to run every turn, only when I call it, but the rest holds including bringing back held on the next card". A card is drawn only on `/jig:decide`, and held items come back on the next card drawn.
- The owner, 2026-12-11: "update the cards and the command to /jig:decide, but dont do them automatically every turn." Cards are drawn for the hubnode's decisions and whenever someone calls `/jig:decide`; the every-turn coverage, the AGENTS.md line and the any-session scope of the 2026-12-07 request are out.
- Interpreted: Other's answer reads `on <item>: <text>`, like Elaborate's and Hold's, so the combined reply stays one line per item.
- Interpreted: an elaborated item leads the next card and held items close it, so the new context is read first.
- Interpreted: "/decide" is `/jig:decide`, since every jig skill is called with the plugin's prefix.
- Interpreted: grouping goes scope, then feature, then job, then repo, the first that splits the card's items, so a card isn't nested more than one level deep.
- Interpreted: "could start first" means nothing it depends on is still open: the session reads that from `jig next`, `jig status` and the roadmap's `after`, and puts a ruling that unblocks other work before the work it unblocks.
- Interpreted: the old name gets no alias. Docs describe the current version only, and the release notes say the command was renamed.
- The owner, 2026-12-09: "if it offered b then there should be a button for b. use decision cards and fix this problem within them". The three card rules from that report are in Done when; its smoke is on the skill's text, and a by-hand check is the owner's.


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
