---
name: decide
description: Draw one decision card of every decision open for the owner and every held one - each block What, Why and How, a recommended option, Elaborate, Hold and Other on each, one combined reply - or numbered text where the host can't draw a card. Use only when the owner calls /jig:decide (or /jig:rig draws its batch, or the owner calls /jig:wave for its launch card); no skill draws a card on its own, but for a grant's run card, on a plain-words request or a refused line. Also holds Is it open? and Once asked, which every question to the owner passes. Not for a subnode's questions (those go to the hubnode) or for anything that isn't a decision.
---

A decision card puts the owner's open decisions in one panel, the same way every time, and
turns the owner's picks into one reply. It is drawn only when the owner calls `/jig:decide`
(and as `/jig:rig`'s batch, or for one wave alone when the owner calls `/jig:wave`):
no skill draws one on its own, at the end of a turn or anywhere else. Between calls a new question is asked once, in the turn that raises it (Once asked). One
exception, and only this one: when the owner asks for a grant in plain words, or jig refused their line, the session draws
its run card at once (A run card, below). A subnode's questions go to the hubnode, never onto a card. The card only fills the
reply; the owner's sent reply is the answer.

**A repo on another flavor.** Look at the top of this repo for the one of `.jig`, `.cjig` and `.fjig` that
holds `process/config.json`. Two or more: stop, naming them. With `.cjig` or `.fjig`, `jig` below is that
folder's launcher (`python3 .cjig/cjig.py`, `python3 .fjig/fjig.py`), and each `.jig/` path below is read in
that folder. Its refusals stand. Where it has no such command, say so and go on with what it does have.

## Is it open?

Before a question goes to the owner, try to answer it yourself from the owner's words, the
decisions in force and the other reliable sources below. Ask only a question those leave
unresolved, or one that could go in more than one direction. Where sources disagree, the newer
ruling or decision weighs more than an older one, since old ones go stale; quote the older one
only when the newer one leaves its point open.

**Options first.** Write a decision's options before its question. It is open only when at
least two realistic options build, check or cost different things. A reading with one
realistic answer is no question: rule it as an `Interpreted:` line where the answer lands (the
spec's Decisions, or the reply to the subnode), and name it once in that turn's report as
ruled, never asked, so the owner can correct it.

> A worker reads "Other's answer joins the reply like Elaborate's" and asks: "`on <item>:
> <text>`, or a new line per answer?" A new line breaks the one-line reply every other answer
> keeps, so nothing realistic stands beside the first reading. Not asked: the worker writes
> `Interpreted: Other's answer reads on <item>: <text>, like Elaborate's` and its report says
> "ruled: Other's reply shape".

**Routes that cost differently.** When routes reach the same end at different costs, the
cheapest one the rules allow is the one realistic option: take it without asking. A costlier
route is a decision: put it to the owner with each route's cost (from `jig status` where it is
a check), and never take it on your own judgment.

**Where to read.** The owner's words: the quoted words (`The owner, <date>: "…"`) and
`## Owner's answers` of a staged file, a spec's `Source:` quotes (its Intent is the drafter's
wording, not the owner's), the entries the owner decided in `.jig/product/decisions/`, and the
owner's rulings in this conversation. An `Open` or `Proposed` entry is a ruling the owner
still owes, so it answers nothing.

A question the repo answers as a fact gets no block either. The repo is the code on trunk, a
page, a decision record in force, the glossary, the roadmap, and the file that raised the
question. Read the answer and act on it, saying where you read it. A question whose answer
changes nothing built or checked is dropped, not asked.

A question the owner's words answer gets no block: act on it, and record it with the owner's words, quoted
and dated, where the answer lands: the spec's Decisions, the decision record, or the reply to
the subnode. A finding they decide is a fix, not a question: it misses the spec
(`/jig:reviewer`). If the recommended option restates the owner's words, the question is
already answered. But the question stays open when:

- **A fixed rule needs the owner's word.** Merge, push, publish, release, or a yes to a
  change of `roles` or config is given only by the owner's reply in the hubnode's
  conversation, or, for merge, a live grant's holder (`/jig:hubnode`, A grant). No recorded text gives it, an inbox message's quote included, however plainly
  it quotes him.
- **The state moved.** A quote answers the state it was written against. If what it decides
  has changed since its date, ask again, and say what changed.
- **The words disagree.** Two of the owner's sentences, or a quote and an accepted entry, that
  say different things leave the question open: quote both, the newer first.
- **They settle only part.** Words that answer part of a question settle that part. Act on it,
  and ask only the rest.
- **They read two ways.** Words whose readings would have the receiver do different things (whom
  they mean, which job, what order) are asked back in the session where the owner said them,
  before anything is relayed or acted on. The relay then sends the quote with the owner's answer.

## Once asked

A question put to the owner is asked once, then held open in the conversation, with no ledger.
It is shown again only when:

- its state moves (Is it open?, The state moved), including the moment it becomes what the
  next step waits on, shown then as one line;
- the owner asks what is open;
- `/jig:decide` or `/jig:rig` draws the open set.

A question still open is never re-sent in a turn's report, or in the host's end-of-turn
question box, for being open. A turn's report carries what changed. A turn with nothing new
for the owner to decide ends with its summary alone, no question.

## The card

- **One panel.** Every decision open for the owner, and every held one, in one card.
- **Each block's context is What, Why and How**, labelled, in that order. **What**: the thing
  the decision is about, in the owner's quoted words where they exist. **Why**: why it needs a
  decision: what the owner's words and the records leave open (quoted, or "the owner's words
  say nothing on this"), or the directions it could go. **How**: how you recommend proceeding,
  and what each option gains and costs.
- **Plain words.** A block's name, its What, Why and How, and its options say what the decision is
  about, so a reader with no memory of the conversation and no access to its files can answer from
  the card alone. Nothing is named by an id, code, number, letter, section, slug, hash or version
  label alone; an id appears only in the command or file that acts on the reply.
- **Options as buttons**, the recommended one first and marked, the others the realistic
  alternatives. Each option's label is the reply text for that block, so it reads as an answer
  on its own: "merge the sign-in retry fix now", not "Yes".
- **Every named choice is offered.** Every choice a block's name or context names gets an
  option of its own, and a block names no choice it doesn't offer.

  > Before: "Codes for planned work: keep numbered codes, or switch to random ones?", with the
  > buttons "keep numbered codes" and "drop the codes". The context named random codes and
  > offered none; it offered a choice it never named.
  >
  > After: "Codes for planned work: keep numbered codes, switch to random ones, or drop them?",
  > with a button for each of the three.
- **Three standing buttons on every block: Elaborate, Hold and Other.** Elaborate fills
  `on <item>: show me these options with more context`; Hold fills
  `on <item>: hold until I can provide more context`. Other opens a text box on that block;
  what the owner types there is its answer, `on <item>: <text>`. Each counts as that block's
  answer, in place of its options. Clicking a selected button again clears it; clicking Other
  again closes its box and clears its answer.
- **No "not now", no "neither".** Neither gets an option of its own: Hold answers "not now",
  and Other answers "neither" in the owner's own words.
- **Picks only change the card.** A preview line shows the combined reply as the owner picks.
  One "Fill reply" button at the bottom writes it once, the blocks' answers joined with
  `; and`. Not ", and": answers carry their own commas and "and"s.
- **Fill, never send.** The host's button writes into the owner's reply box and appends to
  what is there. So the button says "Fill reply", the hint says to press Enter, and nothing on
  the card claims to send. Because the host appends, the button fills once and reads "Filled"
  until a pick changes; a second fill would double the reply. Clear your reply box before
  filling again.
- **The card ends the turn.** A decision put on a card is not asked again in the host's own
  end-of-turn question box.
- **The sent reply is the answer, not the card.** A card can go stale. Before acting on a
  reply, check the current state it decides (the board, the staged file, the job); if it moved,
  say what changed and ask again. A filled reply the owner hasn't sent is no answer.

## After the reply

- **Answered** by an option or by Other: act on it in that turn. It is left off the next card.
- **Elaborated**: it comes back on the next card, first in its group, with more context and
  background: what each option changes, what it costs, and what the owner's words already say.
  It keeps its options and all three standing buttons.
- **Held**: it comes back on every later card, under a `Held` heading that closes the card,
  with its options and all three standing buttons, until the owner answers it. The conversation
  keeps the held set; compaction keeps it as open decisions.

## Grouped and ordered

When a card's items fall into more than one group, put them under a heading per group, by
whatever splits that card's items best that turn: content, scope, feature, job or repo are
examples, not an order. An item that belongs to no group goes in a last `Other` group. A card
whose items all share one group, or that holds a single item, draws no headings.

Order the groups, and the items inside each, by what could start first: an item nothing waits
on, or one that unblocks others, comes before one that waits on another item, a job's `after`,
or a roadmap `after`. Read that from `jig next`, `jig status` and the roadmap's `after`, and put
a ruling that unblocks work before the work it unblocks. Ties keep the order you listed them
in. Elaborated items lead their own group; the Held heading closes the card, its items grouped
and ordered the same way. The card's script keeps the order it is given.

## Where the host can't draw a card

In a terminal, or a host with no inline visual tool, send the same blocks as text, in the same plain words: items
numbered across the whole card, in the same groups and order, lettered options with the
recommended one first and marked, and the three standing answers named on every item.

```
Merges
1. Merge the sign-in retry fix
   What: the fix that retries a failed sign-in is ready; its complete check passed.
   Why: a merge needs the owner's word or a live grant's.
   How: merge now; waiting for the faster image cache costs a second complete check.
   a. merge the sign-in retry fix now (recommended)
   b. wait for the faster image cache
   Or: elaborate, hold, other.
Releases
2. Release the next version
   What: three finished changes since the last release: search, export and dark mode.
   Why: a release needs the owner's word.
   How: release after the merge, so the sign-in retry fix ships in it.
   a. release after the sign-in fix merges (recommended)
   b. wait for more changes before releasing
   Or: elaborate, hold, other.
Held
3. Codes for planned work
   What: each planned piece of work has a code that other files point to. The owner: "a code
     never says which project it is from".
   Why: a random code and no code at all both fit those words.
   How: random codes; with none, every pointer breaks when a piece of work is renamed.
   a. give each piece of work a random code (recommended)
   b. drop the codes and point by title
   Or: elaborate, hold, other.
Reply like: 1a; and 2 hold; and 3: <your words>
```

Read a reply like "1b; and 2 hold; and 3: only for specs" back through the same numbers and
letters, `<n>: <your words>` being that item's Other, then check the current state as above
before acting.

## A working card

HTML using only the host's theme variables, the host's `sendPrompt` for the fill, and no
external scripts. Replace the `decisions` and `held` arrays, already grouped and ordered;
everything else stays.

```html
<div id="dc" style="display:flex; flex-direction:column; gap:12px; padding:0.5rem 0;">
  <div id="dc-blocks" style="display:flex; flex-direction:column; gap:12px;"></div>
  <div style="border-top:0.5px solid var(--border); padding-top:12px; display:flex; flex-direction:column; gap:8px;">
    <div style="font-size:13px; color:var(--text-secondary);">Reply: <span id="dc-preview" style="color:var(--text-primary);">pick an answer above</span></div>
    <div style="display:flex; align-items:center; gap:12px;">
      <button type="button" id="dc-fill">Fill reply ↗</button>
      <span style="font-size:12px; color:var(--text-muted);">Fills your reply box. Press Enter to send. Clear your reply box before filling again.</span>
    </div>
  </div>
</div>
<script>
const decisions = [
  { group: "Merges", name: "merge the sign-in retry fix",
    what: "The fix that retries a failed sign-in is ready; its complete check passed.",
    why: "A merge needs the owner's word or a live grant's.",
    how: "Merge now; waiting for the faster image cache costs a second complete check.",
    options: ["merge the sign-in retry fix now", "wait for the faster image cache"] },
  { group: "Releases", name: "release the next version",
    what: "Three finished changes since the last release: search, export and dark mode.",
    why: "A release needs the owner's word.",
    how: "Release after the merge, so the sign-in retry fix ships in it.",
    options: ["release after the sign-in fix merges", "wait for more changes before releasing"] }
];
const held = [
  { group: "Naming", name: "codes for planned work",
    what: "Each planned piece of work has a code that other files point to. The owner: \"a code never says which project it is from\".",
    why: "A random code and no code at all both fit those words.",
    how: "Random codes; with none, every pointer breaks when a piece of work is renamed.",
    options: ["give each piece of work a random code", "drop the codes and point by title"] }
];
const standing = {
  Elaborate: d => `on ${d}: show me these options with more context`,
  Hold: d => `on ${d}: hold until I can provide more context`
};
const items = decisions.concat(held);
const picks = items.map(() => null);
const others = items.map(() => null);
let filled = false;
const blocks = document.getElementById("dc-blocks");
const preview = document.getElementById("dc-preview");

function button(label, small) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = label;
  if (small) b.style.cssText = "font-size:12px; padding:2px 8px;";
  return b;
}
function mark(b, on) {
  b.setAttribute("aria-pressed", on ? "true" : "false");
  b.style.background = on ? "var(--bg-accent)" : "";
  b.style.color = on ? "var(--text-accent)" : "";
  b.style.borderColor = on ? "var(--border-accent)" : "";
}
function heading(text) {
  const h = document.createElement("div");
  h.style.cssText = "font-size:12px; font-weight:500; text-transform:uppercase; letter-spacing:0.04em; color:var(--text-muted);";
  h.textContent = text;
  blocks.appendChild(h);
}
function answer(i) {
  if (others[i] !== null) return others[i].trim() ? `on ${items[i].name}: ${others[i].trim()}` : null;
  return picks[i];
}
function reply() {
  return items.map((_, i) => answer(i)).filter(a => a !== null).join("; and ");
}
function render() {
  const fill = document.getElementById("dc-fill");
  fill.disabled = filled;
  fill.textContent = filled ? "Filled" : "Fill reply ↗";
  blocks.querySelectorAll("button[data-i]").forEach(b => {
    const i = +b.dataset.i;
    mark(b, b.dataset.other ? others[i] !== null : others[i] === null && picks[i] === b.dataset.answer);
  });
  blocks.querySelectorAll("input[data-i]").forEach(t => {
    t.style.display = others[+t.dataset.i] === null ? "none" : "";
  });
  preview.textContent = reply() || "pick an answer above";
}
function block(d, i) {
  const el = document.createElement("div");
  el.style.cssText = "border:0.5px solid var(--border); border-radius:12px; padding:12px 16px; display:flex; gap:12px;";
  const main = document.createElement("div");
  main.style.cssText = "flex:1; min-width:0; display:flex; flex-direction:column; gap:6px;";
  const title = document.createElement("div");
  title.style.cssText = "font-size:14px; font-weight:500; color:var(--text-primary);";
  title.textContent = `${i + 1}. ${d.name}`;
  main.appendChild(title);
  [["What", d.what], ["Why", d.why], ["How", d.how]].forEach(([label, text]) => {
    const line = document.createElement("div");
    line.style.cssText = "font-size:13px; color:var(--text-secondary);";
    const b = document.createElement("strong");
    b.textContent = `${label}: `;
    line.append(b, text);
    main.appendChild(line);
  });
  const row = document.createElement("div");
  row.style.cssText = "display:flex; flex-wrap:wrap; gap:8px;";
  d.options.forEach((o, k) => {
    const b = button(k === 0 ? `${o} (recommended)` : o, false);
    b.dataset.i = i; b.dataset.answer = o;
    row.appendChild(b);
  });
  const text = document.createElement("input");
  text.type = "text";
  text.placeholder = "Your answer";
  text.dataset.i = i;
  text.style.cssText = "font:inherit; font-size:13px; color:var(--text-primary); background:transparent; border:0.5px solid var(--border); border-radius:8px; padding:6px 8px;";
  text.addEventListener("input", () => { others[i] = text.value; filled = false; render(); });
  main.append(row, text);
  const side = document.createElement("div");
  side.style.cssText = "display:flex; flex-direction:column; gap:6px; align-items:flex-end;";
  Object.entries(standing).forEach(([label, fn]) => {
    const b = button(label, true);
    b.dataset.i = i; b.dataset.answer = fn(d.name);
    side.appendChild(b);
  });
  const other = button("Other", true);
  other.dataset.i = i; other.dataset.other = "1";
  side.appendChild(other);
  el.append(main, side);
  blocks.appendChild(el);
}

decisions.concat(held).forEach(d => { d.group = d.group || "Other"; });
const grouped = new Set(decisions.map(d => d.group)).size > 1;
let last = null;
decisions.forEach((d, i) => {
  if (grouped && d.group !== last) { heading(d.group); last = d.group; }
  block(d, i);
});
if (held.length) {
  heading("Held");
  const heldGrouped = new Set(held.map(d => d.group)).size > 1;
  last = null;
  held.forEach((d, k) => {
    if (heldGrouped && d.group !== last) { heading(d.group); last = d.group; }
    block(d, decisions.length + k);
  });
}

blocks.addEventListener("click", e => {
  const b = e.target.closest("button[data-i]");
  if (!b) return;
  const i = +b.dataset.i;
  if (b.dataset.other) {
    others[i] = others[i] === null ? "" : null;
    const t = blocks.querySelector(`input[data-i="${i}"]`);
    t.value = "";
    render();
    if (others[i] !== null) t.focus();
  } else {
    others[i] = null;
    picks[i] = picks[i] === b.dataset.answer ? null : b.dataset.answer;
  }
  filled = false;
  render();
});
document.getElementById("dc-fill").addEventListener("click", () => {
  const text = reply();
  if (!text) { preview.textContent = "pick an answer first"; return; }
  sendPrompt(text);
  filled = true;
  render();
});
render();
</script>
```

## An editable-text block

For a reply the owner approves as written, such as `/jig:send`'s message to a hubnode: one block
with a heading line (where it goes), the text it answers, quoted, and the draft in an editable
field. One button fills a fixed prefix and the field's text. As with every card, it fills and
never sends: the owner's sent reply, edited or not, is the approval. Replace the three values.

```html
<div id="et" style="display:flex; flex-direction:column; gap:10px; padding:0.5rem 0;">
  <div id="et-to" style="font-size:14px; font-weight:500; color:var(--text-primary);"></div>
  <blockquote id="et-q" style="margin:0; padding-left:12px; border-left:2px solid var(--border); font-size:13px; color:var(--text-secondary); white-space:pre-wrap;"></blockquote>
  <textarea id="et-text" rows="10" style="width:100%; box-sizing:border-box; font:inherit; font-size:13px; color:var(--text-primary); background:transparent; border:0.5px solid var(--border); border-radius:8px; padding:8px;"></textarea>
  <div style="display:flex; align-items:center; gap:12px;">
    <button type="button" id="et-fill">Fill reply ↗</button>
    <span style="font-size:12px; color:var(--text-muted);">Fills your reply box. Press Enter to send. Clear your reply box before filling again.</span>
  </div>
</div>
<script>
const heading = "To app's hubnode";
const prefix = "send to app:";
const question = "Should the export keep the old column order?";
document.getElementById("et-to").textContent = heading;
document.getElementById("et-q").textContent = question;
const field = document.getElementById("et-text");
field.value = "The owner, 2026-11-17: \"keep the old order\"\n\nNew columns go at the end.";
const fill = document.getElementById("et-fill");
let filled = false;
function render() { fill.disabled = filled; fill.textContent = filled ? "Filled" : "Fill reply ↗"; }
field.addEventListener("input", () => { filled = false; render(); });
fill.addEventListener("click", () => {
  if (!field.value.trim()) return;
  sendPrompt(`${prefix} ${field.value}`);
  filled = true;
  render();
});
render();
</script>
```

## A run card

For a grant, and nothing else. When the owner asks for one in plain words, or their line was refused and needs another, draw this card at once,
in that turn. It shows the exact line as code, read-only, and one play button, which fills the
owner's reply box with that line and nothing before or after it, and can be pressed again. It fills and never sends: the
owner's Enter sends it, and their send of the line is the grant. The line must start the
message to run as a slash command, and the host appends to what is in the box, so the hint says
to clear the box first. Replace the one value.

```html
<div id="rc" style="display:flex; flex-direction:column; gap:10px; padding:0.5rem 0;">
  <pre style="margin:0; border:0.5px solid var(--border); border-radius:8px; padding:8px 12px; font-size:13px; color:var(--text-primary); white-space:pre-wrap;"><code id="rc-line"></code></pre>
  <div style="display:flex; align-items:center; gap:12px;">
    <button type="button" id="rc-fill">▶ Fill reply</button>
    <span style="font-size:12px; color:var(--text-muted);">Clear your reply box first: the line must start your message. Then press Enter to send.</span>
  </div>
</div>
<script>
const line = "/jig:grant --for 4h";
document.getElementById("rc-line").textContent = line;
const fill = document.getElementById("rc-fill");
let filled = false;
function render() { fill.disabled = filled; fill.textContent = filled ? "Filled" : "▶ Fill reply"; }
fill.addEventListener("click", () => {
  sendPrompt(line);
  filled = true;
  render();
  setTimeout(() => { filled = false; render(); }, 2000);
});
render();
</script>
```

Where the host can't draw a card, the line goes as text in a code block of its own, for the
owner to copy and send.
