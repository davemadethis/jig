---
id: 01MAK8DXS97CWG12PV08CV358C
target: jig
kind: spec
change: new
destination: .jig/project/specs/stubnodes-go.md
source: the owner / 2026-12-23
---
# stubnodes-go: the second-machine role goes, and the messaging it shared stays

Source: the owner, 2026-12-23: "second machines could probably be cut entirely because I can simply use remote control instead to access the same hubnode session from a secondary machine. it goes"

## Intent

jig has no stubnode: no second-machine role, no `stubnodes` key, no handing a roadmap scope to another clone. The inbox, `jig send` and `jig watch` stay, because the hubnode's watcher, a subnode's question to the owner, a designer's ruling and grant use them.

## Givens

- `[seen]` `jig.py` has a `nodes` section and a `node messages` section (about 800 lines between them), with `on_stubnode`, `stubnode_refuses`, `node_start`, `node_covers`, `node_push_refusals`, `node_board_rules` and `cmd_take`.
- `[seen]` Four commands exist for it: `jig take` ("stubnode: fetch trunk, check out a handed-over scope's job"), `jig pause` ("hubnode: pause a handed-over scope"), `jig done-elsewhere` ("hubnode: mark an entry of a handed-over scope done by another commit") and `jig node` ("this clone's node (the hubnode, or a stubnode)").
- `[seen]` `stubnodes` is read from `.jig/process/config.json` in one place.
- `[assumed]` The saving is nearer 600 lines than the section's size, because the messaging code sits in the same sections and stays. Counted once by the trim session, not traced function by function.

## Decisions

- The owner, 2026-12-23: "it goes".
- `Interpreted:` What goes: the stubnode role and its skill, the `stubnodes` config key, scope hand-off (`jig open --scope --node`), `jig take`, `jig pause` and `jig done-elsewhere`, the push and board rules that exist only for a stubnode, and the lines in other skills and rules that tell a session what to do "when your node is a stubnode".
- `Interpreted:` What stays: the inbox, `jig send`, `jig watch` and the message branch they use, wherever a caller other than a stubnode uses them.
- `Interpreted:` `jig node` goes with the rest unless a caller that stays reads it. If one does, it keeps only what that caller reads and its help line stops naming a stubnode.
- `Interpreted:` With no second node, every send is to this node's own inbox. So the push and fetch between nodes, the watcher's `ls-remote`, `jig watch --once`, and send's needs take, gate, share, open and check (with `--file`, `--run`, `--at`, `--exit` and `--output`) go, and so does `jig node`, which no caller that stays reads. The pararepo's end messages keep `jig/messages/<repo>`, and `jig checkout check --at` stays for batch checks. Rejected: keeping the second-machine needs and their flags, which would leave flags with nobody to answer them.
- A repo whose config still has `stubnodes` is refused by the commit hook, naming the key, and `jig update`'s check lists it. The hand step is to delete the key. No code converts it.

## Done when

- [ ] `jig take`, `jig pause` and `jig done-elsewhere` are unknown commands, `jig open` takes no `--scope` or `--node`, and `docs/commands.md` has no row for them.
- [ ] No line of `jig.py`, the rules or the skills contains "stubnode" (a plain search), and `plugin/skills/stubnode/` is gone.
  - `Interpreted:` the only match left is `jig.py`'s refusal of the gone `stubnodes` key (`GONE_BOARD_KEYS`): a format change ships a check that refuses the old key and names the hand step, so the hook has to name the key.
- [ ] A commit to a config holding `stubnodes` is refused, naming the key (smoke).
- [ ] `jig send`, `jig watch` and `jig inbox` behave as before for a hubnode and a subnode: every assertion the `inbox` smoke section makes today still passes.
- [ ] The `stubnode` smoke section is gone, and what it asserted about messaging that stays is added to `inbox`.
- [ ] The handoff note gives `jig.py`'s line count before and after.

## Out of scope

- The inbox, `jig send`, `jig watch` and grant: they stay.
- Designers and sketchers: not part of this cut.

## Touches

- `plugin/templates/jig/jig.py` (the `nodes` and `node messages` sections, the parser, the push and commit hooks)
- `plugin/skills/stubnode/` (removed), `plugin/skills/subnode/SKILL.md`, `plugin/skills/hubnode/SKILL.md`, `plugin/skills/decision-cards/SKILL.md`
- `plugin/templates/jig/process/rules/rules-inbox.md`, `rules-workflow.md`, `rules-roadmap.md`
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (`stubnode` removed, `inbox`)

## Alternatives considered

- Keep the role and trim it: rejected because the owner uses Remote Control to reach the one hubnode session from another machine, so nothing needs the role. Reason is [seen] in his words above.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
