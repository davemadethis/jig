---
id: 01MA26XHVKQK2CNF34QY0XMZFX
kind: spec
target: this
change: new
destination: .jig/project/specs/cards-every-turn.md
source: the owner, 2026-12-07, in jig's hubnode session: "When the model finishes a turn and proposes paths forward or asks questions, I want that to happen through a visual button-based UI via jig when jig is installed. It should show all options in one panel, and each item should have an "elaborate", "hold", and "other" option such that the next turn shows each "elaborate" item with more context and background and shows a list of "held" items. The "other" option should allow the user to input a response into their own text box for that item. Each turn should show all three options even on previously elaborated or held items. An item that selects an answer or "other" is answered and can be left out of the next turn and instead can be acted on right away."
joined-from: 01MA26XHW3EH00D6NQRG6NH69X
---
# cards-every-turn: decision cards as `/jig:decide`, drawn when the owner calls it, and every question asked once and only when it is one

Source: the owner, 2026-12-07, in jig's hubnode session: "When the model finishes a turn and proposes paths forward or asks questions, I want that to happen through a visual button-based UI via jig when jig is installed. It should show all options in one panel, and each item should have an "elaborate", "hold", and "other" option such that the next turn shows each "elaborate" item with more context and background and shows a list of "held" items. The "other" option should allow the user to input a response into their own text box for that item. Each turn should show all three options even on previously elaborated or held items. An item that selects an answer or "other" is answered and can be left out of the next turn and instead can be acted on right away."

Source: the owner, 2026-12-09, in jig's hubnode session: "group decision cards when possible by scope, feature, etc as you see fit; order decision cards by what you think could start first to last; update the command from `/decision-cards` to `/decide`"

Source: the owner, 2026-12-09, in jig's hubnode session (jig-?feedback-2026-12-09-options-miss-named-choice): "decisions in claude's ui or decision cards often are poorly constructed, in this example the text basically says a or b and then offers a or c, it never offered c (it didn't have to, it's basically "none of the above" or "neither') but if it offered b then there should be a button for b. use decision cards and fix this problem within them"
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-options-miss-named-choice.md)

Source: the owner, 2026-12-10, in jig's hubnode session, on a card whose blocks each said What, Why it matters and Trade-offs, with the recommended option first and the realistic others beside it: "Great format on the review. I think there's a spec about updating decision cards, we should add this into it."

Source: a repo on jig / 2026-12-15 (staged as feedback-2026-12-15-open-questions-asked-every-turn.md): "The hubnode re-asks open questions every turn". The owner, 2026-12-15, to that repo's hubnode: "why do you repeat this every turn, is that jig or claude programming?"; of a worker's reading put to them to confirm: "you've given me nothing to confirm here, considered settled unless you raise a real question"; of a needless overlap question: "whyd you even ask lmao"; and: "What I'd really prefer is a short summary of each turn and only adding new information or a new line. So if there were 3 questions open before, just print the 4th when it comes up. 9/10 I'm gonna ask for decision cards when I'm ready anyway so it's kind of moot."
Source: a repo on jig / 2026-11-25 (staged as feedback-2026-11-25-doc-edit-regate.md), issue 5: "The hubnode took the costliest path without weighing it or asking". That report is joined into `handoff-review-flow`, which carries its merge-refusal instance; this spec carries the rule it is an instance of.


Source: the owner, 2026-12-18, in jig's hubnode session: "for decide, take the form of explaining context better by starting with *what* the thing is we're talking about *why* it needs a decision, and *how* you recommend proceeding. Options still include your choices plus Elaborate, Hold, and Other (input field). Group decisions by content, scope, feature, etc whatever makes sense that turn. Do not ask questions you haven't already tried to answer from my words, decisions, and other reliable sources. Only present questions which were not resolvable or which could go in multiple directions. Rely more on newer rulings and decisions that old ones, because old ones go stale."
## Why
1. Why did the owner see the same questions every turn? The hubnode ended each message by listing every unanswered question again beside the new report. [seen: the report]
2. Why? Nothing in jig gives a question a state after it is asked, and hubnode step 2 says to "Report the same list again after each step"; the hubnode carried that over to questions. [seen]
3. Why were readings with one answer asked at all? Is it open? drops what the owner's words or the repo answer, not a question with one realistic option, and subnodes send every reading with its "alternative". [seen]

Root: jig defines when a question is open, but not that a decision exists only once it has two realistic options, nor what an asked question is until it is answered. The symptoms reported (re-asking, asking one-answer readings, options that miss the named choice, the costliest route taken unasked) are one gap: the options are not written first, and an asked question has no lifecycle.

## Givens
- [seen] `plugin/skills/hubnode/SKILL.md:27-30`, step 2: "Report the same list again after each step: one you took, or one a subnode finished or stopped on."
- [seen] This spec's Intent before this amendment: "Between calls the hubnode asks as it does now." Nothing in it says how a question asked between calls behaves until answered.
- [seen] `plugin/skills/decision-cards/SKILL.md`, Is it open?: a question is dropped when the owner's words or the repo answer it, or its answer "changes nothing built or checked". Nothing drops a question that has only one realistic answer.
- [seen] `plugin/skills/subnode/SKILL.md:40-41`: a question only the owner can answer goes to the hubnode "with your reading and the alternative you rejected", with no test that the alternative is realistic.
- [seen] `plugin/skills/drafter/SKILL.md`, step 7, already holds the rule for its own questions: a gap nothing answers becomes an `Interpreted:` line, and only "a choice … whose options build different things" goes to the owner.
- [seen] `plugin/skills/rig/SKILL.md:138`: "Every block has "not now". It is an answer: the item stays as it is and comes back next run." Line 116 gives the wave block a "not now" option. This spec's Done when already says "not now" gets no option of its own, since Hold answers it; rig is the sibling that still adds one.
- [seen] `plugin/templates/AGENTS.md:52`: "When compacting, preserve: … open decisions." The conversation already keeps the open set.
- [seen] `.jig/project/specs/handoff-review-flow.md`, The merge refusal: the hubnode skill says to put the routes to the owner with their costs and never start a sync or complete check on its own judgment. That covers one refusal, not route choices in general.
- [assumed] Hosts that ask each turn to end with a question (Remote Control was named in the report) push a session to re-ask; the report saw it in one repo. The fix doesn't depend on it: jig's own step 2 wording is enough to cause it.

## One layer up
- Every path that brings a question to the owner (subnode to hubnode, the hubnode's Rulings, the drafter's step 7, rig's blocks, the stubnode) already checks it with decision-cards' Is it open?. One rule there reaches all of them; the drafter's step 7 is the pattern it generalizes.
- rig already gives a question a lifecycle per run ("comes back next run"), and this spec gives held items one per card. Questions asked between cards have none: that is the gap, not a missing store.
- No ledger: the conversation and the compaction line hold the open set, as this spec's Out of scope already says for held items.

## Correction
A correction in the rules that produce the questions, not a filter on what the hubnode prints:
- A decision is written options first. It is open only when it has at least two realistic options that build, check or cost different things. One realistic option is a ruling, written as `Interpreted:`, never a question.
- When routes reach the same end at different costs, the cheapest one the rules allow is that one option: taken, not asked. A costlier route is a decision, each option with its cost.
- A question is asked once, then held open. It comes back only when its state moves, when the owner asks what is open, or when `/jig:decide` or `/jig:rig` draws the open set.
- A turn's report carries what changed, never the whole list again.

## Intent
A decision card is drawn only when the owner calls `/jig:decide`: it gathers every decision open for the owner, and the held ones, into one card. Between calls the hubnode asks each new question once, and reports only what changed. A reading with one realistic answer is ruled as `Interpreted:` and never asked. Each item on it carries Elaborate, Hold and Other. Items answered are acted on at once, and items elaborated or held come back on the next card until the owner answers them. Items are grouped by what they belong to and ordered by what could start first, and the skill is `/jig:decide`.

## Done when
**When a card is drawn.**
- [ ] `/jig:decide` draws a card only when the owner calls it, holding every decision open for the owner and every held item; no skill draws one on its own. Its description says so. A subnode's questions still go to the hubnode, never onto a card (smoke: the description and the skill's opening say it).

**The card.**
- [ ] All open items sit in one panel. Each item has its options as buttons, with one recommended, and three standing buttons: Elaborate, Hold and Other (smoke: the skill's card has the three on every block).
- [ ] Each block's context is three labelled parts, in this order: **What** (the thing the decision is about, in the owner's quoted words where they exist), **Why** (why it needs a decision: what the owner's words and the records leave open, or the directions it could go), and **How** (how the session recommends proceeding, and what each option gains and costs). The recommended option comes first, and the others are the realistic alternatives, each a reply that reads on its own (smoke: the skill's card renders the three labels on every block).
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
- [ ] When a card holds items that fall into more than one group, it groups them under a heading per group, by whatever splits that card's items best that turn: content, scope, feature, job or repo. The session picks the grouping each time; the skill names these as examples, not an order. An item that belongs to no group goes in a last `Other` group. A card whose items all share one group, or that holds a single item, draws no headings (smoke: the skill says so, and the card's script draws a heading per group).
- [ ] Groups, and the items inside each group, are ordered by what could start first: an item that nothing waits on, or that unblocks others, comes before one that waits on another item, a job's `after`, or a roadmap `after`. Ties keep the order the session listed them in. The skill says how to read that order (`jig next`, `jig status`, the roadmap) and the card's script keeps the order it is given (smoke: the skill says so).
- [ ] Elaborated items still lead their own group, and the Held heading still closes the card, its items grouped and ordered the same way (smoke: the skill says so).
- [ ] The text form numbers items across the whole card, in the same groups and order (smoke: the skill's text example shows two groups).

**Only real choices.**
- [ ] Is it open? says: before a question is put to the owner, the session has tried to answer it from the owner's words, the decisions in force and the other reliable sources it lists. Only a question those leave unresolved, or one that could go in more than one direction, is asked. Where sources disagree, the newer ruling or decision weighs more than an older one, since old ones go stale; the older one is quoted only when the newer one leaves its point open (smoke: the skill says so).
- [ ] decision-cards' Is it open? says: write a decision's options first. It is open only when at least two realistic options build, check or cost different things. A reading with one realistic answer is no question: it is ruled as an `Interpreted:` line where the answer lands (the spec's Decisions, or the reply to the subnode), and named once in that turn's report as ruled, never asked. The skill shows one worked example: a worker's reading with no realistic alternative, ruled and not asked (smoke: the skill holds the rule and the example).
- [ ] Is it open? says: when routes reach the same end at different costs, the cheapest one the rules allow is the one realistic option, taken without asking. A costlier route is a decision, put to the owner with each route's cost (from `jig status` where it is a check), and never taken on the session's own judgment (smoke: the skill says so).
- [ ] The subnode skill's "message the hubnode … with your reading and the alternative you rejected" applies only to a question Is it open? leaves open, with its options. A reading with one realistic answer is written as `Interpreted:` and named in the subnode's report, with no question (smoke: the subnode skill says so).
- [ ] The hubnode's Rulings: a subnode's question with one realistic answer goes back to the subnode as an `Interpreted:` line the hubnode accepts, and is not put to the owner (smoke: the hubnode skill says so).
- [ ] rig's "Every block has "not now"" and the wave block's "not now" option become Hold, which already keeps the item and brings it back on the next run (smoke: `grep -n 'not now' plugin/skills/rig/SKILL.md` finds no option named so).

**Asked once.**
- [ ] decision-cards gets a section, Once asked: a question put to the owner is asked once and then held open in the conversation, with no ledger. It is shown again only when its state moves (Is it open?, The state moved; that includes the moment it becomes what the next step waits on, shown then as one line), when the owner asks what is open, or when `/jig:decide` or `/jig:rig` draws the open set. A question still open is never re-sent in a turn's report or the host's end-of-turn question box for being open (smoke: the skill says so).
- [ ] Hubnode step 2 reports the full numbered list once, at the session's start. After each step it reports only what changed: each job whose state, distance or next step moved, each new question, each ruling taken. "Report the same list again after each step" is gone. The full list comes back when the owner asks, or in `/jig:rig` (smoke: the hubnode skill says so, and `grep -n 'same list again' plugin/skills` finds nothing).
- [ ] A turn with nothing new for the owner to decide ends with its summary alone, no question (smoke: the hubnode skill says so).
- [ ] By hand, the owner's: in a hubnode session with three questions asked and unanswered, a turn that raises a fourth shows only the fourth, and the next turn, with no state moved, shows none of them. A worker's reading with one realistic answer comes back as an `Interpreted:` line, not a question.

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
- A file or command that stores the questions asked between cards: the conversation holds the open set, as for held items.
- The merge refusal's own text and the hubnode's merge step: `handoff-review-flow` carries them, as an instance of the cost rule here.

## Touches
- `plugin/skills/decision-cards/SKILL.md`, moved to `plugin/skills/decide/SKILL.md`
- every skill that names `/jig:decision-cards`: `plugin/skills/drafter/SKILL.md`, `hubnode`, `release`, `retro`, `rig`, `send`, `stage`, `stubnode`
- `.jig/process/systems.json` (the skill's path)
- `plugin/skills/hubnode/SKILL.md` (no question box after a card; step 2 reports what changed; Rulings rule one-answer readings)
- `plugin/skills/subnode/SKILL.md` (a one-answer reading is `Interpreted:`, not a question)
- `plugin/skills/rig/SKILL.md` ("not now" becomes Hold)
- `tests/smoke.sh`
- `plugin/templates/jig/jig.py` (the kickoff `jig open` prints: a one-answer reading is `Interpreted:`, not a question)
- `docs/commands.md`, `CHANGELOG.md`, `marketing/FEATURES.md`

## Alternatives considered
- A ledger of held items in `.git/jig/` — rejected because a need jig already handles uses that path as-is, and the conversation plus the compaction line keep them [seen: the owner's rule against new gates or ledgers].
- A store of asked questions that jig replays, as `jig rig` replays its judgments (the report's suggested pattern) — rejected because the conversation and the compaction line already hold the open set, and a new store is a ledger — this reason is [seen: the Out of scope line on held items and the owner's rule against new ledgers].
- A rule only in the hubnode skill ("don't re-list questions") — rejected because it treats the hubnode's output, while the one-answer readings come from subnodes and rig too, and all of them already pass Is it open? — this reason is [seen: subnode, drafter, rig and stubnode each cite Is it open?].
- The cost rule left to `handoff-review-flow`'s merge-refusal line alone — rejected because that line covers one refusal, and the same choice comes up at any refusal or retry whose routes differ in cost — this reason is [assumed: no second incident is reported; the principle is the owner's G5 direction].

## Decisions
- The owner, 2026-12-15: "I dont want it to run every turn, only when I call it, but the rest holds including bringing back held on the next card". A card is drawn only on `/jig:decide`, and held items come back on the next card drawn.
- The owner, 2026-12-11: "update the cards and the command to /jig:decide, but dont do them automatically every turn." Cards are drawn for the hubnode's decisions and whenever someone calls `/jig:decide`; the every-turn coverage, the AGENTS.md line and the any-session scope of the 2026-12-07 request are out.
- Interpreted: Other's answer reads `on <item>: <text>`, like Elaborate's and Hold's, so the combined reply stays one line per item.
- Interpreted: an elaborated item leads the next card and held items close it, so the new context is read first.
- Interpreted: "/decide" is `/jig:decide`, since every jig skill is called with the plugin's prefix.
- Interpreted: "comes back when it blocks the next step" (the report's word) is a state move: the question is shown once, as one line, at the moment it becomes what the next step waits on, and not again each turn while it waits.
- Interpreted: a reading ruled as `Interpreted:` is still named once in the turn's report, as ruled, so the owner can correct it; the owner's "considered settled unless you raise a real question" rules out asking it, not telling it.
- Interpreted: the session's start still reports the whole job list once; only the repeat after each step goes.
- Answered: "the cheapest route the rules allow" is the one realistic option when routes reach the same end, so taking it needs no question; this is the G5 direction's "a choice between routes that cost differently goes to the owner with each route's cost", read so it doesn't ask the owner to approve the cheap route. The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- Interpreted: "could start first" means nothing it depends on is still open: the session reads that from `jig next`, `jig status` and the roadmap's `after`, and puts a ruling that unblocks other work before the work it unblocks.
- Answered: the old name gets no alias. Docs describe the current version only, and the release notes say the command was renamed. The owner, 2026-12-18, on cards only at `/jig:decide` and the rename: "yes".
- The owner, 2026-12-09: "if it offered b then there should be a button for b. use decision cards and fix this problem within them". The three card rules from that report are in Done when; its smoke is on the skill's text, and a by-hand check is the owner's.


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
